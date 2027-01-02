# Sistem baru — `baru/`

Tampilan baru di atas **data yang sama** dengan `index.html` (Firestore proyek `toko-beras-m-iqbal`, 28 koleksi, akun owner yang sama).
Hidup berdampingan di alamat `/baru/`; `index.html` tetap alat yang dipakai toko sampai yang baru terbukti.
**3 Okt 2026: sistem lama (`index.html`) & `kasir.html` PENSIUN** (owner: "bumi hanguskan") — keduanya kini halaman pengalih ke sini; versi terakhirnya
di tag git `sistem-lama-terakhir` (commit `48a694d`). Lihat bagian "Pensiun sistem lama & kasir.html (3 Okt 2026)" di bawah. Bagian putaran sebelum
itu = sejarah: "index.html" di sana = sistem lama pada waktu itu.
Keputusan owner 13 Sep 2026: desain ulang termasuk UI **tanpa mengubah data toko**; 17 Sep: *"mulai sambungkan ke data asli"*.

## Arah (keputusan owner 24 Sep 2026)
- **`baru/` = sistem utama owner**, kelak dibungkus menjadi aplikasi native. Catatan native 13 Sep (`_privat/rapikan-2026-09-13/peta_native.md`, `skeptis_native.md` — di mesin owner) masih menyebut `index.html`: **bahan, bukan keputusan**.
- **Tablet kasir = offline-first**, satu perangkat dipakai bergantian, semua akun seizin owner. Pilihan identitasnya (login per orang vs satu akun tablet + PIN per orang) diputuskan di putaran tablet — jangan ditutup.
  **Diputuskan 16 Nov 2026: satu akun tablet + PIN per orang** — bagian "Putaran T1 · langkah 3" di bawah.
  Owner mencoba di CPad 16 Nov: lancar. Tablet **bisa dibuka tanpa internet** sejak langkah 4 (salinan aplikasi `sw-baru.js`).
- **`index.html` pensiun** setelah `baru/` lengkap. Sampai saat itu keduanya membaca & menulis data yang sama; `index.html` tidak diperbaiki lagi (19 Sep).
  **Sudah: 3 Okt 2026** (bersama `kasir.html`).

## Putaran 1 (19 Sep 2026) — layar JUAL, baca
- Rak (Sering · Literan · Kemasan · Karung) dibaca dari data toko lewat **mesin beku yang sama** dengan `index.html`.
- Keranjang, nego, potongan, antrean (struk parkir **memegang** stoknya), bayar (Tunai/QRIS/Bon), nama pembeli, kartu Hari ini.
- Aturan owner yang dipasang: pembulatan Rp500 ke atas untuk **Tunai dan Bon**, QRIS persis (17 Sep); uang kurang → sisanya jadi bon atas nama (17 Sep); siapa cepat dia dapat (17 Sep).
- Belum: Wadah, Repack, Retur, Pesanan, cetak struk, dan semua layar lain (masih di sistem lama).

## Putaran 2 (19 Sep 2026) — nota DICATAT
- Satu pintu tulis `toko.tulisDokumen()` → Firestore `writeBatch` (semua dokumen satu nota masuk bersama; index.html menulis satu per satu) + satu baris `logAktivitas` per dokumen; atribusi `oleh/perangkat/diubah*` persis `simpanKeFirestore()` lama. Tanpa internet: tulisan mengantre di cache tetap Firestore, layar bilang "menunggu server". Kabarnya satu kalimat untuk semua layar: `kabarKiriman(x, kabar)` di toko.js (antre = "Tersimpan di perangkat, menunggu server"; kiriman bertahap membawa `antre`); pil kepala menyebut "N DITOLAK server" (audit 39b no. 28).
- Bentuk dokumen = `simpanKeranjangJual()` index.html: potongan dibagi proporsional (sisa ke baris terakhir), pembulatan melekat ke baris terakhir bernilai (`pembulatan`), `uangDiterima`/`kembalian` di tiap baris tunai, `hargaAsliSatuan` + `negoSelisih`, `trxId` satu nota; **uang kurang** = semua baris `Kredit` + satu `piutangMutasi` tipe `bayar` sebesar uang yang diterima; literan berkantong = `stokBahanLiteran {id: id+1, tipe 'pakai'}`. Diuji: kunci dokumen yang dihasilkan ⊆ kunci baris nyata di cadangan toko.
- KR1 untuk bon murni (belum terdaftar / batas belum terbentuk / lewat batas 2× belanja bulanan) — owner bisa **buka kredit sekali** (tanda `kreditDibukaOwner`), tanpa PIN karena ini alat owner sendiri. Bayar sebagian tidak kena KR1 (sama dengan live).
- Stok dicek ULANG saat mencatat (bisa berubah sejak dimasukkan). Belum ada jalur "tembus stok" — kalau kurang, ditahan.
- **Batalkan nota barusan** (90 detik): baris ditandai `dibatalkan` + `alasanKoreksi` (tidak dihapus, seperti `mulaiBatalkanTrx` live); kantong literan `id+1` dan pelunasan sebagiannya dilepas.
- Mode `?cadangan=` = SIMULASI: menulis ke cache lokal saja, dilabeli di layar.
- Belum: Wadah, Retur/Tukar, cetak struk, janji bayar, urungkan sesudah 90 detik (lewat sistem lama).

## Putaran 3 (19 Sep 2026) — paritas layar Jual lama
- **Repacking Dadakan** (jalur `repack`): kg bebas dari kolam karung merek itu (kolam yang sama dengan karung & literan), harga per kg katalog (`cariHargaKarungPerKg`), nama jual bebas (kosong = nama merek). Dokumen `jenis 'repacking'` persis `bangunTrxJualDariForm` 19333: `{merkSumber, namaProduk, totalKg, hppTotalSaatJual, hargaTotal, …}`.
- **Bonus kemasan +1** (pil di baris keranjang): `bonusUnit 1`, `jumlahUnit` = unit bayar + 1 → stok & HPP ikut, uang tidak (`wzTambahItem` 17633). Langit-langit stok dan pemeriksaan ulang saat mencatat menghitung bonusnya.
- **Pengganti retur** (pil di baris; cara lama untuk tukar TANPA nota): `penggantiRetur true`, `nilaiBarangPengganti` = nilai, `hargaTotal 0` — omzet & kas Rp0, HPP tetap keluar, baris ini tidak dapat potongan/pembulatan (19383). Penjaga model B: kalau hari ini ada tukar bernota (`tukarModel 'kreditBarang'`), ketukan pertama cuma memperingatkan.
- **Pesanan** (tombol di keranjang → lembar): catat pesanan baru (bentuk `simpanPesanan` 16224) *(isian ini dibuang 3 Des 2026 — pesanan dicatat di panel Pesanan B4)*, dipesan → diantar, batalkan; **"catat jualnya"** mengikat keranjang ke pesanan (nama ikut, ikatan ikut diparkir) dan saat nota dicatat, dokumen pesanan `status 'dibayar'` + `trxIdJual` masuk **dalam batch yang sama** (index.html menulisnya terpisah sesudah nota — 16272). Batalkan nota barusan memulihkan statusnya. Pesanan BUKAN uang & BUKAN stok sampai notanya dicatat (G5).
- Belum: Wadah dijual (fitur baru, mesin laba harus diajari dulu), cetak/kirim struk.

## Putaran 4 (19 Sep 2026) — Retur menunjuk nota: uang kembali & tukar
- Jalur **Retur** di layar Jual: daftar nota karung/kemasan 60 hari terakhir (bisa dicari) → ketuk → lembar retur. Nilainya dihitung dari NOTA-nya oleh `rtDasarNota()` yang **dipindah verbatim** (`pembantu.js`): hargaTotal − pembulatan tunai, potongan nota diprorata, ÷ banyaknya; sisa yang boleh kembali = nota − yang sudah diretur di seluruh rantai koreksi. Nota KREDIT / ber-bonus / perlu-koreksi ditolak dengan sebabnya (jalan ketik-tangan masih di sistem lama).
- Wajib: berapa yang kembali (karung boleh sebagian kg, kemasan unit utuh), **boleh dijual lagi?** (layak → kembali ke stok; rusak/ragu → dokumen `karantina` ber-id sama), **alasan** (KR3).
- **Uang kembali**: dokumen `retur` bentuk `simpanRetur()` cabang bernota; boleh ditimpa hanya ke BAWAH dengan alasan (`nominalSistem` + `alasanTimpaNominal`).
- **Tukar**: retur TIDAK ditulis saat itu — diikat ke keranjang (`tukarModel 'kreditBarangGabung'`); nilai barang kembali dipotong sebelum pembulatan (pembulatan atas selisih bersih); saat nota dicatat, penjualan pengganti (`tukarReturId`) + retur (`penjualanPenggantiTrxId`, `hitunganTukarSistem`) + karantina masuk **dalam SATU batch** (index.html menulis berurutan dan menjaga dengan jurnal localStorage; di sini tidak bisa setengah jadi). Tukar tidak bisa bon, tidak bisa bayar sebagian, pengganti tidak boleh lebih murah dari barang kembali; draf dibaca ulang saat mencatat; ikatan ikut diparkir; tukar & pesanan saling meniadakan. Batalkan nota barusan mencabut retur + karantinanya juga.
- Belum: retur TANPA nota (ketik tangan), retur tukar lama yang "yatim" (catat penggantinya / pengganti sudah tercatat) — tetap lewat sistem lama.

## Putaran 5 (19 Sep 2026) — layar RINGKASAN (R2 "Cincin Bersarang"), baca saja
- Desain yang dikunci owner 13 Sep: tujuh skala (Langsung · Menit · Jam · Hari · Minggu · Bulan · Tahun), tiap skala tiga lapis cincin (luar · induk · kakek) + satu angka besar; geometri cincin = rumus papan R2 (tebal ∝ akar nilai, sel berjalan di jam 12).
- Angka dari data toko lewat mesin yang sama: omzet = baris penjualan berlaku; **margin kotor** (K1) dari `hitungLabaRentang` dan layar menyebut baris tanpa modal yang tidak ikut; bon dari `hitungPiutang`, utang pemasok dari `hitungUtangPemasok`, menipis = sisa ÷ laju jual (`hitungLajuPakai`) ≤ `AMBANG_HARI_KRITIS` (verbatim), kas dari `kasPada()`.
- Kejujuran: pembanding selalu **sampai titik yang sama** (kemarin jam segini · minggu lalu sampai hari & jam yang sama · bulan lalu sampai tanggal yang sama) dan **ditolak** kalau jendelanya mendahului catatan pertama toko; periode berjalan bertepi putus, yang belum terjadi tipis, yang sebelum ada catatan "absen" (bukan nol); saldo kas **tidak ditebak** kalau titik kas belum disetel di perangkat itu (titik kas = localStorage sistem lama, asal-usul sama).
- **Gerak & interaksi (putaran 5b — owner 13 Sep: "lebih interaktif, lebih hidup, ada animasi motion dibanding sistem lama")**: layar ini TIDAK digambar ulang; kerangkanya dibangun sekali dan elemennya hidup terus supaya perubahan bisa bertransisi.
  - Ketujuh lapis cincin selalu ada dengan identitas sel tetap (`lapis:urutan`); yang tak berperan menunggu di luar (r 108) / di dalam (r 22) beropasitas 0 → ganti skala = cincin **bergeser masuk/keluar** (transisi `r`, `stroke-dasharray`, `stroke-dashoffset`, tebal, opasitas). Saat pertama tampil cincin **menggambar dirinya** bergiliran.
  - Angka besar **bergulir** ke nilai barunya (rAF, kurva tenggelam); kilau menyapu kartu; teks judul/sub berganti dengan geser halus; kartu-kartu naik bergiliran saat layar dibuka.
  - **Jarum detik** berdetak tiap detik (sudut selalu maju); tiap menit sel berjalan & jendela 60 menit bergeser.
  - Nota baru: tetes emas **terbang** dari tombol Jual ke angka → kartu "mendarat" (pegas + tepi emas) → chip +Rp naik → baris umpan masuk hangat.
  - Interaktif: **ketuk sel cincin** → label & nilainya (mis. "Kamis, 10 Sep · Rp…"), sel lain meredup; **ketuk lapis** (Luar/Induk/Kakek) → pindah ke skala itu; **geser kiri/kanan** di kartu besar → skala berikut/sebelumnya.
  - Penjaga: tab tersembunyi (rAF & transisi beku) → nilai akhir ditulis langsung dan diselaraskan saat tab kembali tampil; `prefers-reduced-motion` dihormati.
- Perpindahan layar: tiap layar punya `<main>` sendiri yang disembunyikan — keranjang Jual tidak hilang saat pindah; layar terakhir diingat per perangkat. Stok · Pelanggan · Menu masih di sistem lama.
- Yang sengaja beda dari papan: kartu "Kas laci / Rekening" diganti "Kas tercatat · semua kantong" + "Uang hari ini (laci · rekening)" — sistem lama tidak punya saldo per kantong, jadi tidak dikarang.

## Putaran 6 (19 Sep 2026) — layar Jual yang HIDUP + gambar barang + wadah literan bergunung
- **Layar dimorf, bukan digambar ulang** (`inti/dom.js` `pasang()`): pohon HTML baru dibandingkan dengan yang hidup, atribut/teks diselaraskan di tempat, anak dicocokkan lewat `data-k`/`id`. Elemen yang sama tetap hidup → isi gambar, gunung beras, dan angka bisa **bertransisi**; animasi masuk hanya berjalan saat elemen benar-benar lahir (chip per jalur, baris keranjang, lembar per jenis). Kotak isian yang sedang diketik tidak ditimpa.
- `inti/gerak.js`: `gulirkan()` (angka ber-`data-gulir` bergulir dari nilai lama ke baru: total keranjang, ditagih, diterima, kembalian, omzet hari ini), `terbangkan()` (tetes emas dari tombol yang diketuk ke bilah keranjang, bilahnya memegas), `sekali()`. Tab tersembunyi & "kurangi gerakan" → nilai akhir langsung.
- **Gambar sesuai barang** (SVG, isi naik-turun lewat `transform` supaya bertransisi di semua peramban): karung utuh (berangka 50/25), kemasan (kantong berlabel angka ukurannya), karung terbuka + serok (repack & literan yang diserok dari karung), dan **kotak wadah literan** dengan **gunung beras**.
- **Wadah literan** (keterangan owner 14 & 19 Sep; foto kotak kayu bergunung): delapan wadah (`DAFTAR_WADAH`), penuh ±50 kg, isi ulang saat tersisa ≤ 10 kg, di atas 60% masih menggunung lalu rata lalu turun (`WADAH_*` — angka KEBIJAKAN owner, kelak diatur dari layar Stok khusus wadah). Tinggi isi = isi saat terakhir **ditandai isi ulang** − literan merek itu yang terjual sesudahnya − literan di keranjang/struk parkir. Tombol "Wadah baru diisi ulang" ada di lembar jumlah literan → dokumen koleksi BARU `wadahLiteran` `{wadah, tipe 'isi', isiKg, tanggal, jam}`. **Alat ukur, BUKAN stok**: stok literan tetap dipotong dari kolam merek oleh mesin yang sama; sistem lama tidak mengenal koleksi ini dan cadangan sistem lama tidak memuatnya. Belum pernah ditandai → kotak bergaris putus bertanda "?" (tidak ditebak penuh); terjual melebihi isi tanda → selisihnya dilaporkan.
- **Tata letak seperti papan harga toko**: kemasan dikelompokkan per ukuran (5 · 10 · 20 · 25 · … kg), karung per 50/25 kg, tiap kelompok **dari yang termurah**; literan & repack dari yang termurah.

## Putaran 6b (19 Sep 2026) — kinerja di Mac + adegan cerita
- **Patah-patah di Mac** (`css/kinerja.css`): penyebabnya elemen ber-`backdrop-filter` yang bergerak / berisi gerak (belasan chip kaca buram masuk bergiliran, bola cahaya ber-`filter: blur`, latar `background-attachment: fixed`) → tiap bingkai latar dikaburkan & dicat ulang. Kini kaca buram hanya untuk permukaan besar yang diam (nav bawah, laci keranjang HP); chip/kartu/lembar memakai kaca tanpa buram (`--kaca-chip`, `--kaca-kartu`), latar jadi satu lapisan fixed (`body::after`), bola tanpa blur/transisi, chip `contain: layout paint`. Ringkasan: lapis cincin yang tetap tersembunyi pindah tanpa transisi (kelas `diam`).
- **Adegan** (`js/layar/adegan.js`, `css/adegan.css`; hanya `transform` & `opacity`, tidak menghalangi ketukan, dilewati saat tab tersembunyi / "kurangi gerakan"):
  - literan & repack masuk keranjang → **serok** dari wadah kotak (atau karung terbuka) → dituang ke kantong kertas (1–3 serokan menurut kg) → **diikat** → memegas; ≥ 13 L memakai karung kecil.
  - kemasan masuk keranjang → kemasan berlabel ukurannya jatuh ke **keranjang belanja** yang memantul.
  - nota dicatat (literan/kemasan) → **serah terima**: dua tangan toko (lengan emas, atas & bawah kemasan) → dua tangan pembeli (lengan platina) → berubah jadi alat bayarnya.
  - nota dicatat (karung terbesar nilainya) → karung **diangkut** dua tangan → tangan pembeli memberi → tangan toko menerima → jadi alat bayarnya. *(Diganti adegan muat putaran 9b; `adeganKarung` & CSS `.adegan.angkut` dibuang 3 Des 2026 — tak dipanggil siapa pun.)*
  - Kejujuran: hanya **Tunai** yang jadi uang; **QRIS** = ponsel ber-centang; **BON** = kertas bon bertulis "belum ada uang". Adegan nota hanya main sesudah tulisan SUNGGUH berhasil.
    **SL-7 (8 Des 2026)**: **Transfer** = ponsel + gedung bank tanpa centang, pita "Transfer masuk rekening — dicocokkan saat tutup hari" (dulu jatuh ke uang tunai);
    sisa pesanan ber-uang muka yang dibayar QRIS / Transfer digambar dengan alat bayar aslinya (`nota.caraAsli` dari `simpanNota`), bukan uang tunai.

## Putaran 7 (19 Sep 2026) — layar STOK: Beranda S9 + Wadah literan
- **Gudang** (papan S9 yang dikunci owner): empat pertanyaan, dijawab dari mesin yang sama —
  *Apa yang harus dibeli hari ini?* (laju jual 14 hari `hitungLajuPakai` × 7 hari − sisa, dibulatkan ke karung penuh; kemasan = "aduk N unit"; barang berisi tanpa gerak 14 hari DISEBUT tidak bisa dijawab) ·
  *Modal saya tidur di mana?* · *Apa yang tidak bergerak?* (tak terukur ≠ nol; atau cukup > 30 hari) · *Mana yang belum dicocokkan?* (hari sejak `penyesuaianStok`/`penyesuaianKemasan`; "belum pernah" paling atas).
- **Penilaian stok — temuan:** mesin lama (`hppTerakhirPerKg`, namanya menyesatkan) menilai dengan **rata-rata tertimbang**, sedangkan aturan owner 13 Sep = **harga beli terbaru**. Layar memajang **nilai di buku** (rata-rata; diuji = `nilaiSack + nilaiBags` mesin neraca) sebagai angka utama dan nilai bila **harga beli terbaru** (`hargaTerakhirPerKg`) sebagai pembanding berlabel. Mengganti penilaian = mengubah mesin beku & laba historis = keputusan owner.
- **Wadah literan**: kedelapan kotak wadah bergunung (gambar yang sama dengan layar Jual, ikut keranjang Jual yang sedang jalan), tombol "Baru diisi ulang", dan **Aturan wadah** yang diatur owner dari layar (penuh kg · minta isi ulang saat tersisa kg · daftar merek berwadah) → dokumen `wadahLiteran` bertipe `atur` (terbaru berlaku, riwayat tersimpan). Tetap ALAT UKUR, bukan stok.
- **Papan Kapur** (perubahan stok hari ini: barang masuk, adukan, cocokkan, barang kembali, isi ulang wadah, terjual per jam·barang) dan **Karantina** (yang belum diputuskan) — baca saja.
- Barang masuk · Adukan · Cocokkan · keputusan karantina masih lewat sistem lama (layar kerja ST1–ST6 menyusul).
- `gambar.js` = gambar barang bersama (Jual & Stok). `index.html`: penjaga muat-ulang SEKALI bila peramban memegang campuran modul lama & baru sesudah terbit.

## Putaran 8 (19 Sep 2026) — wadah literan diisi TAKAR demi TAKAR (koreksi owner)
Praktik toko (pesan owner 13–14 Sep, dikoreksi 19 Sep dengan foto): **tumpukan karung 50 kg di gudang → satu karung terbuka di belakang wadah ("stok wadah") → kotak wadah → dijual per liter**. Wadah diisi ulang dengan serok 1,8 kg, boleh dicampur beberapa merek (2 : 1, 1 : 1, …).
- **Gambar**: 50 kg = beras RATA sejajar bibir kotak; di atas itu MENGGUNUNG sampai 60 kg; di bawahnya permukaan turun. (Dulu 50 kg digambar menggunung.)
- **Lembar literan di Jual**: tombol "Wadah baru diisi ulang" diganti panel **− / + takar** (dilipat; dibuka dengan satu ketukan supaya tuts jual tidak terdorong) + "sampai rata" / "sampai menggunung" / "+ campur merek lain" + **ISI ULANG · CATAT n TAKAR**. Gambar wadah ikut naik selagi + diketuk (pratinjau); yang memutuskan "perlu isi ulang" tetap isi nyata. Isian yang melewati batas menggunung DITOLAK, tidak dipotong diam-diam.
- **Karung di belakang wadah** (per merek): tiap takar mengurangi karung terbuka merek ASALNYA; karungnya habis → satu karung baru otomatis diambil dari tumpukan (dokumen `karung`, ditulis lebih dulu, disebut di kabar). Karung yang belum pernah ditandai TIDAK dibuka diam-diam — sisanya "?".
- **Stok → Wadah literan** (S15): petak **W1–W8 menurut posisi di toko**, tiap petak = karung terbuka di belakang + kotak wadah di depan; rincian: sisa karung, perkiraan tumpukan gudang (= buku − karung terbuka − isi wadah), buka karung baru, samakan. **Atur susunan**: ‹ › memindah posisi, ketuk nama mengganti beras, tambah/lepas wadah, campuran bawaan per wadah, dan empat angka (rata, batas menggunung, batas isi ulang, isi satu takar).
- **Alat ukur, bukan buku**: buku stok merek tetap baru berkurang saat literan TERJUAL (mesin beku tak disentuh) — memotongnya lagi saat isi ulang = beras yang sama dipotong dua kali. Tiga tempat (tumpukan + karung terbuka + wadah) berjumlah sama dengan buku. Sumber tiap takar dicatat per merek, supaya keputusan owner soal **memindahkan buku untuk campuran lintas merek** kelak bisa diterapkan.
- Dokumen `wadahLiteran`: `isi` (samakan wadah) · `takar` {wadah, takar, kgPerTakar, kg, sumber[{merk, takar, kg}]} · `karung` {merk, kg 50} · `karungIsi` (samakan karung) · `atur` {penuhKg, puncakKg, isiUlangKg, takarKg, daftar berurut, resep}. Aturan lama tanpa `puncakKg` → sebanding bawaan (60/50 × rata).
- Adegan baru `adeganIsiUlang`: serok dari karung terbuka ke kotak wadah, permukaannya naik dari isi lama ke isi baru.

## Putaran 9 (21–22 Sep 2026) — RANTAI STOK bertingkat: karung di belakang wadah BERNAMA, diambil dari tumpukan gudang
Koreksi owner 21 Sep: nama seperti "IR64 Elevate / Ascent / Apex / IR42 Value / Select" itu **jenis beras + kelas mutu** (nama JUAL wadahnya), bukan merek; karung yang berdiri di belakang tiap wadah punya **nama karungnya sendiri** (Tawon, Kumala, PM, …, atau nama lama seperti IR64 Apex) dan diambil dari **karung sumber di GUDANG**. Tiap tingkat berkurang lewat jalurnya sendiri, dan jumlahnya harus menutup:
- **Karung terbuka = NAMA × TEMPAT** (temuan tinjau 22 Sep): satu kolam per nama di tiap tempat (di belakang wadah W, atau '' = bahan campuran). Karung "IR64 Apex" yang dibuka di belakang wadah Angsa TIDAK tergambar/terpotong di wadah IR64 Apex; nama yang sama boleh berdiri di belakang dua wadah dan dihitung terpisah. Tiap takar mencatat `sumber[].dari` (tempat asal: wadah senama yang memegangnya → karung bahan campuran yang masih berisi → karung senama di belakang wadah lain → bahan campuran). Karung yang wadahnya sudah berganti karung disebut YATIM dan tampil di "Karung terbuka lain · dulu di belakang wadah W".
- **Buka karung** (Stok → Wadah literan → rincian → "karung lain…" memilih nama dari tumpukan gudang yang masih ada, lalu "Buka 1 karung X dari tumpukan gudang"): dokumen `karung` kini membawa `wadah` (di belakang wadah mana) atau `lepas: true` (karung bahan campuran). **Tumpukan gudang nama itu turun satu karung saat itu juga** — tanpa menulis buku mesin lama. Nama yang tidak ada di buku gudang ditolak; tumpukan yang menurut buku sudah habis tetap boleh dibuka tapi diperingatkan (bukunya yang mungkin salah → cocokkan).
- **Takar**: mengurangi karung bernama itu (`takar.sumber[].merk` = nama karung), menaikkan wadah; karung habis → karung baru otomatis dari tumpukan nama yang sama (dokumen `karung` otomatis membawa `wadah`), kabarnya menyebut tumpukan gudang turun dari berapa ke berapa. Campuran bawaan wadah = karung di belakangnya bila owner belum menyetel resep.
- **Literan terjual**: wadah turun & buku turun (mesin beku, tak disentuh).
- **Pindah nama** (`pindahNama()`): takar dari karung K ke wadah N (K ≠ N) = beras yang akan dijual & dipotong buku sebagai N, jadi di rantai stok ia **keluar dari K dan masuk ke N** — tumpukan K tidak "naik lagi" sesudah ditakar, tumpukan N tidak turun. Hanya takar SESUDAH hitungan gudang (cocokkan) terakhir nama itu yang dihitung: hitungan fisik sudah menyerap pindahan sebelumnya (menghitungnya lagi = dipotong dua kali). Buku mesin lama TIDAK diubah — ini alat baca; memindahkan buku sungguhan tetap keputusan owner (menyentuh nilai persediaan/HPP & sistem lama).
- **Identitas yang dijaga uji**: `tumpukan + karung terbuka + isi wadah = buku − pindah keluar + pindah masuk`, untuk SEMUA nama, memakai angka MENTAH (lupa mencatat isi ulang membuat wadah "minus" & karung "kelebihan" sebesar itu juga — saling menutup, tumpukan tidak bergeser diam-diam). Nama yang cuma pernah masuk sebagai karung 25 kg dibuka per 25 kg (`beratKarungBuka`).
- **Stok → Gudang**: kartu kelima **"Berasnya ada di mana?"** — tiap nama beras: tumpukan (berapa karung, digambar kotak-kotak kecil) · karung terbuka · wadah · buku · pindah nama; yang belum ditandai ditulis "?", bukan 0. Petak W1–W8 menampilkan nama karung di belakangnya ("karung Tawon ±44,6 kg"); "Karung terbuka lain" = karung yang tidak di belakang wadah mana pun (bahan campuran, atau karung lama yang wadahnya sudah berganti karung), bisa dibuka dari sana juga.
- Adegan baru `adeganBukaKarung`: satu karung diangkat dari tumpukan gudang (angkanya turun) → mendarat & dibuka di belakang kotak wadah.
- **Tinjau 22 Sep** (alur 9 agen atas izin Ultracode owner: 3 peninjau + 1 pembantah per temuan; 21 temuan mentah, 6 terbukti — semua ditambal & diuji): karung senama di dua tempat dijumlah (→ nama × tempat); nota literan di MENIT yang sama sesudah samakan tidak dipotong (→ pemutus seri id seperti takar); rework karantina (`penyesuaianStok` `dariRework`, `kgFisik` null) dianggap hitungan gudang (→ dilewati, juga di kartu "belum dicocokkan"); campuran satu baris yang menyalin nama karung di belakang wadah ikut tersimpan lalu terpaku ke nama lama (→ dianggap bawaan, tidak disimpan); "samakan sisa karung"/"pakai angka ini" dengan kotak kosong menulis 0 kg / rata (→ ditolak); calon karung tidak memberi tahu nama yang sudah terbuka di belakang wadah lain (→ disebut).
- Catatan lama (sebelum 21 Sep, tanpa kolom `wadah`) tetap dikenali sebagai karung di belakang wadah senama. Cadangan toko untuk uji lokal boleh di akar, `_privat/`, atau `_arsip-mockup/` (semua di-gitignore; yang terbaru menurut tanggal di namanya).

## Putaran 9b (22 Sep 2026) — adegan angkut: panggul, motor/mobil, tuang & jahit (permintaan owner)
- **Karung 50 kg masuk keranjang** → `adeganPanggul`: orang mengangkat karung dari lantai ke pundaknya. **Kemasan ≥ 10 kg** sama (kemasan 5 kg tetap jatuh ke keranjang belanja).
- **Setengah karung** (1,5 = 25 kg dari karung 50 kg; tuts koma kini boleh untuk karung) → `adeganTuangJahit`: karung 50 kg diangkat & dimiringkan, dituang ke karung bekas sampai separuh, lalu mulut karung bekas dijahit.
- **Nota dicatat** → `adeganMuat`: orang yang memanggul berjalan ke kendaraan, menaruh muatan, kendaraan pergi (roda berputar) → jadi alat bayar. Kendaraan dihitung **per nota** (`kendaraanUntuk`): karung > 3 → **mobil** (bak terbuka), selain itu **motor**; kemasan ≥ 10 kg sama seperti karung; kemasan 5 kg > 20 → mobil, > 1 → motor; literan > 10 L → motor; repack > 10 kg → motor. Tidak ada yang memenuhi → serah terima tangan seperti sebelumnya.
- Teknis: grup yang dianimasikan CSS tidak boleh membawa atribut `transform` (CSS `transform` menimpanya → gambar terlempar ke pojok) — posisinya di grup pembungkus.

## Putaran 9c (23 Sep 2026) — nota: TERIMA UANG dulu, baru barangnya (koreksi owner)
- Tiap nota dicatat, adegan PERTAMA = `adeganTerimaUang`: tangan pembeli datang membawa alat bayar, tangan toko menyambut, alat bayarnya berpindah ke tangan toko, pembeli mundur. Tunai = uang (bayar sebagian: + kertas bon kecil), QRIS = ponsel bercentang, **BON = kertas bon, bukan uang**. Keterangannya: "Uang diterima · Rp… · kembali …" / "QRIS masuk" / "Dicatat BON — belum ada uang".
- Sesudahnya (jeda 200 ms) disusul adegan barang: `adeganMuat` (motor/mobil) atau `adeganSerahTerima` — keduanya kini tanpa alat bayar (uangnya sudah tampil duluan), keterangannya menyebut barangnya.

## Putaran 10 (22 Sep 2026) — PINDAH BUKU untuk takar lintas nama (keputusan owner: pilihan A)
Sebelumnya takar dari karung nama lain (Tawon → wadah Perahu Layar) hanya dibetulkan di TAMPILAN (`pindahNama`), bukunya tidak: buku Tawon tetap tinggi, buku Perahu Layar turun terus (akar stok minus). Owner memilih **A**: tiap catat takar yang memakai karung nama lain juga **memindahkan buku** — keluar dari karung asalnya, masuk ke nama wadah **dengan modal karung asalnya**.
- Ditulis sebagai satu dokumen `produksiKemasan` **jadi karung utuh** (`jadiKarungUtuh: true`, `merkTujuan` = nama wadah, `sumberList` = karung asal, `kgDipakai` = `ukuranKemasan` × 1 unit, `hppSumberPerKgDipakai` = modal rata-rata tertimbang sumber, `dariTakar: true`, `takarId`; tanpa upah/kantong). Jalur ini sudah dibaca `hitungStokKarungPerMerk` di kedua sistem (pembuatannya dari layar Adukan dicabut 23 Agu, pembacaannya sengaja tetap) — **mesin beku tidak disentuh (28/28)**, `hitungStokKemasan` melewatinya (bukan kemasan jadi), sistem lama ikut benar.
- Dokumen takarnya menunjuk `produksiId`; `pindahNama()` (layar) melewati takar yang pindahannya sudah ada di buku — catatan lama (sebelum putaran ini) tetap dihitung di layar seperti dulu. Semua dokumen satu catat masuk satu `writeBatch`.
- Papan Kapur: "Pindah nama di buku (takar wadah): Tawon 5,4 kg → Perahu Layar ↔ 5,4 kg". Kabar catat menyebut "BUKU: Tawon −5,4 kg → Perahu Layar +5,4 kg (modal ikut)".
- Takar dari karung SENAMA tetap alat ukur saja (buku baru dipotong saat literan terjual).

## Putaran 11 (23 Sep 2026) — layar Stok yang MENCATAT: Barang masuk (ST1) & Cocokkan (ST3)
Dua tombol di Stok → Gudang kini sungguhan (Adukan masih ke sistem lama). Logika di `stok-catat-logika.js` (tanpa DOM, dijaga `uji_stok_baru.py`); bentuk dokumen PERSIS sistem berjalan supaya kedua sistem membaca angka yang sama — mesin beku tidak disentuh.
- **Barang masuk**: satu mobil = satu dokumen `batchMasuk` {tanggal, jam, pemasok, biayaBongkar, caraBayar tunai|utang, merkList[{id, merk, satuan karung, jumlahKarung, beratKarung, totalKg, hargaPerKg, subtotalHarga}]}. Upah bongkar dibagi ke modal per kg menurut kg (`hitungHppMerkDalamBatch`); "utang" = bon pemasok (masuk `hitungUtangPemasok`, beras saja — bongkar selalu tunai). Draf hidup di localStorage perangkat sampai disimpan. Penjaga: pemasok wajib, baris terisi tapi tak lengkap DITOLAK menyebut barisnya, nama dua kali ditolak, < minimal karung per mobil ditanya (dua ketukan). Harga lalu disebut; beda > 10 % disebut. **Koreksi** menimpa dokumen yang sama (`alasanKoreksi`, `riwayat`), **hapus** beralasan mencabut batch + pasangan beli-jadi (`dariBatch`) dan menulis jejak ke koleksi baru `bukuHapus`; batch fondasi (stokAwal / tutupBuku) tidak diubah/dihapus. Baris bal (beli jadi) tidak dibuat/diubah dari sini.
- **Cocokkan** (tab beras / kemasan jadi / kantong): tiap barang tercatat vs dihitung; beras diketik karung × isi (50/25) + kg lepas; ✓ = cocok persis. Selisih SELALU kg/unit DAN rupiah (× modal saat itu, dikunci di dokumen): `penyesuaianStok` {kgSistem, kgFisik, selisihKg, alasan, nilaiRp, hppPerKgSaatOpname}, `penyesuaianKemasan` {unitSistem, unitFisik, selisihUnit, …}, `stokBahanKemasan`/`stokBahanLiteran` {tipe opname, jumlah, hargaTotal 0, pcsSistem, pcsFisik, catatan, nilaiRp, hargaPerPcsSaatOpname}. Penjaga (pola sistem berjalan): selisih > batas % wajib alasan; angka aneh (> 2× tercatat + 10) dua ketukan; stok bertambah > ambang rupiah dua ketukan ("beras tidak tumbuh sendiri"); simpan sebagian dua ketukan; barang yang sama dicocokkan lagi < 10 menit dua ketukan (kejadian Perahu Layar 26 Agu). Rework karantina bukan hitungan fisik. Nama wadah menyebut rincian tumpukan + karung terbuka + wadah. Hitungan keliling tersimpan di localStorage sampai disimpan.
- **Atur** (angka owner, koleksi baru `aturanToko`, id `catatStok`): minimal karung per mobil (60), tempo bon pemasok (21 hari), selisih wajar (3 %), ambang stok bertambah (Rp250.000) — bawaan = angka sistem berjalan.
- Uji asap di cadangan toko: kolom dokumen barang masuk & cocokkan yang dihasilkan wajib dikenal cadangan (kolom tambahan sistem baru — `jam`, `alasanKoreksi`, `riwayat` — disebut eksplisit).

## Putaran 12 (23 Sep 2026) — ADUKAN (ST2 "Timbangan Adukan") & keputusan KARANTINA
Tombol ketiga di Stok → Gudang (Adukan) dan tab Karantina kini sungguhan. Logika di `stok-adukan-logika.js` & `stok-karantina-logika.js` (tanpa DOM, dijaga `uji_stok_baru.py`); mesin beku tidak disentuh — `bagiBiayaAdukan` dipakai apa adanya.
- **Adukan**: bahan = karung dari tumpukan gudang (nama + kg; "+1 karung 50" / "+25 kg") dan/atau kemasan jadi 50/25 kg yang dibongkar; hasil = baris nama · ukuran (5/10/20/25/50) · unit · kantong (jenis untuk ukuran itu, lembar = unit, boleh diubah, atau "tanpa"); upah kemas. Kartu paling atas = **timbangan**: kg & rupiah bahan masuk ⇄ hasil jadi, susut disebut (terserap ke modal hasil). SATU ADUKAN = SATU KESATUAN BIAYA: bahan (kg × modal rata-rata / unit × modal kemasan) + kantong (lembar × modal per lembar, `hitungStokBahanKemasan`) + upah, dibagi ke tiap hasil menurut kg, sisa pembulatan ke baris terakhir → Σ persis. Dokumen `produksiKemasan` PERSIS `simpanProduksi` index.html (sumberList/kgDipakai/sumberKemasanList/kgKemasanDipakai/upahRepacking hanya di dokumen pertama; batchProduksi/barisKe/jumlahBaris; jadiKarungUtuh false; kolom tambahan `jam`) + pasangan `stokBahanKemasan` {id = id produksi + 1, tipe pakai}. Penjaga (urutan simpanProduksi): baris tak lengkap ditolak menyebut barisnya; bahan = hasil (lingkaran) ditolak; stok bahan / kemasan / kantong kurang, kantong dipilih tanpa lembar ("terhitung GRATIS"), susut > 15 % — masing-masing dua ketukan. Draf di localStorage `miqbal_baru_draf_adukan`. Adegan: karung dituang, kemasan hasil muncul satu per satu.
- **Buku adukan** (beli-jadi kedatangan & pindah buku takar tidak ikut; rework karantina tampil tapi tidak bisa diubah): rincian biaya & pembagian per hasil, timbangan, jejak koreksi. **Koreksi** = TOTAL biaya yang benar → dibagi ulang ke semua baris (`simpanKoreksiHpp` cabang adukan: pengganti ber-`koreksiDari`, lama ditandai `dikoreksiOleh`); alasan wajib; baris seadukan tidak lengkap ditolak. **Hapus** = seluruh adukan + pasangan kantong id + 1 (`hapusProduksi`), alasan wajib, dua ketukan, jejak ke `bukuHapus`; DITOLAK bila hasilnya sudah terjual/terpakai sehingga stok kemasan jadi minus (koreksi saja).
- **Karantina**: tiap barang punya empat pilihan dengan kalimat akibatnya, dan penjaga yang sama menentukan apa yang tampil dan apa yang ditulis. *Ternyata layak jual* (alasan wajib) = retur dikoreksi `kondisi 'utuh'` + `koreksiKondisi` dan kartu `layak_jual` — tanpa dokumen stok (mesin membaca retur utuh sendiri; laba tanggal retur naik); ditolak bila sudah pernah di-rework, stok tidak dikenal, retur tahun lain; cocokkan sesudah retur → dua ketukan. *Rework* = kemasan → dokumen produksi tanpa bahan (modal = rata-rata produk sekarang, `catatan` "Hasil rework dari karantina (retur id …)"), karung → `penyesuaianStok` `dariRework` nilai Rp0 — barangnya dulu, statusnya belakangan, satu writeBatch. *Balik ke pemasok* / *Buang* = status saja, dua ketukan, kalimat jujur: kerugiannya SUDAH tercatat saat retur, laba tidak berubah lagi. Retur yang sudah dikoreksi utuh menolak rework/buang/balik (barang bergerak dua kali). Beda dari sistem lama: ditulis writeBatch dari salinan perangkat ini (bukan transaksi baca-ulang server) — putuskan dari satu perangkat.
- Belum: adukan "menunggu owner" dari tablet (menyusul bersama layar tablet), bal/beli-jadi, kantong (ST4), tempat (ST5), HPP (ST6).

## Putaran 13 (23 Sep 2026) — layar PELANGGAN: Kenali (PL1) · Bon (PL2) · THR (PL3)
Layar keempat hidup: `layar/pelanggan.js` + `css/pelanggan.css`; logika di `pelanggan-logika.js` (Kenali + THR) dan `bon-logika.js` (Bon), tanpa DOM, dijaga `uji_pelanggan_baru.py`. Orang = nama yang diketik di nota (`kunciPelanggan`, sama dengan sistem berjalan); "sekarang" = jam perangkat (mode cadangan: saat unduh).
- **Kenali** (dikunci owner 18 Sep: Sketsa · Tampah · Belanja · Jam · Minggu · Benang · Hafalan): tiap orang punya SKETSA dari cip ciri di kartunya (kerudung/peci/kacamata/uban; lencana = naik apa & beli apa); Tampah bertanya ciri yang membelah sisa paling rata; Belanja menebak orang dari nota besar tanpa nama hari ini (≥ batas owner) → "ini dia" menulis ulang `namaPelanggan` di semua baris nota itu (satu nota = `grupNota` → `trxId` → satu baris; nota sistem baru & keranjang index.html hanya ber-`trxId` — sebelum putaran 25 terpecah per baris); Jam dinding & Minggu dari kedatangan nyata (selang = median hari antar-kedatangan, ≥ 3 hari; bangku kosong = ≥ N× selangnya sendiri); Benang = koleksi baru `pelangganTitip` (yang datang bukan orangnya; bukan penyatuan nama); Hafalan = kuis dari yang bercip (nilai per HP di localStorage). **Kartu** = `pelangganCatatan` {id = kunci, nama, catatan, ciri, rute} persis simpanCatatanPelanggan — `ciri` ditulis gabungan cip, `rute` = arah → gerbang KR1 sistem lama membaca "dikenali" yang sama; kolom baru cip[], arah, asli, kontak, biasa. Nama kembar hanya DITAWARKAN; SATUKAN = owner memutuskan → semua dokumen bernama itu ditulis ulang atas satu nama (batas 180 dokumen = satu writeBatch), kartu lama dihapus sesudah isinya ikut ke kartu yang dipakai (bon dihentikan, batas bon, tempo faktur, alamat, NPWP — bila keduanya punya, yang lebih ketat; PBP-2) dan tautan cek bon nama lama ikut menunjuk nama yang dipakai; DITOLAK dengan kalimatnya selama tingkat harga / harga khusus, kartu NFC, atau order rutin masih atas nama lama; sesudah tutup buku, ringkasan tahun yang diarsip TETAP bernama lama (tidak ditulis ulang): nama yang hanya hidup di ringkasan ditolak, selain itu pratinjau & kabar menyebutnya (PBP-10); "bukan kembar" dicatat di `aturanToko/pelangganKembar`.
- **Bon** (Buku · Papan · Umur): angka dari mesin beku `hitungPiutang`; rincian FIFO = rincianBelumLunas index.html; status menurut aturan owner (tagih sesudah N hari, macet = tertua > M hari DAN tanpa pembayaran selama itu; janji bayar dari tagihan). Tagih = kalimat kirimTagihanPiutang + salam owner, nomor dari kartu (0812… → wa.me/62812…), dicatat ke koleksi baru `tagihPelanggan` {kunci, nama, tanggal, jam, janji, sisa}. Bayar = `piutangMutasi` {tipe bayar, namaPelanggan, nominal, tanggal, jam, caraBayar Tunai|QRIS, catatan, dicatatDi} persis simpanBayarPiutang (+ `dibawaOleh` bila pengantarnya orang lain); tidak boleh melebihi sisa; LUNAS hanya bila nol. Hapus buku = {tipe hapusBuku, alasan, …} persis simpanHapusBuku: alasan wajib + dua ketukan, kalimat jujur "bukan uang masuk — kerugian bulan ini".
- **THR** (Daftar setia · Meja bingkisan · Amplop): `thrPelanggan` {tahun, kunci, nama, bentuk, nilai, tanggal, jam} (kolom catatThrPelanggan) + `serah`/`serahTanggal`; satu THR per orang per tahun; usulan dari sisa amplop; catatan siapa dapat apa — bukan catatan uang.
- **Atur** (`aturanToko/pelanggan`): bangku kosong (× selang), nota yang perlu nama, waktunya ditagih, macet, anggaran THR, salam tagihan, cip ciri (+ kelompoknya), arah, urusan titipan, alasan hapus, bentuk THR — baris yang masih dipakai tidak bisa dihapus.
- Uji asap di cadangan toko: kunjungan layar = pasangan nama×hari nyata, belanja bernama = baris nyata, sisa bon = mesin beku, kolom dokumen bayar/hapus/kartu dikenal, kop tagihan tetap.

## Putaran 14 (23 Sep 2026) — layar MENU (N1 + pita jam N9) & SISTEM (SS1–SS5)
Layar kelima hidup: `layar/menu.js` + `css/menu.css`; logika `menu-logika.js` (prefiks `mn`) & `sistem-logika.js` (`ss`), tanpa DOM, dijaga `uji_menu_baru.py`. Kelima petak nav kini hidup — tidak ada lagi petak yang "mengaku belum ada".
- **Menu = rangka laci N1** (dikunci owner 16 Sep: "pertahankan desain UI di layar N1"; CSS `.mn-*` diambil mentah dari helmet N1): kepala kelompok buka-tutup (diingat per perangkat), tiap baris ikon + judul + sub + angka + keterangan; lencana merah = belum beres. Laci PALING ATAS = **pita jam** (N9): tujuh pekerjaan yang jamnya terbaca (nota meja, rinci karcis, tutup hari, belanja, buku bon, opname, katalog) di bagian hari SEKARANG — tujuh baris selalu tujuh dan tidak berpindah tempat; laci "Ganti bagian hari" tertutup sejak lahir. Di bawahnya sepuluh laci N1 (Buku besar · Alat toko · Toko ini) **+ dua baris Sistem** (Lokasi, Pengingat) di "Toko ini" — keluarga Sistem lahir sesudah Menu dan desainnya berkata "di bawah Menu". Baris "Akun & PIN" desain menjadi "Peran & persetujuan": sistem baru tidak punya kolom PIN (aturan tetap; kunci perangkat diatur di perangkatnya).
- **Semua angka DIBACA** dari data toko lewat mesin yang sama (hitungUtangPemasok, hitungPiutang, hitungLabaBersihRentang, hitungNeraca, kasPada, hitungKasbon, hitungStokKarungPerMerk …); tidak ada angka yang lahir di layar Menu. Yang belum bisa dihitung ditulis begitu (kas & kekayaan tanpa titik kas), tidak ditebak.
- **Tujuan tiap baris**: layar sistem baru dibuka lewat PENANGAN yang sama dengan ketukan di layar itu (`stok.buka(lembar|tab)`, `pelanggan.buka(keluarga, orang)`), lembar Sistem di dalam Menu, atau **sistem lama** (Pemasok, Harga, Laba, Setelan, Tutup Hari, Harian, Bulanan — belum ada di sini): kabarnya menyebut halamannya + tautan `../index.html` (tidak ada tautan dalam ke halaman sistem lama; index.html tidak disentuh).
- **Empat dasar penyusunan lain** = tab (rangka laci yang sama): **Tanya** (N2: sepuluh pertanyaan, jawabannya kelihatan sebelum diketuk), **Jam** (N5: lima laci bagian hari), **Orang** (N6: satu nama seluruh buku — dua sisi buku, pemasok, pembeli, pegawai, yang menulis), **Tertutup** (N8: pintu yang tertutup berikut sebab & pembukanya; yang sudah terbuka — hapus buku sejak putaran 13 — ditulis terbuka). **Cari** layar / merek / nama orang sungguh mengetik.
- **Sistem (SS1–SS5, dikunci 19 Sep) sebagai lembar Menu**, angka & daftar owner di `aturanToko/{perangkat,peran,cadangan,lokasi,pengingat}` (bawaan = angka desain):
  - **Perangkat & antrean (SS1)**: kartu dari `perangkatStatus` (denyut sistem lama; sistem baru kini menulis denyutnya sendiri `aplikasi 'baru'` + pemegang + lokasi); **antrean = catatan yang sungguh belum diakui server** (`hasPendingWrites` tiap dokumen, bukan hitungan sendiri) — dikirim Firestore sendiri, tidak ada tombol kirim, tidak ada yang bisa dibuang; "Periksa: sudah sampai semua?" = `waitForPendingWrites` berbatas waktu. Jejak = `logAktivitas` **150 tulisan terakhir** (koleksi berbatas `batas` di koleksi.js — bukan seluruh riwayat), "belum sampai" = masih di antrean. Pemegang perangkat ini (daftar Atur, Owner tak terhapus) → kolom `oleh`/`diubahOleh` tulisan berikutnya (bawaan Owner = sama dengan dulu). Nama perangkat = kunci localStorage yang sama dengan sistem lama.
  - **Peran & persetujuan (SS2)**: 13 tindakan × (Ben, karyawan) → boleh sendiri / minta owner / tidak boleh (ketuk memutar; owner selalu boleh, dijaga dua lapis); papan persetujuan membaca koleksi baru `persetujuan` (ditulis tablet karyawan kelak — sekarang kosong dan mengaku); tolak wajib alasan; "setujui semua yang kecil" ≤ batas Atur.
  - **Cadangan & simpanan (SS3, pilihan C)**: UNDUH berkas = bentuk `unduhBackup()` sistem lama (versi 5, cap era tutup buku dari saldo pembuka) + koleksi baru, tanpa jejak & denyut; tiap unduhan dicatat ke koleksi baru `cadanganCatatan`; kalender 14 hari; kuota = ukuran localStorage alamat ini (simpanan lokal SISTEM LAMA) vs ±5 MB dengan laju ±62 KB/hari (PERKIRAAN, pengukuran 15 Sep) + `navigator.storage.estimate`; memulihkan dari berkas TETAP lewat Setelan sistem lama (tidak dibangun; keputusan owner dua kali cadangan).
  - **Lokasi (SS4, fondasi)**: daftar lokasi (tepat satu utama), lokasi perangkat ini → kolom `lokasi` pada tiap tulisan berikutnya (hanya bila owner menyetelnya); pindah stok = DUA catatan `pindahStok` (keluar di asal, masuk di tujuan; ≤ stok asal; pengantar dari daftar) — buku mesin lama tidak disentuh; laporan per lokasi membaca kolom `lokasi` (catatan lama = lokasi utama); tumpukan per lokasi menutup buku (identitas diuji). Lokasi berisi stok / dipakai perangkat / utama tidak bisa dihapus.
  - **Pengingat (SS5, pilihan B + C)**: lima sumber dari data — bon pemasok (tanggal bon + tempo `aturanToko/catatStok`), janji bayar (`tagihPelanggan`, gugur bila sudah membayar sesudah ditagih), kantong menipis (laju pakai 14 hari; tanpa laju TIDAK ditebak), opname rutin, cadangan berkas; hari-sebelum per jenis, penerima Owner/Ben; keadaan (selesai dengan catatan — wajib bila lewat; tunda berbatas; WA janji = kalimat tagihan Pelanggan, kedua kali sehari ditanya) di koleksi baru `pengingat`. "Selesai" tidak mencatat uang.
- Uji asap di cadangan toko: angka laci pemasok & piutang = mesin beku; pita = silang jam; berkas cadangan sistem baru memuat SEMUA koleksi cadangan lama dengan jumlah yang sama.

## Putaran 15 (23 Sep 2026) — WADAH DIJUAL (keputusan owner 17 Sep) & STRUK (JS3-A + JS3-C, dikunci 18 Sep)
Dua sisa keluarga Jual. Logika di `wadah-jual-logika.js` (`wj`) dan `struk-logika.js` (`st`), tanpa DOM, dijaga `uji_jual_baru.py`; layarnya menumpang `jual.js`.
- **Wadah = barang dagangan** (owner 17 Sep: "6 L literan + kemasan Kembang 5 kg Rp2.000 = ditagih"; sistem lama mencatat wadah HANYA sebagai biaya lewat `biayaKemasanLiteran`, nol yang pernah ditagih). Jalur **Wadah** di rak Jual: kantong kemasan & karung bekas per LEMBAR, tiap lembar jadi **baris nota sendiri** (`jenis: 'wadah'` — jenis BARU: mesin stok beras tidak menyentuhnya, mesin laba membacanya seperti baris lain), menambah omzet; buku kantong/karung bekas dipotong lewat dokumen `pakai` (id nota + 1) di koleksi bahannya — pola yang sama dengan kantong literan. Jenis wadah = kunci koleksi bahan sistem lama (`5kg_kembangbmw` … di `stokBahanKemasan`; `paperbag5l/10l`, `karungbekas` di `stokBahanLiteran`), jadi stok & modal dibaca mesin beku yang sama (`hitungStokBahanKemasan/Literan`, `hargaBahanLiteranEfektif`).
- **Harga jual per lembar = katalog BARU `hargaWadah`** (id = jenis; diatur owner dari jalur Wadah › "Atur harga jual wadah"). Yang belum diberi harga TIDAK tampil di rak (bukan Rp0). Lantai **Rp100/lembar** (Rp1–99 ditolak: kejadian Rp1.000 untuk 1.000 lembar → Rp1/lembar). Jangan pakai nama `katalogHargaKemasan` — itu harga beras dalam kemasan.
- **Modal**: kantong = rata-rata beli dari buku; paper bag/karung bekas = harga efektif yang sama dengan biaya literan. Wadah yang **belum pernah dibeli tidak punya modal Rp0** — baris notanya ditulis TANPA `hppTotalSaatJual`, sehingga mesin laba menaruhnya di "tanpa HPP" (omzet ada, margin belum bisa disebut), bukan margin 100 %. Modal di buku di bawah Rp100/lembar dilaporkan **PERIKSA** (catatan beli salah satuan; laba wadah itu tergambar terlalu besar sampai dibetulkan di sistem lama). **Karung bekas = hasil samping**: tidak dibatasi buku (bukunya tetap dipotong).
- **Repack** (lembar jumlah repack): pilih wadahnya (merek → ukuran, semua jenis buku tampil, yang tanpa harga jual ditandai), **lembar bebas** dengan saran = kg ÷ muatan dibulatkan KE ATAS (25 kg = 1 karung bekas — aturan owner 15 Sep), lalu **Dijual ke pembeli** (baris wadah sendiri; wadah tanpa harga jual DITOLAK dengan arahan) atau **Ditanggung toko** (biaya masuk `hppTotalSaatJual` baris repack: `kemasanRepack`, `jumlahKemasanRepackDipakai`, `biayaKemasanRepack` + dokumen pakai). **Upah repack** per nota (owner 16 Sep: fleksibel, boleh nol) melekat ke baris repack (`upahRepack`, ikut `hargaTotal` seperti `pembulatan`) — dipertahankan saat baris dibangun ulang (+/−, nego). Semuanya memegang buku kantong juga saat diparkir. Belum: sumber beras "kemasan dipecah" (itu ranah Adukan) dan ukuran 3 kg (tidak ada di buku kantong).
- Pembatalan nota mencabut dokumen pakai wadah (buku pulih). Kolom BARU milik sistem baru di baris `penjualan`: `jenisWadah`, `kemasanRepack`, `jumlahKemasanRepackDipakai`, `biayaKemasanRepack`, `upahRepack`. Di sistem lama baris `wadah` tampil dengan `namaProduk` (jumlahnya "—"); **jangan** mengoreksi jumlahnya dari lembar koreksi sistem lama (`jumlahTrx` null) — batalkan saja dari sistem baru.
- **Struk** (JS3-A + C): satu penyusun untuk **kertas 58 mm (30 kolom) / 80 mm (42 kolom)** dan **WhatsApp** (isi sama, `*tebal*`, tanpa spasi pengisi) — hanya MENYUSUN nota yang tersimpan, tidak ada angka baru: kop (nama/alamat/telp), hari-tanggal-jam, nama pembeli, "Dilayani <oleh>", baris barang (kotor = hargaTotal + potongan − pembulatan − upah, jadi **baris + potongan + pembulatan + upah = TOTAL** — diuji), Potongan, Pembulatan Rp500, upah repack, TOTAL, tukar (barang kembali / DIBAYAR PEMBELI), BON a.n. + **sisa bon dari mesin piutang**, Bayar/Uang diterima/Kembali, "(catatan ini sudah dibatalkan)", kalimat kaki. Yang tidak muat DIBUNGKUS ke baris berikutnya, tidak dipotong. Dibuka dari "Nota barusan › Struk" dan dari tiap baris kartu **Hari ini** (nota lama: `trxId` → `grupNota` → satu baris).
- **Kirim WhatsApp** = `wa.me/?text=` TANPA nomor (WhatsApp yang bertanya ke siapa; nomor pembeli tidak disimpan — sama dengan sistem lama). **Cetak** = teks yang sama lewat dialog cetak perangkat (`#cetakStruk`, satu-satunya yang tampil saat print, lebar 58/80 mm) — printer struk tertanam baru ada di tablet karyawan (belum dibangun). Tiap struk yang keluar dicatat di koleksi BARU **`strukKeluar`**; "N struk keluar hari ini" di lembar.
- **Setelan owner** `aturanToko/struk`: kop, kalimat kaki, lebar kertas, yang disertakan (rincian / sisa bon / kaki / siapa yang melayani — bisa ditimpa per struk), **aturan otomatis** sesudah nota tersimpan: cetak (tidak / tunai saja / semua) & WhatsApp (tidak / bon saja / semua), dan **pilihan per pelanggan** (ikut aturan / selalu WA / selalu cetak / tidak perlu — mengalahkan aturan). Bawaan: keduanya MATI. WA otomatis membuka jendela baru tanpa ketukan → bisa DITAHAN peramban HP; kalau begitu dikatakan di kabar, tombolnya tetap ada. MDR QRIS = catatan toko, tidak dicetak.
- Id dokumen nota kini MENAIK (`idUnikMenaik`): dalam satu milidetik pecahan acak bisa membalik urutan baris — struk mengurutkan baris menurut id.

## Putaran 16 (23 Sep 2026) — layar Stok: KANTONG (ST4-B+C) · TEMPAT SIMPAN (ST5-A) · HPP / MODAL (ST6-A+B)
Tiga lembar baru dari tombol baris kedua di Stok → Gudang (juga dari kotak cari Menu). Logika `stok-kantong-logika.js` (`kt`), `stok-tempat-logika.js` (`tp`), `stok-hpp-logika.js` (`hp`), tanpa DOM, dijaga `uji_stok_baru.py`.
- **Kantong**: beli kantong kosong & paper bag **per batch** (jenis · jumlah · harga per LEMBAR · toko) → dokumen `stokBahanKemasan`/`stokBahanLiteran` bentuk `simpanBeliBahanKemasan` sistem lama + kolom baru `hargaPerPcs` (yang DIKETIK), `jam`, `toko`. Harga per lembar TIDAK pernah diambil dari total ÷ jumlah saat mengetik; di bawah lantai (Rp100) ditanya "per LEMBAR?"; lonjakan > batas % vs beli terakhir ditanya (dua ketukan). **Tunai saja** — mesin arus kas menghitung tiap `tipe 'beli'` sebagai uang keluar laci; bon kantong tidak punya buku di mesin mana pun (desain "bon" tidak dibangun). Rak = tumpukan per jenis (tinggi = sisa; merah bila cukup < hari aman menurut `hitungLajuPakai`); buku beli (dokumen lama ditandai "harga = total ÷ jumlah"); hapus batch beralasan + dua ketukan, **ditolak bila membuat buku minus** (lembar sudah terpakai — arahnya Cocokkan); jejak `bukuHapus`. Riwayat harga per jenis ▲▼. Karung bekas tidak di sini (hasil samping). Atur `aturanToko/kantong` {lonjakan 15, hariAman 7, lantaiHarga 100}.
- **Tempat simpan**: peta = dokumen **`pengaturan/tempatSimpan {peta}` yang SAMA dengan sistem lama** (kunci `K:<nama>`; kemasan jadi `M:<nama|ukuran>`); koleksi `pengaturan` kini dibaca (cadangan lama: `petaTempatSimpan` disuntik ke sana). Ketuk barang → ketuk tempat (denah / daftar / "tanpa tempat"); dikosongkan = kunci DIBUANG (seperti index.html). Pindah = catatan saja (stok & modal tetap), dicatat di koleksi baru `pindahTempat`. Daftar tempat + **kotak denah** (8 posisi tetap: atas/bawah penuh, kiri/kanan atas, kiri/tengah/kanan bawah — bukan digambar bebas) + batas menumpuk di `aturanToko/tempat`; tempat berisi tidak bisa dihapus; nama dari peta lama yang belum ada di daftar ikut tampil tanpa kotak. Menumpuk = tempat memegang nilai rak > batas %. Label rak (ST5-C) tidak dipilih owner → tidak dibangun.
- **HPP / modal**: kartu per nama beras — **modal rata-rata tertimbang (buku; = laba & neraca)**, harga beli terbaru (aturan owner 13 Sep, PEMBANDING; mesin belum diubah — keputusan owner), harga jual per kg katalog karung, margin (RUGI hanya bila `<` 0; 0 = "disengaja?"; tanpa katalog = disebut), nilai rak, sumber kedatangan terakhir. Garis waktu per nama = tiap kedatangan (harga + bongkar/kg) + pindah buku takar, koreksi diwarnai, lonjakan ditandai. **HPP adalah turunan** — koreksi = mengubah **harga beli/kg pada kedatangan TERAKHIR nama itu** lewat `susunSimpanMasuk` (dokumen batchMasuk yang sama, `alasanKoreksi` + `riwayat`), bukan menimpa angka lain; pratinjau Δ modal & Δ nilai rak memakai rumus replika `totalMasuk()` yang DIUJI sama dengan mesin (termasuk bongkar). Ditolak dengan kalimat: < lantai (Rp5.000/kg), > 3× modal, nama tanpa kedatangan non-fondasi, harga sama; lonjakan modal > batas % ditanya; di atas harga jual boleh tapi diperingatkan RUGI. Tiap koreksi menulis jejak `koreksiHpp` {merk, batchId, hargaDari/Ke, modalDari/Ke, sisaKg, deltaNilai, alasan}. **Massal** = semua-atau-tidak (satu writeBatch; dua nama di batch yang sama → satu dokumen). Atur `aturanToko/hpp` {batasLonjak 10, lantaiHpp 5000}.
- Belum: bon kantong, label rak, denah bebas; adukan-menunggu dari tablet (bersama layar tablet).

## Putaran 17 (23 Sep 2026) — layar HARGA & PEMASOK: KATALOG (H1) · BON PEMASOK (H2) · BELANJA (H3)
Layar keenam, `layar/harga.js` + `css/harga.css`; logika `harga-logika.js` (`hg`), `bon-pemasok-logika.js` (`bp`), `belanja-logika.js` (`bl`), tanpa DOM, dijaga `uji_harga_baru.py`. Dibuka dari Menu (baris Pemasok & utang · Katalog harga · pita jam · Tanya · Orang → pemasok · Tertutup · cari) dan Stok → Gudang → "Apa yang harus dibeli" → "Susun belanja"; di Mac ada di menu samping. Petak nav bawah tetap lima (petak Menu yang menyala = pintunya). Mesin beku tidak disentuh.
- **Katalog harga** (dikunci owner 18 Sep: gabungan Papan Kapur · Satu Kalimat · Timbang Dampak · Modal dan Pasar · Karung Dibelah · Label Rak): katalog = TIGA koleksi sistem lama (`katalogHargaKarung` per kg · `katalogHargaKemasan` per unit · `katalogHargaLiteran` per liter) — dokumen persis `simpanHarga*` index.html + kolom baru `modalSaatSetel` (harga beli terbaru saat harga disetel; dokumen lama membacanya dari kedatangan terakhir sebelum `diubahPada`). Baris = tiap merek × satuan yang ada di katalog atau di buku stok. **Perubahan = DRAF** (`aturanToko/hargaDraf`, ikut ke semua perangkat) sampai **TERBIT = satu writeBatch** untuk semuanya (katalog + draf kosong + label rak + `hargaTerbit`) — kasir tidak pernah melihat katalog separuh baru separuh lama; draf rugi → dua ketukan. Modal = modal rata-rata buku (sama dengan laba, neraca, layar HPP; kemasan = dari adukan: beras + kantong + upah), harga beli terbaru = pembanding. RUGI hanya bila modal > harga (tegas); harga = modal = "untung nol"; "modal naik sesudah harga disetel" = dimakan. Target untung bawaan = rata-rata untung katalog karung yang berlaku (bukan angka karangan). **Papan** = papan kapur (sisi owner: draf/rugi/lubang ditandai; sisi pembeli: hanya yang terbit) + teks daftar harga WhatsApp; **Kalimat** = perintah massal dari harga SEKARANG, dibulatkan searah; **Dampak** = selisih × terjual 30 hari (anggapan pembeli tidak berkurang DISEBUT); **Pasar** = catatan owner harga toko lain (`hargaPasar`, tak pernah ke kasir); **Belah** = modal sampai toko (beras + bongkar & ongkir kedatangan, sudah di modal per kg — HG-4 3 Des: tidak dipotong lagi) / kantong+upah / potongan QRIS di atas batas / tinggal di toko (menutup); **Label** = harga terbit meninggalkan tugas ganti label (yang diingat = angka yang masih tertulis). "Biarkan — ini sengaja" diingat (`aturanToko/hargaSengaja`), gugur sendiri saat modal/harga berubah; "Memang tidak dijual" (belum ada harga) gugur hanya saat harganya diisi — modal bergeser tidak menagihnya lagi (HG-9, 9 Des). Atur `aturanToko/harga` {targetPerKg, bulatLiter 500, bulatKemasan 1000, bulatKarung 100, langkahRp 50, ambangDampak 50000, bongkarKg (terukur), mdrPersen 30 = 0,30 %, mdrBatas 500000}. `ringkasanKasir` (ringkasan kasir HP) TIDAK diterbitkan ulang dari sini — itu urusan sistem lama. **25c:** sekarang ikut di kiriman terbit yang sama (lihat Putaran 25c).
- **Bon pemasok** (dikunci 18 Sep: Tusukan bon · Jatuh tempo · Buku bon): bon dari mesin beku `hitungUtangPemasok` (sisa = nilai − Σ bayar; yang dibayar sebagian TETAP di daftar). Bayar = `utangPemasokMutasi {tipe bayar, pemasok, nominal, catatan, bonId, bonTanggal}` persis `simpanBayarBon` + kolom baru `dari` (laci/brankas/rekening), `biayaAdmin`, `adminNama`; biaya admin transfer = `pengeluaranHarian {kategori toko, dariBayarBon}` dalam batch yang sama (biaya toko → laba berkurang segitu; bayar bonnya sendiri tidak menyentuh laba). Satu pembayaran = satu bon, ≤ sisa bon; bon tertua cuma saran. Uang toko = TOTAL `kasPada` (sistem lama tidak memisahkan saldo per kantong; tanpa titik kas tidak dibandingkan). Urungkan ≤ 90 detik menghapus bayar + adminnya. Bon lama = `{tipe saldoAwal, bonTanggal|null}` (utang bertambah; uang/stok/laba tidak). **Tempo** = kartu pemasok > tempo umum (`aturanToko/catatStok.tempoHari`, bawaan 21 = angka Atur Barang masuk) — dipakai juga Menu & Pengingat (satu kebenaran); bon tanpa tanggal tidak diramal. Kartu = `pemasokCatatan {id kunci, nama, kontak, catatan}` + kolom baru `orang`, `tempo`. Atur `aturanToko/bonPemasok` {dekatHari 7, admin [{nama, n}]}.
- **Belanja** (dikunci 18 Sep: Isi truk · Kapan habis · Daftar): rumus `hitungSaranBelanja` sistem lama (habis ≤ ambang hari → butuh laju × target − sisa, ke atas ke karung yang biasa dipakai merek itu; laju = `hitungLajuPakai`; tanpa laju tidak ditebak). Harga = harga terakhir per pemasok dari kedatangan (tanggalnya selalu ditulis); kebiasaan bayar pemasok = 3 kedatangan terakhir (bon vs tunai → "jadi utang, jatuh tempo ±…" vs "perlu uang, dibandingkan kas"). Muatan truk bawaan = **median berat 12 kedatangan terakhir** (terukur, disebut), owner boleh mengubah. "Penuhi truknya" menambah karung ke merek yang paling cepat habis sesudah pesanan (tanpa laju tidak ikut). Daftar yang disusun = localStorage perangkat; **kirim** = WhatsApp (nomor dari kartu pemasok; tanpa nomor WhatsApp yang bertanya) + dokumen `pesananPemasok {pemasok, baris, karung, kg, rp, status menunggu, teks, keNomor}`; "sudah datang" dibaca dari kedatangan pemasok itu SESUDAH pesanan (Barang masuk), atau ditandai/dibatalkan tangan. Atur `aturanToko/belanja` {ambangHari 7, targetHari 14, muatanKg}.
- Koleksi baru: `hargaPasar`, `hargaTerbit`, `pesananPemasok` (owner saja). Belum: pesan WA otomatis/terjadwal, bon pemasok di tablet karyawan, harga tetangga sebagai data (tetap catatan).

## Putaran 18 (23 Sep 2026) — layar UANG: K1 Uang keluar · K2 Orang & upah · K3 Owner & toko · K4 Pindah uang · K5 Tutup hari · K6 Tutup buku
Layar ketujuh (`js/layar/uang.js` + `css/uang.css`), dibuka dari Menu (Laci: Tutup buku · pita jam: Tutup hari & kas, Belanja harian · Tanya: Uang toko ada di mana · cari) dan menu samping Mac; nav bawah tetap lima (petak Menu menyala).
Bentuk dari kanvas Layar Kerja Uang yang dikunci owner 17–18 Sep: K1 Pita Laci · K2 Buku Upah · K3 Timbangan · K4 Tiga Tempat Uang bergambar · K5 Lembar Tutup · K6 Berita Acara.
- **Satu kebenaran uang**: `kasPada()` (mesin beku) = seluruh uang toko. `saldoKantong()` (`uang-logika.js`) MEMBAGI total itu ke laci · brankas · rekening · amplop: berangkat dari titik kas, tiap gerakan kas mesin diletakkan di tempatnya (dokumen bertanda `dari`/`tempat` menang, sisanya aturan lama: QRIS → rekening, lainnya laci), lalu pindah tempat (amplopLaba, pindahUang) digeser. Σ empat tempat = kasPada SELALU (dijaga uji). Titik kas kini dibaca dari dokumen `pengaturan/titikKas` bila lebih baru dari salinan perangkat (pendengar onSnapshot titikKas sistem lama ditiru di `ambilTitikKas`).
- `js/layar/karcis-logika.js` — putaran 20: antrean karcis kasir darurat & nota perlu-dirapikan, tebakan katalog, ikat ke keranjang, SIMPAN RINCIAN (bentuk simpanRinciTrx), perbaikan cara bayar/nama, tarik balik, riwayat rinci hari ini. Retur tanpa nota & tukar yatim ada di `retur-logika.js`.
- `js/layar/laporan-logika.js` — putaran 19: Laba (tiga keping per bulan), Harian (rekap hari, buku kas), Bulanan (enam bulan, inti, rekap omzet 12 bulan, tanda lapor, bukti), Neraca (dua sisi per tanggal), DK1 kop & identitas berversi, DK2 laporan berkop (laba-rugi/neraca/arus kas, paket bank, banding), DK4 dokumen kecil (setor, slip, kartu piutang, rekap bon, salinan nota), cetakan bernomor (`dokumenCetak`).
- `js/layar/laporan.js` + `css/laporan.css` — layar Laporan & Dokumen: enam keluarga, kertas dokumen (.dk-*) satu penyusun untuk layar, dialog cetak (`#cetakDokumen`, `body.cetak-dokumen`), dan WhatsApp (teks).
- **K1**: `pengeluaranHarian` kategori toko/owner/tokoDompet (bentuk lama) + `dari`; "untuk pribadi pakai dompet" tidak ditulis. Kasbon owner = `kasbonMutasi` a.n. **Owner** (`owner: true`) — mesin kasbon, neraca, tutup buku sudah menghitungnya. Batas aman prive = setelan owner, bawaan = laba bersih bulan berjalan (penjaga modal lama). Keperluan bawaan TERUKUR (keterangan tersering + median). Tagihan bulanan: 4 pos mesin lama → dokumen `biayaBulanan` (tanggal per pos + `dariPos`; dokumen bertanggal tunggal dipindah ke peta per pos MEMBAWA semua pos bernilai); tagihan tambahan owner = belanja harian "<nama> (bulanan)". Titipan tablet = `persetujuan` tindakan uangKeluar → disetujui menulis pengeluarannya.
- **K2**: `absenKaryawan` (hari kerja per orang per bulan) · upah SEJAK TERAKHIR DIBAYAR (slip terakhir → bulan lama yang dibayar → hari kerja pertama) · bayar = baris `rincianGaji` berkunci **"Nama · tanggal bayar"** di `biayaBulanan` bulan-bulan tercakup (kunci bertanggal supaya mesin lama tidak mengalokasikan potongan "Potong gaji" lama ke baris ini dan dua pembayaran sebulan tidak saling menimpa) + kasbon `bayar` **'Dipotong upah'** (kas MASUK sebesar potongan, sehingga kas bersih = yang diterima) + `slipUpah`. AWAS: layar Bulanan sistem lama menimpa `rincianGaji` dengan nama tetapnya bila dipakai menyimpan bulan yang sama.
- **K3**: setor/tarik = `modalOwner` + `tempat`; pinjaman owner = `modalOwner` setor `pinjaman: true` (uang masuk) + `utangOwnerMutasi` saldoAwal `pinjaman: true` (utang timbul tanpa laba) — modal tertanam sistem baru tidak menghitung dokumen pinjaman (sistem lama menghitungnya sebagai setoran, tidak diperbaiki); kasbon → prive & saling lunaskan memakai `caraBayar 'Potong gaji'` + `alih` (mesin: bukan uang masuk) dan `utangOwnerMutasi` saldoAwal NEGATIF.
- **K4**: `pindahUang {dari, ke, nominal, alasan, biayaAdmin}` + admin = `pengeluaranHarian` toko `dari` sumber (`dariPindah`); daftar biaya admin = `aturanToko/bonPemasok.admin` (satu daftar dengan Bon pemasok). Rutin dari isi SAAT INI (`aturanToko/pindahUang.jaga`).
- **K5**: SEMUA langkah ditulis sekaligus saat "Tutup hari": `tutupHari` (bentuk lama + `sistemBaru`, `dihitung`, `mdr` {`kira`, `jadi`, `nyata`, `pilih` · potongan yang dibawa tutup ulang + `dibawa`, `kiraTadi`}, `sisihJadi`, `amankanJadi`, `timbang`), `amplopLaba am-`, `setoranKas st-` & `modalOwner mo-st-` nol, `pengeluaranHarian mdr-` (potongan QRIS jadi biaya; perkiraan tarif Atur harga atau sebenarnya), `penyesuaianStok dariTutup`, `pindahUang pd-`, `pengaturan/titikKas` = isi SESUDAH tutup. kasFisik* = isi saat dihitung (Σ fisik − seharusnya = selisih laci). Tutup ulang: sisihan/amankan yang sudah ditulis TETAP (uangnya sudah pindah), yang dikerjakan lagi menambah; merek yang tidak ditimbang ulang DIBAWA (TH-5: penyesuaiannya tetap, baris `timbang` bertanda `dibawa`); MDR diganti HANYA bila langkah Uang QRIS dipilih lagi (belum / beda / sudah masuk) — tidak dipilih = potongan tadi DIBAWA (T2): `pengeluaranHarian mdr-` lama dibiarkan (tidak ditulis ulang, tidak dihapus), titik rekening tetap, Uang QRIS tidak masuk "tidak dikerjakan", `tutupHari.mdr.dibawa` = jam tutup asal (ikut ke tutup ulang berikutnya), `mdr.kiraTadi` = perkiraan potongan saat itu; QRIS yang berubah sejak itu DISEBUT di lembar, rekap & kabar, angkanya tidak diganti diam-diam. Draf per hari di localStorage `miqbal_baru_draf_tutup`.
- **K6**: tujuh langkah berurut; LATIHAN tidak menulis apa pun; SUNGGUHAN hanya bila tahun sudah lewat 31 Des. Langkah 4 MENYUSUN saldo pembuka (dokumen persis `tulisSaldoPembuka`; `hppPerUnit` kemasan tidak dibulatkan) dan membandingkan 12 baris sebelum vs sesudah; KUNCI = tulis pembuka + `pengaturan/titikKas` 31 Des + `pengaturan/tutupBuku` + `tutupBukuAcara` DULU, lalu pindahkan dokumen tahun (tbDaftarKoleksi) ke koleksi **arsipTahun** per 200 (`arsipkanBerkas`, langsung ke server, bukan dihapus), lalu dibandingkan lagi dari mesin (1 Jan). "Batalkan" (sampai selesai) = `bacaArsip` + `pulihkanBerkas` + cabut pembuka + titik sebelumnya. arsipTahun sengaja TIDAK di KOLEKSI (ribuan dokumen).
- Koleksi baru: `pindahUang`, `absenKaryawan`, `slipUpah`, `tutupBukuAcara` (+ `arsipTahun` tak dimuat); aturan owner: `aturanToko/{uangKeluar, upah, pindahUang, tutupHari, tutupBuku}`. Uji `alat-uji/uji_uang_baru.py` 120 skenario / 40 kontrol positif (identitas kantong = kasPada di tiap langkah), masuk CI. Yang dilihat di peramban hanya SIMULASI cadangan 22 Sep (titik kas disetel tangan di localStorage).

## Putaran 19 (23 Sep 2026) — layar LAPORAN & DOKUMEN: Laba · Harian · Bulanan · Neraca · Dokumen · Setelan
Layar kedelapan (`layar/laporan.js` + `laporan-logika.js` + `css/laporan.css`), dibuka dari Menu (baris Laporan, pertanyaan "untung berapa" / "kaya atau tidak", cari) dan menu samping Mac. Tidak ada lagi baris Menu yang menunjuk sistem lama (tinggal rinci karcis di Jual). **Semua angka dari mesin beku yang sama** (`hitungLabaBersihRentang`, `hitungArusKasInti`, `hitungNeraca`, `kasPada`) — layar ini cuma menyusun, memberi kop, menomori, lalu mengeluarkan (dialog cetak / PDF / WhatsApp).
- **Laba** (kaca Laba sistem lama, per bulan yang dipilih): tiga keping yang tidak boleh tertukar — margin kotor · laba bersih · **diterima tunai** (= laba bersih − margin nota bon bulan itu + margin bon yang dibayar bulan itu, 39b no. 39); panel syarat per keping (cakupan omzet ber-HPP; tangga kotor → bersih dengan potongan QRIS dipisah dari biaya toko; bon yang belum jadi uang); aman diambil bulan ini = batas aman K1 − ambil pribadi; susut & selisih stok, nota rugi, nota tanpa modal (dilipat). Bulan tanpa satu catatan pun DISEBUT begitu, bukan nol.
- **Harian**: 14 hari terakhir (yang sepi tetap ada), omzet per cara bayar, batang per jam, rekap = teks yang sama dengan yang dikirim WA (kalimat `kirimRekapHarianWa` + pembayaran bon, prive, kas bersih, margin), arus kas hari itu, buku kas satu per satu (`daftarGerakanKas`), tanda sudah/belum tutup hari.
- **Bulanan**: enam batang bulan, inti bulan (omzet, HPP, laba kotor, biaya, laba bersih, uang keluar, kas bersih, tagihan bulan itu yang belum dibayar) + **DK3 rekap omzet 12 bulan**: kumulatif tahun berjalan, batang putus = belum tutup buku, bulan sebelum ada catatan = "—"; tanda **sudah dilaporkan** hanya bulan FINAL (tahun ≤ era tutup buku), membatalkan = dua ketukan; tarif perkiraan (per seribu), batas omzet, tanggal lapor = **setelan owner** (`aturanToko/rekapOmzet`, bawaan belum diatur → kolom tidak dicetak; selalu disebut "bukan nasihat pajak"); bukti omzet dari bulan pilihan (Σ = jumlah), hanya bulan final.
- **Neraca**: `hitungNeraca(sampai)` dua sisi (harta: kas · stok karung · kemasan · kantong & bahan · piutang · kasbon · aset tetap isian owner; kewajiban & modal: utang pemasok · utang ke owner · modal tertanam · **laba ditahan = aset − kewajiban − modal, DIHITUNG dan disebut begitu**); pembandingnya laba bersih kumulatif mesin − ambil pribadi, selisihnya ditulis "belum terjelaskan buku" (titik kas yang disetel ulang, stok awal sebelum sistem) — tidak disembunyikan. Pilih tanggal (mundur dari titik kas → kas tidak ditebak). Tidak dicetak bila kas belum bisa dihitung atau ada stok minus.
- **Dokumen**: **DK2** laporan berkop (laba-rugi · neraca · arus kas; 1/3/12 bulan; bulan belum tutup buku = cap **DRAF**; arus kas: kas awal sebelum titik kas = "belum bisa dihitung", kas akhir = `kasPada` = kas neraca, titik kas yang disetel ulang di dalam periode = baris penyesuaian bernama), paket bank (hanya bulan FINAL — sebelum tutup buku pertama ditolak dengan sebabnya), banding dua bulan; **DK4** dokumen kecil: bukti setoran modal (dari Owner & toko), slip upah (dari slip yang tersimpan; baris lama sistem lama tidak dirinci), kartu piutang (saldo berjalan; sisa = awal + bon − bayar − dihapus, ditolak bila ≠ mesin), rekap bon pemasok (`bukuBon`), **cetak ulang nota** = penyusun struk yang sama, cap **SALINAN ke-N** (N dari `dokumenCetak`), nota batal ditolak. Tiap keluaran = dokumen **`dokumenCetak` bernomor urut** (nomor awal = setelan owner) dengan versi kop; "simpan PDF" = dialog cetak perangkat.
- **Setelan** (DK1): kop & identitas usaha (nama · alamat wajib; telepon · NPWP 15/16 angka · NIB 13 angka · baris kaki boleh kosong; kiri/tengah) → `aturanToko/identitas` berversi + riwayat; kop ringkas ikut ke `aturanToko/struk` (nota Jual memakai kop yang sama); dokumen mana memakai kop penuh/ringkas (`aturanToko/dokumen`); nomor dokumen berikutnya; daftar setelan lain yang tinggal di layarnya (Uang keluar, Tutup hari, Upah, Pindah uang, Tutup buku, Bon pemasok, Katalog, Struk, Pelanggan, Wadah, Sistem, Barang masuk) — ketuk = pindah ke sana. Tanpa kolom PIN/sandi. Memulihkan dari berkas cadangan tetap di sistem lama (keputusan owner).
- Yang sengaja beda dari kanvas: neraca tidak pernah "tidak seimbang" secara aritmetika (laba ditahan dihitung sebagai sisa) — kejujurannya dipindah ke baris pembanding laba kumulatif + penolakan cetak saat kas/stok bermasalah; modal disetor dibaca dari catatan (tidak diketik); MDR di laba-rugi = catatan potongan QRIS dari Tutup hari (bertanda `mdr`), bukan perkiraan; printer struk tertanam belum ada (semua lewat dialog cetak perangkat).

## Putaran 20 (23 Sep 2026) — sisa sistem lama di layar Jual: RINCI KARCIS · RETUR TANPA NOTA · TUKAR YATIM
Owner memilih putaran pemantapan (memakai `/baru/` sehari penuh); yang dikerjakan selagi itu = dua sisa yang tidak membalik keputusan lama. Muat cadangan dari berkas TETAP di sistem lama (keputusan owner: dua kali cadangan, satu pintu). Tablet karyawan DITUNDA sampai perangkatnya ada.
- **Rinci karcis** (`layar/karcis-logika.js`): karcis kasir darurat (nota nominal saja dari tablet/kasir-darurat) dan nota kasir yang jumlahnya belum pasti (`perluKoreksi`) muncul sebagai pita di atas rak Jual ("N karcis kasir belum dirinci") dan baris Menu "Rinci karcis". Karcis **diikat ke keranjang** (seperti tukar): barang dipilih dari rak seperti menjual biasa, **tebakan dari katalog** sekali ketuk (literan kelipatan 0,5 L dengan toleransi bulat Rp500 → harga PAS dipasang sebagai nego; kemasan 1–6; karung 50/25 1–4; kombinasi 2–3 barang yang jumlahnya persis — `kandidatDarurat` + `kombinasiDarurat` sistem lama). SIMPAN RINCIAN = bentuk `simpanRinciTrx()`: baris {grupNota, asalDarurat, rinciDari, koreksiDari, alasanKoreksi, dirinciPada, operator}, **tanggal & jam = tanggal & jam karcis**, sisa yang belum terurai = karcis baru bertanda sama (uang masuk tidak pernah hilang), karcis asli DITANDAI `dikoreksiOleh` (tidak dihapus). Ditolak hanya KELEBIHAN (aturan owner 9 Agu), potongan nota tidak dipakai, bon wajib nama. Rapikan (`perluKoreksi`) = bentuk koreksi (koreksiDari, tanpa asalDarurat) dan harus menutup nominal PERSIS. "Hanya perbaiki cara bayar / nama" = `simpanPerbaikanDarurat` (pengganti + asli ditandai). **Tarik balik** (pita 90 detik atau daftar "rincian hari ini"): grup harus utuh; baris dibatalkan, kantong id+1 dihapus, karcis asli dipulihkan. Parkir & tukar tidak boleh bersama karcis.
- **Retur tanpa nota** (retur-logika.js, tombol "Tidak ada notanya?" di jalur Retur): cabang `simpanRetur()` tanpa nota — karung per merek & berat / kemasan per produk, jumlah diketik (karung utuh/setengah, kemasan unit), kondisi & alasan wajib, **uang kembali DIKETIK** (tidak ada nota yang menghitungkannya), tukar = selisih diketik (positif toko mengembalikan, negatif pembeli menambah; 0 boleh) dan penggantinya dijual dengan pil "pengganti retur" (model A lama). *(Tukar tanpa nota DIGANTI 3 Jan 2027: harga beli lama diketik, diikat ke keranjang — lihat "Retur sesudah tutup buku & tukar tanpa nota".)* Melebihi yang pernah terjual − sudah diretur → ketukan kedua (dulu `confirm`). Dokumen = bentuk lama + kolom `tanpaNota: true`, karantina ikut bila tidak utuh.
- **Tukar yatim** (retur tukar yang penggantinya belum/kurang tercatat — `tkApakahYatim` pembantu): kartu di atas daftar nota Retur. **"catat penggantinya"** = keranjang diikat sebagai SUSULAN (`tukar.susulanReturId`, kredit 0): baris nota membawa `tukarReturId` retur yatim itu, **retur TIDAK ditulis lagi**; pembulatan susulan gabung memakai rumus `tkBulat` (atas selisih yang dulu diterima, dikurangi pembulatan yang masih menempel); tidak bisa bon / bayar sebagian; keranjang melebihi yang belum tercatat ditolak sampai "nilainya memang berubah". **"pengganti sudah tercatat"** = pilih penjualan calon (sejak tanggal retur, bukan pengganti-retur, belum dipakai retur lain, terdekat jamnya) → dokumen retur ditulis ulang dengan `penggantiDikonfirmasi {penjualanId, pada}` (sistem lama memakai transaksi Firestore; di sini tulisan biasa lewat batch — dokumen retur yang sedang dikoreksi perangkat lain di detik yang sama bisa tertimpa; disebut di sini, bukan disembunyikan).
- Menu → baris "Rinci karcis" dan gerbang Tutup buku g4 kini menunjuk Jual → Karcis. Uji: `uji_jual_baru.py` 330 skenario + 146 kontrol (13 baru: kelebihan lolos, tanda asalDarurat hilang, sisa hilang, asli tidak ditandai, tanggal baris = hari ini, rapikan bersisa, tarik balik grup tersentuh, retur melebihi terjual tanpa ketukan kedua, refund tanpa nominal, susulan menulis retur lagi, susulan BON, susulan melebihi diam-diam, pengganti tanpa tanda).

## Putaran 21 (23 Sep 2026) — PEMANTAPAN 1: sepuluh koreksi owner dari pemakaian sehari
Owner memakai `/baru/` di Mac & HP lalu memberi sepuluh catatan (+ sepuluh foto toko). Semuanya di sistem baru; sistem lama & mesin beku tidak disentuh.
1. **Menu samping Mac sempit** (72 px, ikon + monogram IQ): membuka jadi 236 px saat kursor menepi ke tepi kiri / masuk ke menu, menutup saat pergi; monogram diketuk = buka/tutup (layar sentuh lebar). Terbuka: "Toko Beras" + M.IQBAL. Isi halaman tidak bergeser (menu melayang, `body{padding-left:72px}`). Ikon SVG per layar di `index.html`.
2. Pil sumber data huruf kapital ("DATA TOKO"), salam Ringkasan "…, Owner", judul masuk "Masuk sebagai Owner". 3. **Menu** di paling bawah menu samping.
4. **Denah toko dari foto** (`stok-tempat-logika.js`): denah portrait 3 : 4 — jalan/pintu depan di BAWAH, pintu rumah di ATAS, lorong ubin di tengah, kotak `belakang · kiri/kanan belakang · kiri/kanan tengah · kiri depan (timbangan & troli) · meja · karung terbuka · pajangan kemasan · wadah literan · bangku kiri/kanan`; perabot tetap digambar (`PERABOT_DENAH`), kotak yang belum dipakai digambar samar (`kotakKosong`). Kunci kotak LAMA dipetakan (`tpPosisi`: atas→belakang, kiri-bawah→kiri depan, …) supaya setelan tersimpan tidak hilang. Belum pernah disimpan owner → `TEMPAT_BAWAAN` (9 tempat dari foto) ikut; Atur punya tombol "pakai denah bawaan dari foto toko".
5. **Deretan karung terbuka** (`deretanKarung()` jual-logika): karung 50 kg yang sudah dibuka BERJAJAR di belakang deretan wadah (urut W1..Wn, lalu karung lepas/yatim yang masih berisi). Panel isi ulang (Jual & Stok) memajang deretan itu: ketuk karung = +1 takar DARI karung itu (`tambahTakarDari`, baris takar kini `{merk, takar, dari}`); `hitungTakar` menghormati `dari` yang dipilih (tanpa `dari` = tebakan `lokasiSumber` seperti dulu) dan `susunTakarWadah` menyimpannya. Tab Wadah punya kartu "Deretan karung terbuka".
6. **Jual**: jalur Sering untuk pembeli bernama memajang **Belanja terakhir** (3 nota terakhirnya; `pembelianTerakhir`) — ketuk = **ulangi** dengan harga HARI INI, baris yang tidak ada di rak / melampaui stok dilewati & disebut (`ulangiPembelian`). Nota tercatat → "+Rp…" naik di kartu Hari ini dan omzetnya bergulir (di HP: pita di atas menyebut omzet baru; elemen di luar `<main>` supaya tidak dimorf). **Saran benang**: nama di keranjang yang tercatat "biasa datang untuk" orang lain (pelangganTitip) → pita "catat atas nama …" (`saranBenang`). Motor adegan = **matic** (skuter).
7. **Pelanggan** (*warna kulit & suku/logat DICABUT di putaran 23b*): kelompok ciri jadi 9 (siapa, umur, perawakan, warna kulit, wajah & rambut, yang dipakai, suku/logat, naik apa, beli apa; `TANYA_CIRI`) dengan 50-an cip bawaan; **sketsa** ikut ciri (warna kulit k1–k4, kumis/janggut/brewok, botak/uban/rambut panjang/keriting, kacamata/topi/cadar, gemuk/kurus = lebar bahu, tinggi/pendek = letak kepala). **Benang**: nama paku utuh (`plNamaPendek`: "Al - Yamin" tidak lagi terpotong), form "yang datang bukan orangnya" punya kotak cari & menampilkan semua nama yang cocok (bukan 40 pertama), kartu orang menyebut benangnya (`benangOrang`), urusan bawaan + "ojek / kurir langganan".
8. **Upah — hari sesudah gajian terbuka**: sistem lama menandai gaji per BULAN; gaji bulan berjalan yang dibayar tengah bulan (18 Sep) dulu menutup seluruh bulan → 19 Sep dst. terkunci "sudah termasuk upah yang dibayar". Kini `upBulanLamaTerakhir` menutup hanya sampai min(tanggal bayar, akhir bulan) → mulai = tanggal bayar + 1 (`sumberMulai 'lama'`, teks "sejak gaji terakhir dibayar 18 Sep"). Kalender 14 hari bisa diketuk lagi.
9. **Karyawan (HR)** — lembar baru di Orang & upah (chip "＋ Karyawan"): tiap orang `{nama, peran, status aktif|berhenti, masuk, berhenti, mulaiHitung, catatan}` di `aturanToko/upah.orang` (kolom lama tetap terbaca). Berhenti (Gama pensiun) = hari sesudah tanggal berhenti tidak dihitung (`hitungUpah().akhir`), absen sesudahnya ditolak, keluar dari chip aktif tapi tetap di daftar (tanda awas bila upah/kasbon belum beres); aktifkan lagi mengembalikan hitungan. `mulaiHitung`/`masuk` menaikkan tanggal mulai (tidak pernah membuka hari yang sudah dibayar). Menghapus nama yang masih punya upah/kasbon tetap ditolak. Tanpa kolom PIN/sandi. `daftarKaryawan`, `susunKaryawan`, `KOLOM_KARYAWAN`, `STATUS_KARYAWAN`.
10. **Laporan Mingguan & Tahunan** (`laporan-logika.js`): minggu toko = Senin–Minggu (`lpSenin`, `daftarMinggu` 8 minggu, `rekapMinggu`: 7 hari, Σ hari = omzet minggu, inti dari mesin laba & arus kas yang sama, banding minggu sebelumnya — tanpa pembanding ditulis apa adanya, hari ramai/sepi); tahun (`daftarTahun`, `rekapTahun`: 12 bulan, Σ bulan = tahun, laba bersih Σ bulan, DRAF sampai tutup buku, banding tahun sebelumnya). Baris Menu Mingguan & Tahunan.
- Uji: Jual 335 (+5) / 150 kontrol (+4) · Uang 125 (+5) / 43 (+3) · Laporan 65 (+5) / 30 (+3) · Pelanggan 42 (+4) / 30 (+3) · Stok 129 (+2, 2 diperbarui) / 93 (+2). Tidak ada dokumen bentuk baru selain kolom karyawan di `aturanToko/upah` dan `dari` di baris takar.

## Putaran 22 (23 Sep 2026) — PEMANTAPAN 2: empat koreksi lanjutan owner
1. **Tempat simpan**: kotak "bangku kiri pintu" = **kasir · meja owner** (foto 4687; kunci lama `bangku-kiri` & `meja` dipetakan). Tempat yang masih berisi kini BISA dilepas dari Atur dengan **ketukan kedua** (`susunAturTempat({..., yakin:true})`): barangnya jadi tanpa tempat (peta `tempatSimpan` ditulis tanpa kuncinya + `pindahTempat {tempatDihapus:true}`), stok tidak berubah — tempat coba-coba "atas" bisa dihapus owner sendiri. **Tumpukan 3D** (`susunTumpukan`, `tpIso`, tab bawaan "Tumpukan 3D" di lembar Tempat simpan): denah yang sama digambar isometrik (SVG), tiap tempat = lantai, tiap barang = tumpukan karung setinggi **rantai stok** (`tumpukanGudang().karung`: buku − karung terbuka − isi wadah; kemasan per 5 unit; paling banyak 12 lapis digambar, sisanya disebut). Ketuk tumpukan → ketuk lantai tempat lain = pindah (peta yang sama dengan denah); **‹ geser ›** = urutan di dalam tempat (`aturanToko/tempat.susunan {kunci: urut}`, `susunGeserTumpukan`); lantai putus-putus = kotak denah yang belum jadi tempat, ketuk = jadikan tempat (`susunTempatBaru`) dan langsung menaruh tumpukan yang sedang dipilih. Semuanya catatan letak — stok & modal tidak berubah.
2. **Karung terbuka bisa diatur & dikembalikan** (`susunKembalikanKarung(merk, lokasi, w, yakin)` jual-logika): di tab Wadah ketuk karung di deretan → baris aksi: **samakan sisa** (karung lepas ditandai `lepas:true`), **kembalikan ke tumpukan gudang** (ketukan kedua), buka wadahnya. Belum pernah ditakar sejak dibuka → catatan `karung` (buka) DIHAPUS (tumpukan pulih persis, papan kapur bersih); sudah ditakar / punya titik samakan → ditulis `karungIsi 0 {dikembalikan:true, sisaSebelumKg}` (sisanya kembali dihitung ke tumpukan). `karungUntukWadah` mengabaikan catatan `dikembalikan` (wadah tidak "memegang" karung yang sudah dikembalikan); karung lain yang kosong tidak tampil lagi. Juga tersedia di rincian wadah (karung di belakang) & daftar "karung terbuka lain".
3. **Pelanggan · hapus nama salah ketik** (`rincianHapusNama`, `susunHapusNama` — tautan di bawah kartu, ketukan kedua): nota-nota nama itu ditulis ulang **tanpa nama** dengan jejak `namaDihapus`/`namaDihapusPada` (rupiah tetap), kartu & benangnya dibuang. Nama yang punya buku bon / pesanan / THR / tagihan DITOLAK dihapus → SATUKAN ke nama yang benar. Batas 180 dokumen (satu batch).
4. **Bonus karyawan** (`hitungUpah(nama, kini, potong, {ketik, alasan})`, `ALASAN_BONUS`): isian Bonus + alasan di panel Bayar upah → ikut DITERIMA, masuk baris gaji bulan terakhir yang dibayar (`gaji = hari×tarif + bonus`, kolom `bonus`, `alasanBonus`) & slip ("Bonus (Rajin) +Rp…"). **Bonus tanpa hari kerja** (`susunBonus`, tombol berubah "BERI BONUS" bila tidak ada hari yang belum dibayar): baris gaji berkunci "Nama · bonus · tanggal" hari 0, `slipUpah {jenis:'bonus'}` — slip bonus TIDAK menggeser "sejak terakhir dibayar". Batas 10 jt, alasan wajib. Laba: mesin lama membaca gaji (jatah per hari), kas keluar di tanggal bayar.
- Uji: Stok 135 (+6) / 98 kontrol (+6, 1 diganti) · Uang 129 (+4) / 45 (+2) · Pelanggan 44 (+2) / 32 (+2) · Jual 335 / 150 · Laporan 65 / 30.

## Putaran 23b (23 Sep 2026 malam, PR #30) — CIP WARNA KULIT & SUKU/LOGAT DICABUT
Keputusan owner, menggantikan "serinci mungkin" putaran 21: **toko tidak mencatat suku, ras, atau warna kulit pelanggan** (usaha yang disiapkan bercabang; tidak berguna untuk usaha, berisiko hukum & nama baik). Pelanggan tetap dikenali lewat umur, perawakan, wajah & rambut, yang dipakai, naik apa, beli apa. Kelompok "Yang dipakai" TIDAK disentuh (belum diputuskan owner).
1. **Kode**: `TANYA_CIRI` tinggal 7 kelompok; 13 cip bawaan dua kelompok itu dibuang; sketsa satu nada netral (kelas `k1–k4` & CSS-nya dibuang). `GRUP_DICABUT`, `CIP_DICABUT`, `KATA_DICABUT` (per kata: kulit, suku, logat, ras, etnis, etnik, +"-nya"; "beras" tidak kena "ras"), `cipTerlarang()` (+ cip owner yang dulu ditaruh di kelompok lama, dibaca dari setelan mentah). `aturPelanggan()` & `kartuTersimpan()` menyaring → Tampah/Hafalan/Wajah/kartu tidak pernah menanyakan/menampilkannya walau masih tersimpan; `dikenali` tetap dibaca MENTAH (= KR1 sistem lama) sampai dibersihkan.
2. **Pintu ditutup**: Atur menolak kelompok `kulit`/`asal` & cip berkata terlarang atau bernama cip bawaan lama — *"Toko tidak mencatat suku, ras, atau warna kulit pelanggan."*; simpan kartu membuang cip terlarang (kartu yang disimpan ulang ikut bersih). Simpan Atur biasa MEMBAWA cip owner di kelompok lama yang masih menempel di kartu (tak tampil) supaya bukti terlarangnya tidak hilang sebelum dibersihkan. Kolom catatan kartu: keterangan tetap *"Jangan tulis suku, agama, warna kulit, atau kesehatan."*
3. **Lembar "Bersihkan ciri yang dicabut"** (di atas Atur Pelanggan, tampil hanya selama ada yang perlu dibersihkan): pratinjau `rincianBersihkanCiri` TANPA menulis (kartu, cip dibuang, yang jadi tanpa cip + yang jadi "belum dikenal" di KR1, setelan ikut atau tidak, jumlah batch); tombol mati tanpa cadangan berkas HARI INI (`cadanganCatatan`); dua ketukan → `susunBersihkanCiri` → `perbaruiKolom` (toko.js) / `perbaruiBerkas` (firebase.js): **update kolom** `cip`+`ciri` (kartu gaya lama: `ciri` saja) & `ciriDaftar` setelan — tanpa atribusi, kolom lain byte-sama; potongan 200 dokumen, setelan di potongan terakhir, SATU baris `logAktivitas` berisi jumlah saja. Teks bebas (catatan/biasa/arah) yang berkata terlarang & jejak log cuma DILAPORKAN.
- Uji: Pelanggan 57 (+13; 2 skenario P21 kulit/suku DIGANTI) / 56 kontrol (+24; "sketsa mengabaikan warna kulit" DIGANTI "sketsa membaca warna kulit lagi"); asap cadangan 23 Sep: 0 kartu terdampak, suntikan ke kartu nyata → kolom selain cip/ciri byte-sama. Layar lain tetap: Jual 335/150 · Ringkasan 35/17 · Stok 135/98 · Menu 53/32 · Harga 105/47 · Uang 129/45 · Laporan 65/30.

## Putaran 23 (24 Sep 2026) — TULANG PUNGGUNG 1: AKUN PER ORANG (PR #31 di-merge ke main 24 Sep; 23d = PR #36)
Tiap orang punya akun sendiri; hak ditegakkan di SERVER (`firestore.rules` v3), bukan di layar. Dasar semua baris: `docs/peta-hak-akses.md` (Tahap 0, dari kode). Jawaban owner 24 Sep menang atas teks prompt.
- **Masuk** (`data/akses.js` = logika tanpa DOM, `firebase.js` = sambungan): email + sandi (sandi readonly sampai diketuk, email terakhir bisa dilupakan); owner lewat EMAIL; akun lain lewat `aksesAkun/{uid}` yang didengarkan terus (nonaktif = cabut semua pendengar & kosongkan angka); tanpa `aksesAkun` = nol pendengar + "Minta didaftarkan" (`permintaanAkses/{uid}`); kasir@ tidak bisa masuk sebagai orang. Akun yang masuk tampil di **pil kepala setiap layar** ("OWNER" / nama orang, + "tanpa internet" / "N belum terkirim"); ketuk pil = lembar "Masuk sebagai" + Keluar (owner 24 Sep: bilah di atas layar dicabut, dulu menutupi logo; Keluar lewat satu ketukan di pil DITERIMA owner, putaran tablet boleh meninjau ulang). Nama yang masuk SELALU di depan pil — juga saat memuat. Tirai menutup lembar akun (app.js + CSS) dan pil ikut kosong bersama `<main>`. Keluar menanyakan keranjang lalu catatan yang belum terkirim.
- **Atribusi**: penulis pusat menulis `olehUid`/`diubahOlehUid` (owner tetap `oleh:'Owner'`); bukan-owner diperiksa SEBELUM dikirim (`periksaKiriman` = peta), tanpa hapus/bersihkan/arsip, pencipta tak pernah ditambah pada update; SATU baris jejak per kiriman bukan-owner berisi daftar dokumennya; kiriman > 18 access call ditolak di perangkat (batas Firebase 20, sisa 2).
- **Salinan antre** (`data/antre-lokal.js`): tiap kiriman disalin di perangkat sampai server mengaku; ditolak → Menu › Toko ini › Perangkat & antrean › Antrean kirim "ditolak server" (owner: tulis ulang atas namanya / buang).
- **Layar** (tipis): pendengar per peran (koleksi utuh + `aturanToko`/`pengaturan` per dokumen); bukan-owner cuma Jual · Pelanggan · Stok · Menu kecil; tombol kedatangan/cocokkan/kantong/tempat/HPP/Bon(karyawan) mati berkalimat; SS2 kartu Permintaan akses & Akun terdaftar + kalimat "Server menegakkan …".
- **Rules v3**: blok per koleksi; `owner()` email; `kasir()` email (v2 membuka jalur kasir untuk siapa pun yang login — dipersempit); bukan-owner create dengan `jujur()` + 2 update terbatas kolom; `firestore.rules.v2` untuk mundur. Uji server: `docs/uji-rules-v3.md` (Playground + proyek Firebase kedua lewat `?pasangProyekUji=` — bilah merah PROYEK UJI).
- Tertutup walau kisi bilang `sendiri`: hitung laci (menimpa angka uang tercatat) & kedatangan (wajib harga beli). Utang: id peran `ben` = nama orang.
- **Tirai (23c, owner 24 Sep)**: selama belum masuk, atau akun belum disetujui / nonaktif / kasir@, layar di belakang formulir Masuk KOSONG — `inti/kunci.js`
  (bawaan terkunci sampai Firebase menjawab), tiap layar memeriksa `terkunci()` sebelum menggambar, `app.js` mengosongkan setiap `<main>` saat menutup dan
  menyembunyikan nav & menu samping. Sebelumnya beranda menggambar "kas tercatat" dari penyimpanan lokal peramban (titik kas) sebelum siapa pun masuk.
  Diuji di Chrome headless sungguhan: `alat-uji/uji_layar_kunci.py` (+ `--kontrol`: mode cadangan terlihat; tirai dirusak / beranda tanpa penjaga → berbunyi).
- **Ganti orang (23c, owner 24 Sep)**: keranjang Jual TIDAK terbawa ke akun berikutnya. Keluar dengan keranjang berisi (termasuk yang diparkir) → ditanya
  "Keranjang berisi N baris belum disimpan — simpan atau kosongkan?" — *Simpan dulu* = batal keluar, kembali ke keranjang; *Kosongkan lalu keluar* = keranjang,
  parkir, nama pembeli, retur tukar & karcis dilupakan (`jual-logika.keadaanOrangBerikutnya`, stok yang dipegang ikut dilepas). Keluar dari tempat lain (tab lain,
  sesi dicabut) atau akun berbeda yang masuk = dilupakan TANPA ditanya (`app.js jagaIsian`, sejak 23d juga akun nonaktif / belum disetujui). Diuji di Chrome dengan Firebase PALSU lokal (`uji_layar_kunci.py` bagian 2: firebase.js/akses.js/app.js asli, masuk-keluar
  digerakkan skrip uji tanpa sandi): owner → akun lain, tab lain, dan akun yang dinonaktifkan saat bekerja tanpa internet (tirai: 0 rupiah, nama & status
  jaringan tidak terlihat). Firebase dari CDN gagal dimuat → dicoba ulang satu kali, lalu keluaran berkata **GAGAL JARINGAN** (keluar 4), beda dari **GAGAL UJI**
  (keluar 2). Catatan harness: server uji lokal wajib antrean sambungan lebar (bawaan 5 → modul lokal ditolak acak, dulu tampak "DOM dicetak terlalu dini").
- **Semua isian lokal (23d, owner 24 Sep)**: pola keranjang berlaku untuk SEMUA isian yang belum disimpan di kedelapan layar — `inti/isian.js pasangIsian` di tiap
  layar: `belum()` = kunci keadaan yang beda dari awal atau draf lokal di localStorage, `lupakan()` = draf lokal dihapus lalu SELURUH keadaan layar kembali ke awal.
  Isian per layar: Jual (keranjang + parkir, pesanan diketik, retur, repack, setelan struk/wadah terbuka, karcis) · Stok (draf barang masuk / cocokkan / adukan di
  localStorage, kantong, karung, wadah, karantina, tempat, HPP, lembar atur) · Pelanggan (kartu pengenal, orang baru, gabung, bayar bon, hapus buku, beri THR, titip,
  lembar atur) · Harga (harga diketik, bayar bon, bon lama, kartu pemasok, lembar atur, draf belanja di localStorage) · Uang (uang keluar, bayar/tolak tagihan,
  kasbon, bonus, aturan upah & karyawan, owner & toko, pindah uang, tutup hari + draf hari ini di localStorage, langkah & paraf tutup buku) · Laporan (identitas
  usaha, profil pajak, setoran, omzet luar, lembar atur) · Menu (pindah stok, alasan, catatan, pilihan peran akun, nama perangkat, lembar atur) · Beranda: TIDAK
  punya isian. Keluar lewat pil = SATU pertanyaan "Ada isian belum disimpan di: Jual (keranjang N baris), Stok, … — kembali untuk menyimpan, atau kosongkan
  semua?" (cuma keranjang → kalimat keranjang 23c). Tab lain / sesi dicabut / akun nonaktif / akun lain = dikosongkan tanpa ditanya. **Tidak disentuh**: draf di
  SERVER milik toko — `aturanToko/hargaDraf` (draf katalog harga); juga salinan antre kiriman yang belum terkirim (milik akun itu, terkirim saat ia masuk lagi),
  email terakhir, navigasi, skor kuis hafalan, titik kas. Pencarian & saringan (`BUKAN_ISIAN`) ikut dikosongkan tapi tidak ditanyakan. Diuji: `uji_layar_kunci.py`
  bagian ISIAN (Chrome, Firebase palsu yang menyajikan `hargaDraf` & mencatat tiap tulisan; satu kontrol per layar) + `uji_isian_lokal.py` (statis: tiap kolom
  ketik & tiap kunci localStorage layar wajib dijaga atau tercatat sengaja bukan isian).

### Putaran 23e (25 Sep 2026, PR #37) — payung rules tidak boleh mengalahkan batasan owner
- Playground ★10 (owner membuat `aksesAkun` berperan `owner`) **LOLOS** di v3 58 blok: Firestore memberi akses kalau SALAH SATU blok yang cocok
  mengizinkan, dan payung `match /{document=**} { allow read, write: if owner(); }` mencakup semua dokumen — batasan owner di blok atas kalah.
  Pemeriksa statis tidak menangkapnya (memeriksa bentuk, bukan perilaku). Rules belum diterbitkan.
- Tambalan: payung jadi `match /{koleksi}/{sisa=**} { allow read, write: if owner() && !(koleksi in ['aksesAkun', 'permintaanAkses']); }`.
  Hanya dua blok itu yang membatasi owner (create/update); tulisan owner dari aplikasi ke keduanya tetap memenuhi batasannya (`aksesAkun` selalu
  uid = id dokumen, peran ben/karyawan, `aktif` boolean; `permintaanAkses` cuma dibaca & dihapus owner). Ke-32 koleksi yang dipakai `index.html`
  punya blok sendiri — tidak ada yang bergantung pada payung.
- `periksa_rules.py` menghitung sendiri blok yang membatasi owner (operasi get/list/create/update/delete yang tidak diberikan ke `owner()` tanpa
  syarat) dan GAGAL kalau blok itu masih tercakup payung; juga gagal kalau payung mengecualikan koleksi tanpa blok (owner terkunci), atau ada
  wildcard koleksi lain. Kontrol: payung lama dikembalikan → gagal.
- **Putaran 25 (kunci periode): payung DIHAPUS**, bukan sekadar dikecualikan — kunci periode membatasi owner di koleksi uang/stok; tiap koleksi
  wajib blok sendiri (catatan di kepala `firestore.rules`).

### Putaran 23c (24 Sep 2026, PR #33) — urutan pasang dipecah, kiriman bersisa 2, kisi = kebenaran server
- **Owner tidak masuk /baru/ di tablet bersama sampai cache dibersihkan saat Keluar.** (Keluar sekarang menutup layar & pendengar, tapi data yang
  sudah diunduh Firestore tetap di IndexedDB perangkat itu.)
- **Urutan pasang** (kepala `firestore.rules`, `docs/uji-rules-v3.md`): SEKARANG = Playground ★ dengan v3 di editor proyek toko → tempel v3 → satu
  nota kasir darurat masuk. GERBANG TABLET (sebelum akun bukan-owner pertama disetujui) = proyek Firebase kedua, harga beli/modal tidak terkirim ke
  staf (7 koleksi — `docs/peta-hak-akses.md` §8, termasuk siapa yang mengisi HPP nota staf), cache dibersihkan saat Keluar, jaga CI ≤ 18 hijau,
  akun dibuat di Console dengan **email huruf kecil semua**, lalu disetujui.
- **Kiriman bukan-owner ≤ 18 access call**: satu nota paling banyak **7 baris**, satu adukan **8 hasil** (kalimat jelas di layar; owner tanpa batas);
  pagar umum penulis pusat 18; rules `stafJejak` ≤ 17 dokumen. Terburuk per jenis kiriman dihitung dari fungsi asli: `alat-uji/peta_akses.py --kiriman`.
- **Kisi SS2** menggambar yang ditegakkan server: kisi `sendiri` yang ditutup rules tampil **"tertutup server"** + sebabnya (hitung laci Ben,
  kedatangan Ben & karyawan); "minta owner" menyebut alurnya belum ada. Nilai kisi tersimpan tidak berubah.

## Putaran 24 (24 Sep 2026, PR #35) — MODUL PAJAK
Sistem tahu posisi pajaknya sendiri: menghitung, mengingatkan, menyimpan bukti. Tidak membayar, tidak melapor, tidak memberi nasihat. Semua angka berlabel
**"perkiraan — bukan nasihat pajak"**. Logika `js/layar/pajak-logika.js` (tanpa DOM, `alat-uji/uji_pajak_baru.py`); sumber aturan & tanggal lihat: `docs/sumber-aturan-pajak.md`. Khusus owner.
- **Profil** = field tambahan di `aturanToko/rekapOmzet` (`wpAtasNama`, `jenisWp`, `statusPkp`, `statusPasangan`, `tahunMulaiTarifFinal`, `omzetTahunLalu`, `batasBebas`, `sumberAturan`).
  **Semua** penulis dokumen itu (DK3 atur & tandai lapor, profil, tombol aturan) lewat `pjGabungRekap`: dokumen lama disalin utuh, termasuk field yang tidak dikenal penulisnya.
  Jenis WP bawaan "belum diketahui" → layar menyebut "hitungan dengan anggapan orang pribadi". Aturan tidak terisi otomatis: tombol "Pakai aturan PP 55/2022 jo. PP 20/2026".
- **`batasOmzet` = batas atas Rp4,8 miliar.** Tidak ada field `batasAtas` terpisah: `batasOmzet` (DK3, putaran 19) sudah bermakna "batas omzet setahun" dan dibaca/ditulis
  penulis lama. Dua field bermakna sama akan berbeda diam-diam. `batasBebas` (Rp500 juta) maknanya lain, jadi field sendiri.
- **Omzet di luar sistem** (`pajakOmzetLuar/{YYYY-MM|sumber}`): `catatanLama` (bulan sebelum sistem; ditolak di bulan yang punya penjualan; bulan pertama sistem hanya
  untuk tanggal sebelum nota pertama, keterangan wajib), `usahaLain` (usaha lain WP yang sama: ikut PPh & ambang), `usahaPasangan` (ikut menurut **`statusPasangan`**, lihat
  bawah). Kosong ≠ nol: bulan tanpa
  isian tampil "—" dan kumulatif berlabel "N bulan belum diisi — kumulatif kurang dari sebenarnya".
- **PPh per bulan**: `kena = max(0, kum_sesudah − max(kum_sebelum, batasBebas))`, `pph = ⌊kena × tarif / 1000⌋` (pembulatan ke bawah [BELUM TERVERIFIKASI]). Badan → "tidak
  dihitung — tanyakan konsultan". DK3 memakai hitungan yang sama (`rekapOmzet` → `pjTahun`), omzet sistem dari `pjOmzetSistem` = mesin laba.
- **Setoran** (`pajakSetoran`): boleh untuk bulan yang belum final; memotret omzet & perkiraan saat dicatat → kalau omzet bulan itu berubah sesudahnya (koreksi, retur, rinci
  karcis), statusnya "angka berubah sejak disetor: ±Rp…". Dicatat mundur > 7 hari atau tanpa NTPN → catatan wajib. NTPN salah bentuk → peringatan saja.
- **Tanda lapor DK3 vs setoran**: tanda "sudah dilaporkan" (Bulanan) tetap ada dan tetap hanya untuk bulan final. Untuk bulan yang punya setoran, status di layar Pajak
  diambil dari setoran — setoran bervalidasi NTPN dianggap SPT Masa (PMK 164/2023 Pasal 7 ayat 5), jadi setoran adalah buktinya; tanda DK3 = catatan owner untuk bulan final.
- **Status per bulan**: nihil · terutang · disetor · kurang/lebih setor · lewat tempo (tanggal setor = `tanggalLapor`, bawaan 15) · data belum lengkap · angka berubah sejak disetor.
  Ambang atas: 70/85/95/100 % dari kumulatif gabung + proyeksi akhir tahun [PERKIRAAN]. Beranda › Perlu perhatian: satu baris (owner). Pengingat jenis `pajak`, H-3.
- **Tidak ada NIK, NPWP, atau nomor rekening** di dokumen modul ini: teks bebas dengan deretan ≥ 10 angka (selain rupiah bertitik ribuan) ditolak.
- **Status pasangan** (owner 24 Sep; `pjAturanPasangan`): PMK 164/2023 Pasal 6 ayat (5), teks dibaca — batas Rp500 juta masing-masing HANYA untuk pisah harta tertulis
  (`pisahHarta`) & istri memilih sendiri (`memilihTerpisah`); Lampiran contoh 4 = MT. Usaha pasangan PH/MT hanya ikut ambang Rp4,8 miliar (omzet suami-istri digabung,
  termasuk PH/MT — PP 20/2026 Pasal 58 ayat 2–3, artikel DJP 8 Jun 2026). `satuKesatuan` = ikut PPh & SATU batas Rp500 juta (dasar UU PPh Pasal 8 ayat 1 belum dibaca
  langsung → [BELUM TERVERIFIKASI] di layar & cetakan). `belumDiketahui` (bawaan) = anggapan paling hati-hati: satu batas berdua.
- **Dua angka omzet untuk konsultan** (owner 24 Sep): per bulan omzet mesin (dasar perkiraan PPh, sesudah potongan nota & retur) DAN omzet sebelum potongan nota
  (`pjPotonganBulan`: + `potonganTransaksi` + tawar di bawah harga daftar lewat rasio `hargaAsliSatuan` / harga jadi — satuan harga beda per jalur; tawar ke atas, nota batal,
  pengganti retur tidak ikut). Tampilan saja, mesin beku tidak disentuh. Cetakan menulis: angka mana yang dipakai **diserahkan ke konsultan**.
- **NPWP di identitas usaha DK1** (owner 24 Sep): kolom tetap ada, **bawaan TIDAK dicetak di kop mana pun** (`npwpDiKop`, sakelar di Laporan › Setelan; kalau dinyalakan,
  hanya kop penuh). NPWP 16 angka → peringatan "NPWP orang pribadi = NIK; mencetaknya membuka NIK ke semua pembeli." 

## Putaran 25 (25 Sep 2026) — TULANG PUNGGUNG 3: KUNCI PERIODE BULANAN (PR #40 di-merge ke main 25 Sep)

Sesudah owner mengunci bulan M, tidak seorang pun (termasuk owner, sistem lama, kasir darurat, tablet offline) bisa menambah, mengubah, atau menghapus
catatan bertanggal di bulan M. Kesalahan yang ketahuan belakangan dibetulkan dengan catatan HARI INI (retur, cocokkan, bayar bon); catatan lama tidak disentuh.
Peta & keputusan owner K1–K6: `docs/peta-kunci-periode.md`. Uji server: `docs/uji-rules-v4.md`.

- **Dokumen kunci** `aturanToko/kunciPeriode` `{ sampaiBulan, riwayat }` + setelan `aturanToko/kunciAtur` `{ tenggang }`. Inti tanpa impor: `js/data/kunci-periode.js`
  (bulan WIB, koleksi bertanggal = rules v4, hitungan get() server, pemecah kiriman). Layar: `js/layar/kunci-periode-logika.js` + kartu **Kunci bulan** di
  Uang › Tutup buku; satu baris di Beranda › Perlu perhatian (diam selama kunci belum bisa dipakai).
- **Daftar periksa** (⛔ memblokir): putaran 25b · tenggang · catatan tertahan/ditolak di perangkat ini · nota parkir · perangkat antre > 0 · perangkat tanpa
  denyut 24 jam (bisa dinyatakan "sudah tidak dipakai" kalau antre & ditolaknya 0). Dicentang owner: hari tanpa tutup hari (libur hanya hari tanpa nota;
  "diterima apa adanya" wajib alasan — tutup hari TIDAK dibuat mundur), karcis belum dirinci, omzet luar, periksa ulang pembelian (K2), nama mirip berbon (K3),
  upah (K5). **`KP_SIAP_25B`**: kunci PERTAMA menunggu putaran 25b — sejak 25b `true` (kasir memisahkan catatan ditolak, sistem lama hanya-baca).
- **Penjaga pusat** (`toko.js jagaKunci`): SEMUA tulisan layar — bulan terkunci atau > 18 pemeriksaan kunci = tidak dikirim, dengan kalimat. Jalur besar
  bertahap (`tulisBertahap`, rencana tersimpan di perangkat, dilanjutkan dari Menu › Toko ini › Perangkat & antrean › Antrean kirim): SATUKAN, hapus nama, tarik balik rincian, koreksi/hapus adukan.
- **Pembalik**: tombol koreksi/hapus untuk catatan bulan terkunci berganti "Bulan X terkunci — cocokkan / buat retur hari ini" dan membuka alur lama dengan
  barang asalnya. Hapus + dokumen kini SATU kiriman di semua layar (dulu dua kiriman, hasil kedua tidak diperiksa). Hapus di Laporan › Pajak dulu diabaikan — ditambal.
- **Final bulanan**: `lpFinal` = era ATAU bulan ≤ sampaiBulan; `lpTahunFinal` = era ATAU 12 bulan terkunci. Pajak: keadaan terkunci per bulan, peringatan
  setoran untuk bulan yang belum dikunci. `pajakSetoran` & `pajakOmzetLuar` tidak dikunci (K6); ubah/hapusnya menulis jejak dengan nilai lama.
- **Rules v4** (`firestore.rules`; v3 utuh di `firestore.rules.v3`): payung owner dihapus; bulan WIB dari `request.time`; **tenggang minimal 3 hari**
  ditegakkan server (bulan M dikunci paling cepat tanggal 4 bulan M+1; tanggal 1–3 catatan bulan lalu tanpa get()); owner 1 get() per operasi bulan
  lampau; kasir@ create dinilai sama dengan owner (update hanya tulis-ulang identik, tidak pernah hapus, 1 dokumen per permintaan); bukan-owner tanpa
  get() kunci (hanya bulan berjalan / tenggang).
- **Tutup buku tahunan (K1) — rancang ulang WAJIB selesai sebelum Desember 2026**: sungguhan ditolak selama tahunnya punya bulan terkunci, DAN (diukur)
  saldo pembukanya > 18 pemeriksaan kunci (pembuka piutang = tanggal utang tertua, bon pemasok = tanggal bon; cadangan toko 25 Sep: 24) → ditolak di layar
  sebelum dikirim. Rancangan baru: arsip = salinan + penanda, tidak menghapus; catatan dasar 10 tahun; tiap kiriman ≤ 18. **Bagian "tiap kiriman ≤ 18"
  SELESAI di "Tutup buku bertahap" (bawah)**; penolakan selama ada bulan terkunci di tahun itu (arsip yang menghapus) TETAP — keputusan owner.

## Putaran 25b — antrean kasir tidak macet, batal karcis darurat (26 Sep 2026, PR #41)

- **Kasir darurat & kasir.html (sw-kasir v26)**: jawaban server dipilah tiga — 401 = layar masuk; 403 dengan kunci masuk = DITOLAK ATURAN (mis. bulan
  terkunci) → daftar "ditolak" di HP itu (`darurat_gagal_v1` / `kasir_gagal_v1`), tidak diulang, tidak dihapus, catatan sesudahnya tetap terkirim;
  sinyal / 429 / 5xx = tetap antre. Pita merah + daftar tanggal/jam/nominal; "sudah dicatat ulang" = dua ketukan, pindah ke arsip HP. Denyut: antrean,
  `gagal` (= ditolak), `versi` = VERSI sw-kasir.js. Versi tampil di bilah atas ("versi 25b").
- **Beranda › Perlu perhatian** (owner): HP kasir yang antre / punya catatan ditolak / masih versi < `KP_VERSI_KASIR_25B` (`kpPerhatianPerangkat`).
  **Daftar periksa kunci bulan** ⛔ baru: semua perangkat kasir yang berdenyut 7 hari terakhir sudah versi 25b (nama perangkat disebut).
- **Batal karcis kasir darurat** (Jual › pita karcis › lembar Karcis kasir › *batalkan*, alasan wajib): bentuk = `mulaiBatalkanTrx` sistem lama
  (`karcis-logika.js susunBatalKarcis`). Dijaga `alat-uji/uji_batal_karcis.py`.
- **Sistem lama HANYA-BACA** (keputusan owner 26 Sep, `docs/peta-pensiun-sistem-lama.md` §5–§6): satu penjaga `penjagaTulis()` di `index.html`;
  terbuka hanya setelan jenis beras, operator & PIN kasir, PIN owner, dan pulihkan cadangan lewat ketik PULIHKAN (`docs/prosedur-pulih-darurat.md`).
  Katalog kasir (`ringkasanKasir`) tetap diterbitkan sistem lama — `/baru/` belum punya penerbitnya (putaran tersendiri, bersama pindahan setelan). **25c: sudah pindah — lihat di bawah.**
  Antrean lama dikirim sekali; yang ditolak ke daftar "ditolak" di pita. **`KP_SIAP_25B = true`**.
- **Bayar bon dari bulan terkunci LOLOS** (rules v4 menilai `bonTanggal` hanya untuk bon lama BARU): `alat-uji/uji_bayar_bon_terkunci.py` + Playground
  ★D di `docs/uji-rules-v4.md`.

## Putaran 25c — pindahan terakhir: katalog kasir, jenis beras, operator & PIN (27 Sep 2026, PR #45)

Peta & keputusan owner: `docs/peta-pindahan-terakhir.md`. Sesudah ini tidak ada pekerjaan harian yang butuh sistem lama; di sana tinggal baca riwayat &
pulihkan dari berkas cadangan.
- **Katalog kasir** (`ringkasanKasir/aktif`, bentuk TETAP — keputusan owner): `data/katalog-kasir.js` (kk). Isi = `susunIsiKatalogKasir` VERBATIM
  (pindah_mesin.py); diterbitkan `firebase.js` 4 detik sesudah tiap perubahan data, hanya kalau isinya beda dari dokumen server, hanya dari perangkat owner
  yang semua koleksinya sudah dijawab server (bukan salinan perangkat); terbit harga menyertakannya di writeBatch yang sama (`kkSertakan`); ditulis apa
  adanya tanpa atribusi/jejak (`kkMentah`, seperti index.html). Beranda: "Katalog kasir: diperbarui …" + Perlu perhatian (belum sampai / gagal terbit /
  HP kasir masih v26 / HP penjaga masih memegang katalog lama menurut denyut `katalog`). Modal & daftar bon tetap ikut ke akun kasir sampai putaran tablet.
- **Kasir darurat v27** (izin owner): ambil katalog saat layar dinyalakan & tiap 5 menit (jadwal denyut); denyut membawa `katalog`. `KK_VERSI_KASIR_TERBARU`
  = VERSI sw-kasir.js; `KP_VERSI_KASIR_25B` tetap kasir-v26 (lantai kunci bulan).
- **Jenis beras**: `layar/jenis-beras-logika.js` (jb). `ambilPetaJenisBeras()` = dokumen `pengaturan/jenisBeras` dulu. Harga (pil jenis di papan owner,
  lembar pilih/ketik/kosongkan, daftar "Jenis beras · N/M terisi"), Stok › Gudang (kartu per jenis), Jual (baris saring rak; urutan rak tetap).
- **Operator & PIN**: `layar/akses-kasir-logika.js` (op), tab **Kasir & PIN** di Menu › Peran & persetujuan (**tab dicabut 7 Okt** — bagian "Paket dokumen &
  sisa"; logikanya tetap diuji). Dokumen `pengaturan/aksesKasir` ditulis
  TANPA `pin` (owner: PIN operator dicabut); "Cabut PIN operator" tampil selama masih ada PIN tersimpan. PIN owner `pengaturan/keamanan` { garam, acak }
  (acakPin verbatim).
- Uji: `uji_katalog_kasir.py` (statis + jsc + Chrome), `uji_setelan_jenis_beras.py`, `uji_operator_pin.py` (+ kontrol, CI).

## Putaran 27 — stok & merek (27 Sep 2026, PR #46)

Peta Tahap 0 & keputusan owner: `docs/peta-stok-merek.md` (§13 = keputusan 27 Sep). Tanpa koleksi baru, rules v4 tidak berubah, mesin beku tidak disentuh.
- **Bagian 1 — Cocokkan dipisah** (`stok-catat-logika.js`, `wadah-bernama-logika.js`): tab **Tumpukan gudang** (karung utuh 50/25 + lepas; selisih × modal)
  dan **Wadah literan** (isi per wadah dalam takar/liter/kg + karung terbuka di belakangnya; selisih dibagi ke MEREK ASAL menurut komposisi; susut
  ≤ batas owner `susutWajarKg` × hari tanpa alasan, di atasnya alasan wajib; isi ulang yang lupa dicatat ditawarkan dicatat). Buku tetap lewat
  `penyesuaianStok` (kolom `bagian: 'tumpukan' | 'wadah'`); Papan Kapur menulis dua kejadian berbeda.
- **Bagian 2 — Varian merek per belanja** (`varian-logika.js`): harga beli beda > `aturanToko/catatStok.batasVarian` (bawaan 5 %) dari modal berjalan →
  "Sama barangnya / Beda mutu"; beda mutu = nama sendiri "Merek · Mutu" (jenis beras ikut induk, usul harga = modal + target); varian juga bisa dibuat
  dari Harga & Pemasok. Kolam lama tidak disentuh.
- **Bagian 3 — Arsip produk** (`arsip-logika.js`, dokumen `aturanToko/produkArsip`): nama/kemasan yang habis → Isi / Arsipkan / Hapus (hapus hanya kalau
  tidak pernah bertransaksi). Arsip hilang dari rak Jual, katalog harga, label, dan katalog HP kasir (`kkIsi` = `susunIsiKatalogKasir` lalu disaring —
  fungsi salinannya tidak diubah); riwayat & laporan tetap. Harga › Produk arsip untuk memulihkan; barang masuk atas nama arsip bertanya pulihkan / varian.
  **3b (owner 8 Des 2026) — HAPUS PERMANEN dari daftar Arsip**: Produk arsip bisa dicentang banyak → "Hapus permanen N" → "YAKIN hapus N nama? KETUK LAGI"
  (owner saja; rules tidak berubah). Entri arsipnya DITANDAI `hapus: true` + `hapusTanggal/hapusJam/hapusOleh` di dokumen yang sama (bukan dibuang), jadi
  semua saringan arsip tetap menyembunyikannya (tablet ikut — `produkArsip` sudah terbaca staf sejak rules v8). Saringan tambahan khusus nama dihapus
  (`arPemeriksaHapus`, `arSaringBukuKarung/Kemasan` — buku NOL saja; buku yang berisi lagi tetap tampil): Laporan › Harga beli (kelompok yang semua namanya
  dihapus; jualannya tetap ikut omzet & disebut), daftar Stok (`daftarBarang` → Gudang, Dasbor, stok minimum, cek pesanan), Stok › HPP, Stok › Cocokkan
  (tumpukan & kemasan), Stok › Kartu stok, Stok › Tempat (Atur tempat tetap membersihkan peta nama tersembunyi bila tempatnya dibuang), Jual › Retur tanpa
  nota (retur atas nama itu: pulihkan dulu), Beranda, Kelas mutu, Jenis beras, Cari di Menu, pemetaan HET yatim. Dibuang: harga katalognya +
  draf/label/"sengaja" (bukan jenis beras & kelas mutu); dokumen katalog kemasan ukuran u = juga harga karung utuh beras senama, jadi dibuang hanya bila tidak
  ada pemilik hidup lagi (`arPemilikKemasanHidup`: kemasan senama belum dihapus permanen, atau beras senama yang masih punya buku / buku per ukuran / harga
  per kg). Ditolak SELURUHNYA bila satu saja belum diarsip, bukunya belum nol (juga buku per ukuran, karung belakang wadah, kemasan adukan dibuka), di
  keranjang / nota parkir perangkat ini, pesanan pelanggan belum selesai, order rutin jalan, pesanan ke pemasok menunggu, atau wadah aktif (isi wadah /
  literan langsung tanda owner / nama wadah — dibaca layar lewat `arKonteks` harga.js); keranjang, parkir, pesanan, order rutin, dan isi wadah dicocokkan
  dengan SEMUA buku milik nama itu (`arBukuMilik`: juga 'Merek 25 kg'). Tiap sebab menyebut jalan keluarnya (nama wadah: ganti nama wadahnya, atau biarkan
  di arsip). Centang yang basi dilepas (`arPilihHapusSah`: N di tombol = yang dikirim; di ketukan YAKIN berhenti dulu dengan kabar). Paling banyak 120 harga
  katalog sekali kirim. Daftar & Pulihkan (kembali ke Produk arsip, harga tidak kembali): Menu › Toko ini › Riwayat & batal › **Nama dihapus**.
- **Bagian 4 — ½ karung** (`setengah-logika.js`): kemasan 50 kg hasil campuran → "jual ½ (25 kg)"; buku lewat jalur pemecah Adukan (1 × 50 → 2 × 25) di
  kiriman yang sama dengan notanya (putaran 28b: juga saat merinci karcis kasir — pemecah bertanggal & berjam karcis, tarik balik rincian mencabutnya); harga 25 kg = katalog, belum ada → usul ½ harga 50 kg dibulatkan ke atas ke Rp100 (owner boleh ubah, ikut disimpan).
- **Bagian 5 — Wadah bernama** (`wadah-bernama-logika.js`): wadah = tempat bernama, harga per liter melekat pada wadah. Literan wadah dipecah jadi baris
  internal per merek asal menurut komposisi isi (`pecahItemsWadah`: `dariWadah`, `takaranId`; nama tampil = wadah; kantong di baris pertama); struk,
  Hari ini, Sering & Papan Kapur menggabung (`gabungTakaran`). HPP = rata-rata tertimbang isi. Takar bertanda `bukuAsal` (tidak lagi pindah buku —
  menggantikan Putaran 10). Katalog: baris liter hanya wadah + merek **literan langsung** (aturan wadah `literanLangsung`, terbaca karyawan);
  tab **Literan** (harga liter yang tidak dipakai bisa DIHAPUS di sana: dokumen katalognya saja, riwayat terbit & nota tetap). Barang masuk & varian menolak nama wadah/kelas kecuali `merekKarung` (Aturan wadah). Ganti nama wadah membawa isi, karung terbuka &
  harga liter. Peralihan: isi & baris lama tanpa komposisi tetap milik nama wadahnya (nama lama dijual sampai habis, lalu diarsipkan).
- Uji: `uji_cocokkan_terpisah.py`, `uji_varian_merek.py`, `uji_arsip_produk.py`, `uji_arsip_hapus.py` (3b), `uji_setengah_karung.py`, `uji_wadah_bernama.py` (+ kontrol, CI).

## Putaran 28 — wadah punya stok sendiri (28 Sep 2026, PR #47 dan #48 di-merge ke main)

Keputusan owner 28 Sep & rinciannya: `docs/peta-stok-merek.md` §14. Tanpa koleksi baru, rules v4 tidak berubah, mesin beku & kasir*.html tidak disentuh.
- Tiap wadah punya **buku sendiri** `'Wadah <nama>'` (data/toko.js `kunciStokWadah` / `petaStokWadah` / `stokMerekSaja`), lahir lewat satu baris batch
  `stokAwal` 0 kg (`lahirBuku`) — mesin beku hanya memotong nama yang lahir lewat batch. Takar = pindah buku karung → wadah (modal ikut); literan
  memotong buku wadah saja; cocokkan wadah = susut wadah; ganti nama membawa stok; atur susunan menolak melepas wadah berstok.
- **Pindahan awal** (Stok › Wadah literan, dua ketukan, owner): isi tercatat → buku wadah; nilai stok, laba, tumpukan tidak berubah.
- **Tiga pintu** karung di belakang wadah: tumpukan gudang · baru datang dari pemasok · kemasan jadi hasil adukan (`susunBukaKemasan` → buku sendiri
  `'Adukan <nama> <ukuran> kg'`, tidak dicampur ke buku merek pemasok).
- **Karung wadah** `'Karung wadah <nama>'`: sisihkan saat tutup toko (bawaan 10 kg, Aturan wadah), tuang balik saat buka, bongkar setahun sekali (ditimbang;
  selisih = susut wadah). Rincian wadah di Stok › Wadah literan.
- Katalog HP kasir: buku wadah berharga liter wadahnya (`wbSaringKatalogKasir` di `kkIsi`).
- **Buku per ukuran**: karung 25 kg merek yang datang dua ukuran → buku `'Merek 25 kg'` (barang masuk otomatis, `indukUkuran`); stok lama dipisah di
  Stok › Cocokkan › Tumpukan gudang dengan hitungan karung 25 kg utuh. Harga karung 25 kg = katalog merek induk.
- Buku wadah tidak tampil di daftar merek mana pun (rak karung/repack, gudang, harga karung, barang masuk, cocokkan tumpukan, adukan, tempat, belanja, HPP).
- Uji: `uji_wadah_stok_sendiri.py` (+ kontrol, CI).

## Putaran 29 — uang: biaya karyawan, upah per orang, bayar pemasok lewat transfer (28 Sep 2026, PR #49 di-merge ke main)

Permintaan owner 27 Sep: tahu berapa laba kotor yang habis untuk keperluan toko dan berapa untuk para karyawan. Peta Tahap 0: `docs/peta-uang-karyawan.md`.
Tanpa koleksi baru, tanpa dokumen per orang, rules v4 tidak berubah, 28 mesin beku & `index.html`/`kasir*.html` tidak disentuh; yang baru hanya KOLOM di dokumen yang sudah ada (§7 peta).
- **Tiga tujuan uang keluar** (K1): Untuk toko · Untuk karyawan · Untuk pribadi. "Untuk karyawan" (kopi, rokok, makanan jadi dari warung) = kolom baru `untuk: 'karyawan'` di
  `pengeluaranHarian`, kategorinya TETAP `toko`/`tokoDompet` → laba bersih turun sama seperti biaya toko; bahan mentah untuk memasak makan karyawan = toko. Pribadi tetap bentuk lama.
  Semua penulis otomatis (biaya admin K4/H2, MDR Tutup hari, tagihan tambahan, titipan tablet) menulis `untuk: 'toko'`. Catatan lama tanpa `untuk` = **belum dipilah** (dihitung di
  biaya toko, jumlahnya disebut; tidak ada pemilah ulang). Atur: `perluKaryawan` + tombol "→" memindahkan keperluan antar tujuan; satu nama tidak boleh di toko DAN karyawan.
- **Upah per orang** (K2, lembar Karyawan): `aturanToko/upah.orang[].upah[] = [{mulai, satuan hari|minggu|bulan, tarif}]` di dokumen bersama yang sama. Tarif per hari suatu
  tanggal = entri terbaru yang `mulai ≤ tanggal` (`tarifHariPada`); tanpa entri → `tarif` bersama (bawaan). Minggu ÷ 7, bulan ÷ jumlah hari bulan itu, dibulatkan ke rupiah dulu;
  setengah hari = separuh dibulatkan (`upNilaiHari`). `hitungUpah` membaca tarif PER HARI → gajian yang melintasi tanggal berlaku membayar dua tarif; `rincianTarif` per ruas
  masuk slip (teks & dokumen `slipUpah.rincianTarif`, `satuan`); baris gaji per bulan = Σ rupiah per hari. Slip lama tidak berubah. Entri tanpa tanggal / tarif 0 / satuan asing /
  dua entri bertanggal sama DITOLAK.
- **Laba kotor → ke mana** (Laporan › Laba & Bulanan, `keManaLabaKotor`): laba kotor → biaya toko (harian bukan-karyawan + jatah tagihan bulanan; di dalamnya potongan QRIS &
  biaya bank disebut) → biaya karyawan · upah (jatah gaji KOTOR) → biaya karyawan · di luar upah → hapus buku → susut & selisih stok (mesin menaruhnya di BAWAH laba kotor) →
  = laba bersih mesin → ambil pribadi owner (`priveRentang`: prive laci + kasbon dialihkan + tarik modal) → sisa. Dipilah lewat `pilahHarian` (uang-logika); wajib MENUTUP
  (kalau tidak, kartu menulis "TIDAK MENUTUP — laporkan"). Bulan terkunci/tutup buku = FINAL; bulan tanpa catatan disebut.
- **Bayar bon pemasok tunai / transfer** (H2): cara bayar dibaca dari `dari` (rekening = transfer; `caraDari`), tanpa kolom baru di `utangPemasokMutasi`. `hitungBayar(d, kini, S)`
  / `susunBayar(d, w, S)` menerima `saldoKantong()` dari layar (supaya modul bon tidak mengimpor balik uang-logika) dan menjaga isi kantong yang dipilih; tanpa S = total kas
  seperti dulu. Dokumen biaya admin kini membawa `dari` (cacat lama: tanpa `dari` → dipotong dari LACI di saldo per tempat) + `untuk: 'toko'`; utang turun sebesar nominal bayar.
  Rekening yang belum pernah diisi (titik kas 0) disebut & ditawari **catat isi rekening** (K4 Pindah uang → `susunTitikRekening`: `pengaturan/titikKas` baru bertanggal KEMARIN,
  laci/brankas/amplop = hasil hitung sampai kemarin, rekening = isi m-banking − gerakan rekening hari ini; bila titik sudah hari ini → ditulis ulang). Buku bon menyebut tunai/transfer + admin.
- Uji baru (CI): `uji_uang_karyawan.py`, `uji_upah_per_orang.py`, `uji_bayar_pemasok_transfer.py` (+ kontrol; asap cadangan + ASAP GLOBAL laba tiap bulan byte-sama dengan main).

## Putaran 30 — harga beli per kelas mutu (28 Sep 2026, cabang `tulang-punggung/30-harga-kelas`)

Masalah owner 28 Sep: pemasok mengganti nama merek walau barang & harganya sama, jadi "harga lalu" di Barang masuk hilang dan riwayat harga terputus.
Peta Tahap 0 & keputusan owner: `docs/peta-harga-kelas.md` (§12–§13). Tanpa koleksi baru, rules v4 tidak berubah, 28 mesin beku & `index.html`/`kasir*.html`
tidak disentuh; ASAP GLOBAL omzet/laba/neraca/nilai stok byte-sama.
- **Kelas mutu** = nama wadah (aturan wadah `daftar`; `merekKarung` = kelasnya sendiri) atau merek berbuku yang dipilih owner. Dokumen
  `aturanToko/kelasMerek {peta {merek: kelas}, asal {merek: owner|tebakan}, kelasSendiri []}` (owner saja). Logika `kelas-merek-logika.js` (`km`), tanpa DOM.
- **Dua macam kelas**: BERWADAH → buku tetap per merek pemasok, peta hanya lapisan baca; TANPA WADAH (`kelasSendiri`, mis. ketan — sejak awal bukunya atas
  nama kelas) → baris dibukukan ATAS NAMA KELAS + kolom baru `merkPemasok` di `batchMasuk.merkList[]` (mesin beku & cadangan mengabaikannya; tampil di Buku
  kedatangan "Kelas (merek)", garis waktu HPP, kartu Per kelas). Pertanyaan varian (`batasVarian`) berlaku atas nama kelas.
- **Tebakan** hanya dari nama = nama wadah · catatan karung ber-`wadah` (terbaru) · resep wadah; jenis beras cuma petunjuk. Tebakan yang dibiarkan saat Simpan
  ditulis SEBAGAI tebakan (daftar menandai "belum dikonfirmasi owner"); keputusan owner tidak pernah ditimpa tebakan.
- **Barang masuk** (`hitungMasuk`): merek dikenal → "lalu Rp… · tanggal · pemasok" (angka = mesin `hargaTerakhirPerKg`, tanggal & pemasok dari `riwayatModal`)
  + ▲▼=; merek BARU → pil kelas (nama wadah, kelas sendiri, merek berbuku) + "tanpa kelas"; kelas berwadah → harga lalu kelas (`kmHargaLaluKelas` =
  gabungan `riwayatModal` anggota, kedatangan nyata saja, pemasok yang dipilih diutamakan, pemasok lain di sebelahnya, batch yang dikoreksi dikecualikan);
  beda > `batasVarian` dari kelas → kalimat lunak "kelasnya benar?" yang TIDAK memblokir; peta ditulis DALAM kiriman Simpan barang masuk yang sama (simpan
  ditolak → peta tidak tertulis); draf localStorage membawa `kelas`/`kelasPilih` per baris. Koreksi kedatangan lama: kelas tidak ditanya.
- **Daftar "Kelas mutu · N/M terisi"** di Harga › Katalog (samping Jenis beras): pil kelas, "tanpa kelas", "nama ini KELAS, bukan merek", usulan kelas tanpa
  wadah = literan langsung.
- **Kartu Per kelas** (Stok › HPP / modal, tab baru): tiap kedatangan anggota satu garis (nama asal · pemasok), rata-rata tertimbang kg per bulan ▲▼,
  kalimat batas periode data WAJIB (per kuartal hanya bila ≥ 2 kuartal berisi); merek tanpa kelas & belum dikonfirmasi disebut.
- **Ganti nama wadah** membawa nilai peta kelas di kiriman yang sama (`kmSusunGantiNamaWadah`, dipakai Stok); nama baru yang sudah jadi kelas lain ditolak.
- Uji: `uji_kelas_merek.py` (+ kontrol, CI). Uji lama yang bundelnya bertambah modul (stok-hpp & kelas-merek): arsip produk, varian merek, wadah bernama,
  stok, kunci periode; jangkar kontrol buku ukuran mengikuti baris merkList yang baru.
- Tugas owner sesudah putaran ini hidup (bukan pekerjaan Claude): memetakan merek kedatangan 18–28 Sep di daftar Kelas mutu dari mutu karungnya; menandai
  kelas tanpa wadah; mengoreksi kedatangan 28 Sep baris merek ketan menjadi nama kelas + `merkPemasok` lewat Buku kedatangan › koreksi.

## Putaran 31 — pemantapan: empat perbaikan kecil serah terima 28 Sep (cabang `pemantapan/31-empat-kecil`)

- **31.1 Rinci karcis bertanya NAMA kalau harganya sama** (`karcis-logika.js kelompokkanTebakan`): tebakan dengan bentuk sama (jalur, berat, jumlah, harga
  pas) tapi nama beda digabung jadi satu tebakan `seharga` berisi `pilihan[]`; `pakaiTebakan` pada tebakan seharga tidak mengisi keranjang, melainkan
  menyetel `kcPilih` (Jual menggambar "Harga sama — yang mana?"); memilih namanya = tebakan biasa. Dulu IR64 Ascent/Elevate/Apex yang seharga tertukar.
- **31.2 "Jual dulu, tandai untuk dicocokkan"**: TAHAP 0 saja — `docs/peta-jual-tandai-cocok.md` (jalur jujur: nota tercatat, baris `perluCocokkan` +
  `kurangKg/Unit`, buku tetap minus, item di kartu "Mana yang belum dicocokkan?"). Owner menjawab §5 pada 28 Sep (peta §6: owner saja, kolom `perluCocokkan` + `selisihKg`, pemeriksaan ulang tidak berubah, tuntas = cocokkan bertanggal ≥ nota, pita di Jual) → dibangun di cabang sendiri `pemantapan/31b-jual-tandai-cocok` sesudah 31 masuk main.
- **31.3 Penjaga catatan bertanggal MUNDUR** (`jual-logika.js ckCocokTerakhir / ckCocokTerakhirKemasan / ckKalimatMundur`; dipakai `susunSimpanMasuk`
  & `susunSimpanAdukan`): barang masuk / adukan yang tanggalnya sebelum cocokkan terakhir nama itu (hitungan fisik tumpukan; cocokkan wadah & rework tidak
  ikut — pola putaran 11) → dua ketukan, kalimat menyebut tanggal & jam cocokkan terakhir dan "buku terpotong dua kali". Tidak memblokir. Koreksi kedatangan
  lama tidak ditanya. Isi ulang wadah & pindah stok selalu bertanggal hari ini (tidak bisa mundur).
- **31.4 Rework 11 Sep bermodal nol**: hanya ditunjukkan (`docs/temuan-rework-modal-nol.md`) — dokumen `penyesuaianStok dariRework` 41,5 kg atas nama kelas; mesin menilai kg itu
  dengan modal rata-rata (dokumen saja yang Rp0); jalur koreksi yang ada tidak menjangkau dokumen rework tanpa bahan → owner memilih (b): tidak ada tulisan data, temuan DITUTUP (kg itu sudah bernilai rata-rata di buku).
- Uji: `uji_pemantapan_31.py` (+ kontrol, CI); `uji_stok_baru.py` asap cadangan mengiyakan penjaga mundur (`mundur: true`).

## Putaran 31b — jual dulu, tandai untuk dicocokkan (28 Sep 2026, cabang `pemantapan/31b-jual-tandai-cocok`)

Keputusan owner §6 `docs/peta-jual-tandai-cocok.md`. Tanpa koleksi/dokumen baru, rules v4 tidak berubah, mesin beku & `index.html`/`kasir*.html`/katalog kasir
tidak disentuh (kasir tetap menahan).
- **Pemeriksaan ulang stok saat mencatat TIDAK berubah** (`periksaStokKeranjang`); `simpanNota` memisahkannya: `alasanTolak` dulu, lalu stok. Gagal stok +
  akun **OWNER** (`s.tembusBoleh` dari `bukanOwner`) → ketukan pertama ditahan dengan kalimat "Buku X kurang N kg — jual dulu, tandai untuk dicocokkan?" +
  `perluTembus` (daftar `barisTembus(s)`: bebas/butuh/selisih/selisihKg per baris); ketukan kedua (`tembusYakin`) mencatat nota apa adanya, baris yang
  melampaui diberi kolom `perluCocokkan: true` + `selisihKg` (karung × berat, kemasan unit × ukuran, literan L × rasio, repack kg). Staf tetap ditahan.
  Buku dibiarkan minus; laba membaca baris seperti nota biasa. Masalah kantong repack bukan langit-langit buku → tetap ditahan semua orang.
- **Tanda tuntas** (`notaTembusBelumCocok`): cocokkan nama itu (`penyesuaianStok` bukan rework, bagian apa pun; kemasan: `penyesuaianKemasan`) bertanggal
  ≥ tanggal nota — cocokkan biasa, tanpa tombol khusus. Nota yang dibatalkan hilang bersama tandanya.
- **Pita di Jual** "N nota tembus stok belum dicocokkan: …" (pola pita karcis) + tombol "JUAL DULU, TANDAI" di bawah kabar saat ditahan; **Stok › Gudang kartu
  keempat** "Mana yang belum dicocokkan?" mendapat baris paling atas "<nama> · N kg tembus · belum dicocokkan".
- Uji: `uji_jual_tandai_cocok.py` (+ kontrol, CI); `uji_jual_baru.py`: kolom nota baru dikenal, jangkar kontrol "stok tidak dicek ulang" mengikuti bentuk baru.

## Putaran 32 — riwayat penjualan (28 Sep 2026, cabang `pemantapan/32-riwayat-penjualan`)

Permintaan owner 28 Sep: "buatkan seluruh riwayat penjualan". Keputusan: layar di aplikasi, **Jual › tab Riwayat** (sesudah Retur), tindakan per nota **Struk** dan
**Retur**. Baca saja: tanpa koleksi/kolom baru, rules v4 & mesin beku tidak berubah. Logika `riwayat-logika.js` (`rw`), tanpa DOM.
- **Satu nota** = kunci panel "Hari ini" (`grupNota` → `trxId` → `id`); baris internal satu takaran wadah digabung (`gabungTakaran`). Nota berlaku = baris belum
  dibatalkan / belum digantikan rincian (`penjualanMasihBerlaku`); nota batal / sudah dirinci hanya tampil lewat "tampilkan batal / dirinci" (redup, bertanda).
- **Angka**: total nota = Σ `hargaTotal` baris berlaku (= panel "Hari ini"); **omzet = total nota − uang retur hari itu** (`uangKembaliRetur`, rumus mesin laba =
  `rekapHari`), disebut di kepala tiap hari dan di ringkasan selama tidak ada saringan jenis/cara/cari (retur tidak bisa dipilah per jenis/cara).
- **Saringan** menumpuk: periode (hari ini · 7 hari · 30 hari · bulan ini · semua — bawaan semua), jenis (karung · kemasan · literan · repack · wadah · karcis kasir),
  cara (Tunai · QRIS · Bon), cari (nama pembeli, barang, nominal "739.000"/"739000"). 50 nota per halaman, "tampilkan 50 lagi"; jumlah nota & omzet per hari
  dihitung dari SEMUA nota yang cocok hari itu.
- **Tindakan**: ketuk nota → rincian baris; **Struk ›** = lembar struk yang ada (`bukaStruk` trx/grup/id); **retur** hanya di baris karung/kemasan yang boleh kembali
  (`rtDasarNota`) → jalur Retur dengan nota itu ditunjuk (`tunjukNota`); yang tidak boleh menyebut alasannya (mis. nota Bon).
- Uji: `uji_riwayat_penjualan.py` (+ kontrol, CI); `uji_isian_lokal.py`: `rwCari` = pencarian, bukan isian.

## Putaran 33 — gerbang masuk G4, kinerja, gerak (29 Sep 2026, cabang `pemantapan/33-gerbang-kinerja-gerak`)

Permintaan owner 29 Sep: gerbang masuk desain HIFI (G4 dikunci di kanvas "Gerbang Masuk"); "perpindahan layar ada lag, suka nge-freeze apalagi waktu
refresh & pertama buka"; UI lebih hidup & intuitif dari segi gerak; animasi penutup Jual sesudah transaksi (omzet bertambah).
- **Kinerja** (terukur `alat-uji/ukur_kinerja_baru.py`, cadangan lokal: 54 koleksi / ±6.900 dokumen): tiap koleksi yang datang (dari cache LALU server, ±108×
  saat buka) dulu menggambar ulang SEMUA layar, Jual menyusun ulang raknya ±50 ms tiap kali (±3–5,6 dtk hitungan beruntun di Mac). Kini `inti/jadwal.js`:
  `nanti(f)` = digabung sekali per bingkai (masa muat: ±320 ms), `segera(f)` = jalur ketukan (selalu bingkai berikutnya). Bunyi data & status mengantre fungsi
  YANG SAMA (tanpa gambar ganda); layar tersembunyi (termasuk Jual) hanya ditandai kotor dan digambar saat dibuka — itu pun hanya kalau kotor atau DOM-nya
  kosong (dikosongkan tirai). Ketukan pindah layar kini tertahan 0–15 ms (Ringkasan dulu ±80 ms), layar yang tidak berubah tidak dihitung ulang (Harga dulu 182 ms
  tiap kembali). `index.html` memuat 71 `modulepreload` (graf impor app.js, dijaga uji) + preconnect Firebase.
- **Gerak** (`css/gerak.css`, `app.js datangkan/geserPenanda`): layar datang dari ARAH tab (Web Animations pada anak `<main>` — bukan kelas CSS: mengganti
  animation-name memutar ulang animasi dasar section; bukan `<main>`: transform di sana membuat elemen fixed meloncat); penanda pil emas meluncur di menu bawah &
  samping; tombol membal saat ditekan; `gulirkan` mulai dari angka lama & bertahan saat dimorf ulang di tengah gulir.
- **Gerbang G4** (`index.html #modalMasuk`, `inti/gerbang.js`, `inti/gerbang-hiasan.js`, `css/gerbang.css`): pintu kaca bergaris, kotak logo & pil tanggal/jam
  terbelah di SPASI antar kata ("Toko | Beras", "tanggal | jam"), cincin kunci (email mengisi cincin, tiap huruf sandi memutar satu takik), golden hour + siluet
  sawah + burung/capung/kunang (gerak berulang berhenti saat "kurangi gerakan"). ID formulir putaran 23 tidak berubah; 'tampil' = arti lama (dicabut SEKETIKA saat
  membuka, gerak di kelas 'membuka' tanpa menghalangi ketukan). Sebelum Firebase menjawab: gerbang tertutup tanpa formulir; sesi dipulihkan → pintu terbuka cepat
  ±0,9 dtk; sesudah masuk ±2 dtk (cincin sejajar → lubang kunci berputar → cincin mekar → pintu bergeser); Keluar → pintu merapat. Sandi kosong → kolom berdenyut;
  catatan sandi berbahasa toko (owner 29 Sep). Tanpa angka toko (tirai 23c).
- **Penutup omzet Jual** (`jual.js penutupOmzet`): kartu Hari ini DITAHAN (dipasang SEBELUM menulis — snapshot lokal Firestore tidak boleh menaikkan angka lebih
  dulu) selama terima uang & serah terima; koin emas terbang dari panggung ke angka omzet (lembar terbuka / HP → ke pil di atas layar), cincin cahaya & kilau di
  luar `<main>`, angka bergulir, "+Rp" & baris baru disorot. Token per nota: nota berdekatan → patokan terlama, sekali perayaan gabungan; dihitung ulang saat
  mendarat (batal selagi terbang → tanpa perayaan); terkunci → berhenti. Saat mengunci, pil/koin/panggung omzet dicabut (tirai).
- Warisan yang ikut dibetulkan: `tampilkan(false)` untuk semua layar hanya saat MENGUNCI (dulu tiap perubahan akun — akses karyawan diubah owner saat bekerja
  membekukan layar yang terbuka).
- Uji: `uji_kinerja_gerak.py` (+ kontrol, CI: preload = graf impor, penjadwal di jsc dengan jam palsu, sambungan, gerbang, penutup); `uji_akses_baru.py` &
  `uji_layar_kunci.py` mengikuti bentuk baru (penjaga tirai & kontrolnya). Tinjauan adversarial 8 agen: 18 temuan lolos bantahan, semuanya ditambal.
- CI pertama PR #57 merah di `uji_layar_kunci --kontrol`: (1) kontrol 2 DIAM — tirai kini DUA lapis (tiap layar memeriksa `terkunci()` DAN saat mengunci
  semua layar, Jual juga, disembunyikan); merusak `terkunci()` saja tidak lagi membocorkan apa pun, jadi kontrol 2 merusak kedua lapis. (2) 3× DICOBA ULANG
  90 dtk, semuanya skenario Firebase PALSU: `modulepreload` SDK ke gstatic di index.html tidak ikut dialihkan ke `/_palsu/` → halaman uji tetap mengunduh
  SDK sungguhan dan event load menunggunya. Salinan uji kini mengalihkan preload itu juga (skenario palsu kembali tanpa jaringan).
  CI kedua: kontrol 9 (Firebase dari CDN tidak termuat → wajib GAGAL JARINGAN) DIAM — preload membuat SDK tampak "lengkap" tergantung urutan unduhan;
  kontrol 9 kini memutus KETIGA modul SDK di firebase.js dan preload (CDN mati sungguhan). Masih ada 1× DICOBA ULANG 90 dtk di skenario palsu (sebab belum
  terbukti); baris DICOBA ULANG kini membawa catatan waktu (halaman melapor selesai, gambar penahan dijawab, permintaan terakhir) supaya kejadian berikutnya
  menjelaskan dirinya — diagnosis berulang hanya di runner (CLAUDE.md).

## Putaran 34 — rapi-rapi tata letak: Jual (29 Sep 2026, cabang `rapi/34-jual-tata-letak`)

Owner 29 Sep: rapi-rapi = STRUKTUR & TATA LETAK (bukan desain baru, tanpa mockup); boleh pindah blok; Mac paling teliti; penjelas panjang boleh diringkas;
terbit per kelompok (Jual → Ringkasan & Stok → sisanya), Claude merge sendiri sesudah CI hijau. Isi, fitur, angka & alur uang TIDAK berubah.
- **Mac ≥1280** (`kerangka.css`): isi sampai 1720 px; rak = kolom lentur, keranjang (`--lebar-keranjang`) & Hari ini (`--lebar-samping`) selebar tetap dan
  sama-sama menempel saat rak digulir. Kartu rak `auto-fill` menurut lebar RAK (4 sebaris di ±1860 px, 3 di 1440). **1100–1279** (laptop kecil / iPad
  mendatar): dua kolom seperti tablet — tiga kolom menyisakan dua kartu sempit. **Tablet**: kolom keranjang selebar tetap, rak sisanya (2 kartu di 820).
- Kabar (barang masuk, nota barusan, karcis) di tablet & Mac hanya di kolom rak — keranjang & Hari ini tidak meloncat tiap ada kabar. Jarak antarbaris lewat
  margin (baris pita/kabar yang kosong tidak menyisakan dua celah).
- Deret tab rak & saringan jenis: di Mac dibungkus (dulu menjulur tanpa batang gulir, tab terakhir terpotong); HP & tablet digeser, ujungnya memudar.
- Lembar (jumlah, bayar, nama, …) duduk TEPAT di atas kolom Hari ini (Mac) / kolom keranjang (tablet, 1100–1279), tingginya mengikuti isi. Cacat lama:
  tirai di belakang lembar mewarisi `width: 440px` / `46vw` dari aturan lembar → hanya menutup sebagian kiri layar; kini `.lembar:not(.tirai)`, tirai penuh.
- Panggung adegan (`adegan.js sejajarkan`) di tablet & Mac duduk di kolom keranjang, tepat di bawah bilah jumlahnya (dulu di tengah layar menutupi separuh
  rak & kepala keranjang); tetes barang berangkat dari panggung.
- Pita "Nota dicatat ke data toko … · tersambung" (mengulang teks kepala) dicabut; pita hanya untuk keadaan yang wajib terlihat: TANPA INTERNET atau koleksi
  ditolak server (`app.js statusAwas`). Mode cadangan & "belum tersambung" tetap.
- Keranjang: empat tombol 2 × 2. Hari ini: satu garis per baris (dulu dua) dan baris rapat.
- Cacat lama yang ketahuan tinjauan: `body { overflow-x: hidden; overflow-y: auto }` (19 Sep, iPhone ditarik ke samping) membuat body jadi WADAH GULIR
  yang tidak pernah bergulir → `position: sticky` keranjang tidak pernah menempel. Kini `overflow-x: clip; overflow-y: visible` (pasangan lama tetap di depannya
  untuk peramban tanpa clip); halaman tetap tidak bisa digeser ke samping (lebar dokumen = lebar layar di lima layar HP). Lembar di tablet & 1100–1279
  menutupi kolom keranjang → adegan isi ulang wadah dari lembar itu kini diputar di kolom rak. Tepi & tinggi lembar memakai % (bukan vw/vh: batang gulir &
  bilah alamat HP); kolom Hari ini paling sempit 360 px = lebar lembar.
- Uji: `alat-uji/uji_tata_letak_jual.py` (+ kontrol, CI) — statis + jsc: tirai tidak mewarisi lebar, kabar hanya di kolom rak, kartu rak auto-fill, tab Mac
  dibungkus, lembar di atas kolomnya, panggung sejajar keranjang, pita status hanya tanpa internet / ditolak. Dilihat di peramban (cadangan): 1864, 1440, 1280, 1120,
  820 & 390 px — rak, lembar jumlah & bayar, adegan barang masuk & nota, koin omzet.

## Putaran 35 — rapi-rapi tata letak: Ringkasan & Stok (29 Sep 2026, cabang `rapi/35-ringkasan-stok`)

Kelompok 2 rapi-rapi (aturan sama dengan Putaran 34). Di Mac ketiga layar kini selebar 1720 px (dulu Jual 1480, Ringkasan 1480, Stok 1180).
- **Stok › Gudang**: tombol kerja (Barang masuk, Adukan, Cocokkan, Kantong, Tempat simpan, HPP) dulu di dasar halaman ±2.600 px di Mac. Kini di
  `<aside class="stok-samping">` tepat sesudah kartu pertanyaan: HP & tablet urutan tanya · tombol · jawaban · per jenis (aside `display: contents` +
  `order`); Mac jawaban di kiri, tombol + "Beras di buku per jenis" di kolom kanan yang menempel; ≥1280 daftar jawaban dua kolom yang urut ke BAWAH
  (`columns`, daftar peringkat tetap terbaca 1, 2, 3 di kolom kiri). Tinggi halaman di 1864 px: ±2.600 → ±1.270. Lembar (Barang masuk, Cocokkan, …),
  Papan Kapur & Karantina tetap paling lebar 1180 px, rata kiri di bawah judul — formulir tidak melar. Wadah literan selebar halaman: 8 wadah sebaris di ±1860 px.
- **Ringkasan**: kas, uang hari ini, perlu perhatian & catatan katalog satu `<aside class="rk-samping">` (dulu sel lepas: pita sumber cuma separuh lebar,
  catatan katalog melayang di sel sendiri). HP tetap hero · nota · samping; tablet nota | samping; Mac hero & nota di kiri, samping kanan menempel. Pita
  sumber yang kosong tidak menyisakan baris.
- Tinjauan adversarial (7 lolos → 4 cacat, semua ditambal): samping Ringkasan yang lebih tinggi dari hero + nota dulu membuka lubang di bawah hero (baris
  terakhir kini 1fr, seperti Jual); Atur wadah (formulir) ikut melar (kini hanya kotak wadah yang lebar); pita kabar Stok selebar 1720 di atas formulir 1180
  (kini selebar formulirnya); animasi masuk Ringkasan naik dari bawah (aturan `.kartu:last-child` yang dulu tak pernah kena kini menangkap nota — dicabut).
- Uji: `alat-uji/uji_tata_letak_ringkasan_stok.py` (+ kontrol, CI). Dilihat di peramban (cadangan): 1864, 1440, 1120, 820 & 390 px.

## Putaran 36 — rapi-rapi tata letak: Pelanggan, Harga, Uang, Laporan, Menu (29 Sep 2026, cabang `rapi/36-layar-lain`)

Kelompok 3 rapi-rapi. Harga, Uang & Laporan sudah tiga kolom di Mac (desain kanvas yang dikunci) — yang dirapikan STRUKTUR bersama, bukan isi:
- Di Mac ketujuh layar kerja (Jual, Ringkasan, Stok, Pelanggan, Harga, Uang, Laporan) selebar 1720 px dengan pinggir 22/28/40 px: judul & pil di tempat yang
  sama tiap pindah layar (dulu 1180/1240/1480 px dan pinggir 14 atau 28 — judul meloncat ke kiri-kanan). Pelanggan kini menghitung lebar termasuk pinggir
  (border-box) seperti layar lain.
- Tiga kolom Harga/Uang/Laporan: kolom samping melebar mengikuti layar (`minmax(…, clamp(…vw…))`) — di 1280 px selebar dulu (kolom tengah tidak menyempit),
  di ±1860 px +40–50 px; kolom tengah mengambil sisanya (±810–870 px).
- Menu TIDAK diubah: kolom 860 px di tengah = desain N1 ("Pertahankan desain UI di layar N1", owner 16 Sep).
- Tinjauan adversarial (4 lolos → 3 cacat, semua ditambal): pinggir 28 px dulu dibayar kolom tengah (1100–1339 px menyempit 28 px; di 1100 label UNTUK KARYAWAN
  menabrak nominal) → batas bawah kolom samping 14 px di bawah lebar lama, kolom tengah di 1100 kembali 238 px; lembar/formulir di luar grid (Uang `.ug-lembar`,
  Harga `section > .kartu`, Laporan `.lp-lembar`) ikut melar ke 1664 → 1180 seperti Stok; gambar truk Harga › Belanja (preserveAspectRatio none) melar 1,42×
  di kolom 510 px → paling lebar 360 px.
- Uji: `alat-uji/uji_tata_letak_layar_lain.py` (+ kontrol, CI). Dilihat di peramban (cadangan): 1864, 1280 & 1100 px.

## Putaran 37 — tambalan tinjauan gabungan rapi-rapi (29 Sep 2026, cabang `rapi/37-jual-tambalan`)

Sesudah #58–#60 masuk, gabungannya ditinjau sekali lagi (8 agen, 4 lolos bantahan → 3 cacat, semuanya di Jual, lahir karena sticky kini benar-benar hidup):
- **Keranjang menempel lebih tinggi dari layar** → Ditagih & BAYAR tertahan di luar layar / di bawah nav sampai halaman digulir ke ujung (iPad 1024×768 dengan 3–4
  barang, Mac 1280×800 dengan 4+, HP miring bahkan kosong). Kini setinggi layar paling banyak (tablet 100dvh − 112: 14 atas + nav 84 + 14; Mac 100dvh − 44,
  border-box); DAFTAR BARANG yang bergulir di dalam, total & BAYAR tetap terlihat; layar yang terlalu pendek untuk bagian tetapnya (HP miring) → seluruh
  keranjang bergulir. Diukur (cadangan, 9 barang): Mac 1280×800 BAYAR 687–741, iPad 1024×768 579–633 (nav 682), HP 844×390 terjangkau dengan menggulir keranjang.
- **Lembar dibuka selagi adegan berjalan** tertutup panggung di tablet & 1100–1279 → `jual.js` memanggil `sejajarkanLagi()` (adegan.js) tiap lembar berganti:
  panggung pindah ke kolom rak (terukur 820 px: keranjang x 478 → rak x 28, tidak lagi menumpuk lembar).
- **Tetes emas barang masuk** terbang di bawah kartu panggung (z 60 < 70) → z 71 (di bawah pil & koin omzet 74/75).
- Tinjauan tambalan ini (9 agen, 3 lolos): baris baru jatuh di bawah jendela daftar yang kini bergulir sendiri → sesudah digambar, daftar digulir ke baris baru
  (terukur iPad 1024×768: baris ke-4…7 melewati jendela 307 px, baris terbaru tetap terlihat); daftar paling pendek satu baris utuh (112 px, bukan 56) dan di
  layar pendek (tinggi ≤560, HP miring) daftar TANPA penggulir sendiri — satu penggulir, seluruh keranjang; daftar ber-data-k per struk → pindah / parkir
  struk mulai dari atas (dulu posisi gulir terbawa).
- Uji: `uji_tata_letak_jual.py` +9 pemeriksaan & 9 kontrol (30 lulus · kontrol 23/23).

## Putaran 38 — kendali biaya / cost controlling (29 Sep 2026, cabang `kendali/38-kendali-biaya`)

Permintaan owner: "cari tahu tentang cost controlling dan terapkan ke sistem ini". Kendali biaya = MEMILAH lalu MEMBANDINGKAN; mesin uangnya tidak berubah
(28 mesin beku utuh, ASAP GLOBAL laba tiap bulan byte-sama dengan main). Satu keluarga baru di Laporan: **Biaya** (owner saja, seperti Laporan lainnya),
logika tanpa DOM di `js/layar/kendali-biaya-logika.js`. Lima bagian dalam satu layar:
1. **Jenis biaya** — tiap rupiah di bawah margin kotor jatuh ke TEPAT SATU jenis: upah & gaji · tagihan tetap (listrik/internet/akses/keamanan) · potongan QRIS &
   biaya bank · karyawan di luar upah · bahan pakai & kresek · bensin & angkut · dapur toko · lain-lain; di bawahnya hapus buku piutang & susut/selisih stok
   (mesin menaruh keduanya di bawah laba kotor). Urutan pemilahan uang keluar harian: tanda MDR / biaya bank → kolom `untuk` = karyawan (putaran 29) → kata
   kunci owner → kata kunci bawaan → lain-lain. Kata dicocokkan sebagai AWALAN KATA di batas kata ("roko" kena "rokok"; "donasi" TIDAK kena "nasi"). Yang tidak
   cocok TETAP dihitung (baris Lain-lain) dan disebut "belum dipilah" — tidak ada catatan yang hilang, tidak ada tebakan yang disembunyikan. Wajib MENUTUP:
   Σ jenis harian = harianToko mesin; upah + tetap = jatah bulanan mesin; margin − Σ − hapus buku − susut = laba bersih mesin (kalau tidak, layar bilang begitu).
2. **Anggaran** = setelan owner per jenis per bulan (`aturanToko/kendaliBiaya`: anggaran, ambang lampu, ambang pemicu, kata kunci tambahan). Tanpa anggaran
   lampu mati — yang tampil hanya *acuan terukur* (median ≤ 3 bulan sebelumnya yang punya catatan; bulan sebelum awal buku tidak ikut). Tombol "isi dari acuan"
   mengisi FORMULIR, bukan menyimpan. Anggaran bukan larangan (aturan jatah 22 Agu): lewat tetap tersimpan, bedanya kelihatan hari itu.
3. **Aktual vs anggaran** — lampu hijau (≤ anggaran) · amber (≤ anggaran + ambang %) · merah. Bulan berjalan: jenis variabel dibanding JATAH SAMPAI HARI KE-N
   (anggaran × hari jalan ÷ hari bulan) + perkiraan sebulan (linear, ditandai perkiraan); jenis tetap dibanding anggaran sebulan; upah ditambah upah yang
   BELUM DIBAYAR (dari absen, `upah-logika`) supaya "upah baru sedikit" tidak terbaca hemat padahal belum gajian. Bulan lampau yang upahnya belum dibayar
   juga terlihat. Pos tetap yang belum dicatat bulan ini (ada bulan lalu) disebut.
4. **Pemicu biaya** per satuan, bulan ini vs bulan lalu: biaya toko/kg terjual · HPP/kg · harga jual/kg · margin/kg (arah dibalik: turun = buruk) · harga beli/kg
   kedatangan · bongkar/kg kedatangan (tertanam di HPP, disebut supaya kelihatan) · potongan QRIS % omzet QRIS · biaya karyawan/hari kerja (dibayar + belum
   dibayar + di luar upah, ÷ hari gaji + hari menggantung) · harga kantong/lembar · susut/kg. Naik di atas ambang pemicu → disebut.
   lintas-beda-hitung-T1 (4 Des 2026): bulan BERJALAN, biaya PER KG (pemicu biaya toko/kg, "per kg terjual" Laporan › Biaya, upah/kg & tagihan/kg per baris)
   memakai biaya sampai hari ini (`ugLabaBersih` awal bulan → hari ini: jatah gaji & tagihan dibagi rata per hari), bukan jatah sebulan penuh ÷ kg yang baru
   beberapa hari terjual — dulu awal bulan selalu berbunyi "biaya per kg NAIK" palsu. Kolomnya (`biayaTokoKg` · `semuaBiayaKg` · `jatahKg`) hanya ada di bulan
   berjalan sebelum hari terakhirnya dan tidak ikut potret tutup buku; laba, biaya sebulan, lampu anggaran, tren, titik impas & `kbBiayaKgBulan` tidak berubah.
5. **Titik impas & peringatan** — omzet impas = biaya di bawah margin ÷ rasio margin (margin ÷ omzet ber-HPP, nota tanpa modal disebut tidak ikut); per bulan &
   per hari vs omzet nyata per hari; "sampai hari ini" dari mesin (awal bulan → hari ini): menutup atau kurang berapa & omzet tambahan yang dibutuhkan.
   Peringatan berurutan (awas dulu): lampu, pos tetap belum dicatat, upah belum dibayar, susut ≥ 20 % margin (tanpa toleransi), > 25 % harian belum dipilah,
   cakupan HPP < 95 %, pemicu naik, belum impas, TIDAK MENUTUP — tiap baris menunjuk layar tempat membereskannya. Pareto = pos terbesar (per kata yang cocok /
   per pos gaji & tagihan) yang membentuk 80 % biaya. Tren 6 bulan: margin (emas) vs biaya (platina, merah bila lebih besar), ketuk = pindah bulan.
- Layar: `laporan.js` `gambarBiaya` (kartu: bulan · kepala · yang perlu dilihat · peta biaya (ketuk baris = rincian ≤ 8 catatan) · titik impas · pemicu ·
  pareto · tren · belum dipilah (ketuk keterangan → pilih jenis = keterangannya jadi kata kunci owner) · atur). Tiga lebar: HP satu kolom; Mac
  [bulan+kepala+peta] · [peringatan+impas+pemicu+belum dipilah] · [pareto+tren+atur]. Menu › cari "biaya". Sepuluh pertanyaan Menu tidak ditambah (terkunci owner).
- Koleksi: hanya `aturanToko/kendaliBiaya` yang baru ditulis (owner; rules v4 sudah mengizinkan owner untuk id apa pun di aturanToko, tanpa perubahan rules).
- Batas yang jujur: perkiraan sebulan = linear dari hari yang sudah jalan; kata kunci bawaan = tebakan awal yang owner boleh timpa; upah belum dibayar =
  [PERKIRAAN] dari absen & tarif, bukan angka mesin laba; kedatangan tanpa kg → pemicu per kg "belum bisa dihitung".
- Uji: `alat-uji/uji_kendali_biaya.py` (+ `--kontrol`, CI) — 45 skenario kotak pasir (angka contoh, jam 19 Sep 2026) + 23 kontrol; asap cadangan: tiap bulan
  menutup ke mesin laba, rasio impas = margin ÷ omzet ber-HPP, pareto total = biaya; ASAP GLOBAL byte-sama dengan main. Pengantar: `docs/peta-kendali-biaya.md`.

## Putaran 39 — wadah literan satu buku per kotak (29 Sep 2026, cabang `wadah/39-satu-buku`)

Peta Tahap 0 & keputusan owner: `docs/peta-wadah-satu-buku.md` (§1–§7 akar & pertanyaan; **§8 = enam jawaban owner, bentuk dokumen tiap jalur, tugas
owner sesudah merge**). Tanpa koleksi baru; mesin beku & `index.html`/`kasir*.html` tidak disentuh. **Rules v5** (karyawan menuang & mengecek wadah),
jalan mundur `firestore.rules.v4`.
- **Karung di belakang wadah = buku sendiri** (`data/toko.js` `kunciKarungBelakang` / `petaBukuWadah()` jenis `'belakang'` / `merkAsalKunci`): buku
  `'Karung belakang <wadah> · <merek>'` per wadah × merek asal. Buka karung = pindah buku merek → karung belakang (tumpukan gudang turun di buku), tuang =
  pindah buku karung belakang → wadah (`wbDokBukaKB`, `wbKarungBelakang`, `wbKarungBelakangWadah`). Catatan kolam `karung`/`takar` tetap ditulis bernama
  kunci bukunya + `merkAsal`; `deretanKarung` & layar Stok memajang merek asalnya; `beratKarungBuka` lewat merek asal; tutup buku membawa tanda
  `karungBelakang` + `merkAsal`. Karung lama bernama merek di belakang wadah aktif dipakai sampai habis (jalur lama).
- **Isi ulang tiga ketukan** (`wbSusunIsiUlangTiga(W, M, { jenis: 'karung' | 'setengah' | 'kg', kg? }, w, s, opsi)`, `WB_TAKARAN`): wadah AKTIF ← merek
  asal dari rak × takaran; karung belakang dipakai dulu, kurang → karung baru dibuka dari tumpukan; satu kiriman [lahir?, pindah merek → karung belakang,
  `karung`…, `takar` ber-`takaran`, pindah karung belakang → wadah]; melebihi batas menggunung ditolak dengan kalimat. Panel − / + takar tetap sebagai
  takaran lain (`susunTakarWadah(…, opsi)`, `takaran: 'takar'`).
- **Buku merek asal kurang → tidak diam, tidak menulis hantu**: `{ tolak, perluTandai: [{ merk, buku, butuh, kurang }] }` dari `wbDokBukaKB` /
  `wbSusunIsiUlangTiga` / `susunTakarWadah` / `susunBukaKarung` / `wbSusunAktifkan`; layar menggambar pita dua tombol — "Catat barang masuk dulu"
  (Stok › Barang masuk) atau "TANDAI UNTUK DICOCOKKAN" (panggil ulang `opsi { tandai: true }` → pindah buku bertanda `perluCocokkan` + `selisihKg` +
  `selisihPerMerk`, buku dibiarkan minus; boleh karyawan, namanya tercatat lewat atribusi pusat). Tuntas = cocokkan merek itu bertanggal ≥ dokumen
  (`wbPindahTembusBelumCocok`, digabung `notaTembusBelumCocok()` → pita Jual & kartu keempat Gudang otomatis).
- **Aktivasi per wadah** (`wbDaftarAktivasi()` → `wbSusunAktifkan(W, w, opsi)`): tiap wadah menyebut isi tercatat, merek asal & bukunya, karung terbuka
  lama di belakangnya, kekurangan & alasannya; satu wadah = batch lahir (wadah + karung belakang) + pindah isi (`pindahAwalWadah`) + `isi` `pindahAwal` +
  `komposisi` + per karung terbuka lama: pindah + 2 `karungIsi`. Nilai stok, laba, neraca tidak berubah. `wbSusunPindahAwal` (28, semua sekaligus)
  tidak dipakai layar lagi.
- **Komposisi turunan & banding** (`wbKomposisiTurunan(W, s)` → `{ daftar, banding, terakhir: { jam, oleh, kg, takaran }, teks }`): takar per merek asal
  sejak titik samakan terakhir (komposisi awal di titik itu + tiap takar), disebar sebanding ke buku wadah — bukan angka kedua; tampil di Jual · Stok ·
  dashboard.
- **Cek wadah tutup toko** (`WB_CEK`, `wbCekHari(iso)`, `wbSusunCek(W, hasil, w)`): `wadahLiteran` tipe `'cek'` `{ hasil: 'sesuai' | 'lupa' | 'kosong',
  bukuKg }`; kosong = `wbSusunSisih` seluruh buku ke karung wadah tanpa timbang + cek (butuh wadah aktif). Kartu per wadah aktif di K5; `tutupHari`
  tetap owner.
- **Dua angka satu kotak → selisih disebut** (`wbSelisihWadah(W, s, bebasLiter)`): belum aktif = bebas dijual (buku merek asal) vs isi kotak tercatat →
  "aktifkan"; aktif = tiap karung belakang catatan vs buku → "samakan karungnya".
- **Rules v5 & akses**: `firestore.rules` `stafBuatWadah` (tipe takar/karung/karungIsi/cek) · `stafBuatLahir` (batch LAHIR BUKU 0 kg) untuk
  `ben`/`karyawan`; `akses.js` `BUAT_STAF` + `wadahLiteran` & `batchMasuk`, `TIPE_WADAH_STAF`, `batchLahir`, `SERVER_BUKA.isiUlang`; `sistem-logika`
  tindakan ke-14 `isiUlang` "Isi ulang & cek wadah literan" (bawaan `sendiri` keduanya). Penjaga perangkat berkata sama dengan rules; aturan wadah,
  titik samakan isi, kedatangan sungguhan, `tutupHari` tetap owner. `periksa_rules.py` mengenal dua fungsi jujur baru; `peta_akses.py --kiriman`
  mengukur isi ulang ½ karung = 5 dokumen + jejak = **6 / 20** dan menuntut tiga kiriman terlarang ditolak di perangkat. Rincian: `docs/peta-hak-akses.md`
  §9; uji server `docs/uji-rules-v5.md`; salinan v4 = `firestore.rules.v4`.
- Layar (digabung ke cabang ini: `5971250` Stok · `b5d4dc0` Jual & panel · `e215c1c` K5 · `041b9c2` tambalan silang layar). **Stok › Wadah literan**
  `stok.js`: kartu "Aktivasi buku wadah — per wadah, owner memutuskan" (`wbDaftarAktivasi`; satu baris per wadah: status · isi tercatat · tabel sumber
  merek asal di wadah / di karung / buku / kurang · AKTIFKAN dua ketukan · TANDAI UNTUK DICOCOKKAN lewat pita `pita-tandai` (`tandaiMasuk` /
  `tandaiTulis` / `tandaiBatal`) · "Hitung fisik <merek> dulu" ke Cocokkan › Tumpukan gudang · "Catat barang masuk"; tombol lama "semua sekaligus"
  dicabut), kartu "Karung di belakang wadah … · buku sendiri per merek" (`wbKarungBelakangWadah`: buku · catatan · selisih → `samakanKarung` dengan
  merk = kunci buku), komposisi turunan, selisih, status cek hari ini. **Panel wadah** `wadah-panel.js` (Jual & Stok): tiga ketukan `wdMerkTiga` →
  `wdTakaranTiga` / `wdTutsTiga` → `wdIsiTiga`; kepala "Isi wadah = buku ±X kg" + komposisi + selisih; pita dua pintu `wdKeStok` / `wdTandaiBatal`;
  panel − / + tetap sebagai "Takaran lain" (`wdCatat` meneruskan opsi); wadah belum aktif = panel lama + "aktifkan di Stok › Wadah literan".
  **Jual › Literan** `jual.js`: chip wadah memuat baris komposisi (merek asal · jam · siapa) & awas selisih; tombol "Cek wadah · N/M hari ini" → lembar
  `cekWadah` (per wadah aktif: sesuai / lupa isi ulang / dikosongkan dua ketukan; "lupa" membuka chip dengan panel isi ulang). **Uang › Tutup hari**
  `uang.js`: kartu "Cek wadah" di antara Timbang cepat & Amankan laci — kartu, bukan langkah `LANGKAH_TUTUP` (belum semua dicek tidak menahan tutup
  hari); "lupa" sukses → tombol ke Stok › Wadah literan (`bukaStok` dari `app.js`); Timbang cepat menyaring kunci `petaBukuWadah`. Tambalan silang
  layar: panel Stok meneruskan akun; `susunSamakanKarung` untuk buku karung belakang membatasi sisa = yang lebih besar antara satu karung dan bukunya.
  Tombol yang tidak boleh untuk akun ini MATI dengan kalimat (`tombolMati` / `data-kal`), tiap blok bertransisi ber-`data-k`, tiga lebar lewat
  `stok.css` / `jual.css` / `uang.css`.
- Papan Kapur (`susunKapur`): baris buka karung berbuku, cek wadah, tanda KURANG; `kmTebak` mengenal `merkAsal`.
- Uji: `uji_wadah_satu_buku.py` (+ kontrol, CI); jangkar `uji_jual_baru`, `uji_stok_baru`, `uji_buku_ukuran`, `uji_wadah_stok_sendiri`,
  `uji_menu_baru` (14 tindakan), `uji_akses_baru` mengikuti teks baru.

## Putaran 39b — audit hulu → hilir, temuan pertama (30 Sep 2026, cabang `audit/39b-katalog-kasir`)

Dua "temuan lama" yang dicatat saat gerbang 39, ditelusuri dulu sebelum diubah (FAKTA dari cadangan 29 Sep & peramban, bukan dugaan):
- **BUG alat uji** — `uji_katalog_kasir.py` di cadangan toko: pemeriksaan "isi /baru/ = isi index.html" GAGAL sejak putaran 27/28 dan lolos di CI hanya karena
  runner tidak punya cadangan. Bedanya memang keputusan desain: 4 nama beras yang diarsipkan (27) hilang dari katalog HP kasir, dan 3 merek yang punya buku
  `<Merek> 25 kg` (28) bertukar kolom `karung25` / `karung50` / harga 25 kg antara induk & buku ukurannya. Kini dua pemeriksaan: (1) `susunIsiKatalogKasir()`
  /baru/ SEBELUM saringan = index.html persis; (2) `kkIsi()` = index.html MINUS nama arsip (jumlahnya = daftar arsip beras) MINUS kolom 25 kg merek yang
  punya buku ukuran (kolom yang boleh beda disebut per buku / induk) — kemasan, bahan literan, piutang sama, beda lain nol. Hasil: 41 lulus, 15 kontrol tanpa
  peramban berbunyi (3 kontrol peramban tetap di runner).
- **BUKAN BUG** — "halaman `?cadangan=` masih membuka pendengar Firestore": di tab peramban yang bersih, `/baru/?cadangan=…` hanya mencetak `cadangan dimuat`
  dan **nol** permintaan ke `googleapis` / `gstatic`; `app.js` memang tidak memanggil `fb.mulai` di mode itu. Galat "Missing or insufficient permissions" yang
  dulu terlihat berasal dari `index.html` sistem lama yang dimuat lebih dulu di tab yang sama (server pratinjau membuka akar repo), bukan dari /baru/.
  Pelajaran alat: bukti peramban diambil di tab baru, bukan tab yang riwayat konsolnya sudah terisi halaman lain.
- **Audit hulu → hilir (30 Sep 2026):** 8 pemeriksa (satu per ruas) + penyanggah per temuan + penyusun, baca saja di worktree; 56 temuan mentah → 53 lolos
  sanggahan → 47 sesudah kembar digabung: 31 BUG · 3 DATA · 11 KEPUTUSAN OWNER · 2 ALAT UJI. Daftar, bukti (berkas:baris), dampak (kg/bentuk), dan
  usulan cabang per temuan: `docs/audit-39b-temuan.md`. Pola tetap: laporan dulu, satu cabang per temuan, owner memilih urutannya.

## Putaran 39c — deretan karung = satu slot per wadah, karung habis dihapus, peringatan buka dari tumpukan (30 Sep 2026, cabang `wadah/39c-deretan-delapan`)

Permintaan owner 30 Sep (screenshot Stok › Wadah literan Mac & HP): deretan karung "cuma 8" (merek dari pemasok berganti-ganti — karung yang habis harus bisa
dihapus, yang dikembalikan ke tumpukan jadi gambar karung garis putus "?"), tata letak Mac disamakan dengan HP, dan isi ulang dari layar Jual memberi
peringatan kalau karung di belakangnya habis ("ambil dari tumpukan gudang?").
- **Satu slot per wadah** (`slotKarungWadah()`, `karungLepasDeretan()` di `jual-logika.js`; kartu "Deretan karung terbuka" di `stok.js`): W1..Wn masing-masing satu
  kartu — karung yang berdiri di belakangnya (merek asal, sisa, buku sendiri, HABIS bila kolam ≤ 0,5 kg) atau KOSONG: karung garis putus "?" beralasan
  (dikembalikan ke tumpukan / habis, dihapus / belum ada) + merek terakhir yang pernah berdiri di situ. Karung lepas · yatim · sisihan tampil di baris kecil
  sendiri, bukan di slot. `karungUntukWadah` kini PER MEREK: kolam yang sudah ditutup (karungIsi 0 bertanda `dikembalikan` / `selesai` / `pindahAwal`) tidak
  dihitung; yang terbaru di antara yang hidup = karungnya; tidak ada → slot kosong (bukan jatuh ke karung lama yang sudah dikembalikan).
- **Hapus karung habis** (`susunHapusKarungHabis`, aksi `drHapus`): kolam ≤ 0,5 kg → karungIsi 0 bertanda `selesai` (slot kosong, karung berikutnya dibuka dari
  tumpukan saat isi ulang — merek apa pun). Karung berbuku yang bukunya masih > 0,5 kg padahal kolamnya habis → ketukan kedua mencatat SUSUT sebesar bukunya
  (`penyesuaianStok` kunci buku itu, bagian `karung`, alasan "karung habis") — tidak diam. Masih berisi → ditolak (samakan / kembalikan). Papan Kapur menyebutnya.
- **Kembalikan karung BERBUKU** (celah 39 yang ketemu saat menulis uji): dulu `susunKembalikanKarung` menghapus catatan bukanya / menulis karungIsi 0 saja, jadi
  bukunya (kunci karung belakang) tetap terisi dan tumpukan merek asal tidak pulih. Kini: karungIsi 0 `dikembalikan` + pindah buku KB → merek asal sebesar sisa
  kolam (`kembaliTumpukan`), tumpukan merek asal naik persis sebesar itu.
- **Tata letak = HP**: `stok.css` ≥ 1100 px kotak wadah 4 sebaris (dua baris W1–W4 / W5–W8), deretan 4 slot sebaris di atasnya (slot Wn tepat di atas kotak Wn);
  jangkar `uji_tata_letak_ringkasan_stok.py` mengikuti.
- **Peringatan buka dari tumpukan** (`wadah-panel.js`, Jual & Stok): tiga ketukan / − + takar yang perlu membuka karung baru dari tumpukan (karung di belakang habis,
  kosong, kurang, atau merek lain) tidak menulis di ketukan pertama — pita menyebut berapa karung dibuka, tumpukan sebelum → sesudah, dan "beras di belakang
  berganti: <lama> → <baru>"; tombol jadi "YAKIN — buka n karung dari tumpukan & ISI ULANG" (draf berubah → yakin dicabut).
- **Karung di belakang dihabiskan dulu** (owner 30 Sep, screenshot panel − / +): sisa karung yang tidak cukup untuk yang diminta (1 kg lawan 1 takar 1,8 kg; buku karung
  belakang 25 kg lawan 36 kg) dituang SEADANYA sebesar sisanya — dokumen takar `kg` = sisanya, bertanda `seadanya` + `kgMinta`; kekurangannya TIDAK ditambal dari karung baru.
  Karung baru dari tumpukan baru ditanya (ketukan kedua) sesudah karungnya bersih 0. Berlaku di `hitungTakar` / `susunTakarWadah` (− / +, termasuk karung lama bernama
  merek yang masih bersisa) dan `wbSusunIsiUlangTiga` (tiga ketukan: pilihan merek & takaran dipertahankan sesudah tuang seadanya supaya ketukan berikutnya langsung
  bertanya karung baru; takaran kg dikurangi yang sudah dituang).
  **SBW-5 (8 Des 2026)**: di tiga ketukan (logika & panel `blokTiga`) seadanya dihitung DULU, lalu batas menggunung diperiksa dengan kg yang benar-benar dituang — wadah
  berisi + sisa karung di belakang < 1 karung tidak lagi ditolak "melebihi" karena dihitung 1 karung penuh.
- Uji: `uji_wadah_satu_buku.py` bagian 15–16 (12 pemeriksaan) + 6 kontrol + 3 pemeriksaan statis layar/CSS; skenario lama `uji_jual_baru` (P, O, R) & `uji_wadah_satu_buku` (§9)
  yang dulu mengunci "karung baru dibuka otomatis untuk menambal" ditulis ulang mengikuti aturan habiskan-dulu; `uji_stok_baru`, `uji_wadah_stok_sendiri` tidak berubah
  (deretanKarung lama tetap dipakai panel − / + di Jual).

## Audit 39b no. 1 — tutup hari lewat tengah malam menutup hari kemarin (30 Sep 2026, cabang `audit/39b-tutup-hari-tengah-malam`)

Temuan uang U-1 (`docs/audit-39b-temuan.md` no. 1): K5 menutup tanggal KALENDER, jadi tutup pukul 00.05 menutup hari baru (0 nota) — hari dagang
kemarin tetap "belum tutup", titik kas bertanggal hari baru, dan malam berikutnya selisih LEBIH palsu seukuran tunai sehari. 19 dari 31 malam sistem lama
ditutup lewat tengah malam; pagar sistem lama `tanggalTutupAktif` (perbaikan 21 Agu 2026, batas jam 12) tidak ikut ke /baru/.
- `inti/format.js` `tanggalTutupAktif(d)` + `JAM_BATAS_TUTUP = 12`: tutup SEBELUM jam 12 siang = menutup hari kemarin (satu aturan untuk semua).
- `tutup-hari-logika.js`: `hitungTutup` memakai `tanggalTutupAktif(kini)` (+ `lewatMalam`, `kalimatTanggal`); `susunTutup` membaca jam dari tanggal + jam
  tulis (`tdKiniDari(w)`, dulu `ugKiniDari` = tengah hari tanggalnya sehingga jam hilang). Dokumen tutupHari, amplop, MDR, pindah, dan titik kas bertanggal
  hari dagang yang ditutup.
- `uang.js`: K5 (draf, kertas, riwayat, cek wadah, teks WA) memakai `isoTutup()`; pita emas "Lewat tengah malam: yang ditutup hari …" di tiga lebar.
- `wadah-bernama-logika.js` `wbCekHari`: satu cek = satu hari dagang (cek yang ditulis sebelum jam 12 milik hari kemarin); `jual.js` tombol & lembar Cek wadah
  memakai `tanggalTutupAktif`.
- Uji: `uji_uang_baru.py` K5 kini berjam 20.00 (jam kotak pasir 10.00 = sebelum jam 12) + 4 pemeriksaan (00.05 & 11.59 → kemarin, 12.00/12.01 → hari ini,
  dokumen & titik kas bertanggal kemarin) + 2 kontrol; `uji_wadah_satu_buku.py` cek 21 Sep 10.00 = hari dagang 20 Sep, +1 kontrol, +2 pemeriksaan statis.

## Audit 39b no. 2 — kedatangan bon yang sudah dibayar dikunci; satu ejaan per pemasok (30 Sep 2026, cabang `audit/39b-koreksi-kedatangan-berbayar`)

Temuan hulu H2+H3: pembayaran bon pemasok menempel ke bonnya lewat `bonId` (= id kedatangan) + nama pemasok PERSIS. Mesin utang pemasok (beku)
mengalirkan pembayaran yang bonnya hilang/berganti ke bon tertua (live) dan membuangnya (per tanggal). Koreksi cara bayar ke tunai, ganti nama
pemasok, tanggal datang sesudah tanggal bayar, nilai di bawah yang dibayar, atau hapus kedatangan → bon LAIN tampak lunas tanpa uang, layar Bon
dan Neraca berselisih, kas keluar terhitung dua kali. Ejaan beda ("roda mas") memecah pemasok di mesin.
- `stok-catat-logika.js` `ckBayarBon(batch)`: uang yang DITUJUKAN ke bon ini = Σ pembayaran bertunjuk (bonId + nama pemasok persis), paling banyak
  nilai bon. Aliran tanpa tujuan (pembayaran lama tanpa bonId, kelebihan bayar yang terserap) TIDAK mengunci — aturan FIFO mesin memang
  memindahkannya, dan kedatangan salah catat yang menyerap kelebihan bayar tetap bisa dihapus (`dibayarMesin` = pembanding dari
  `hitungUtangPemasok`). `susunSimpanMasuk` (juga jalur koreksi HPP) menolak koreksi bon yang sudah dibayar bila jadi tunai / pemasok lain /
  tanggal datang diubah (maju maupun mundur — bonTanggal di dokumen bayar & neraca per tanggal ikut bergeser) / nilai beras di bawah yang
  dibayar; `susunHapusKedatangan` menolak hapusnya. Harga/jumlah dengan nilai ≥ yang dibayar tetap boleh. `stok-hpp-logika.js` `nilaiKoreksi`
  menolak LEBIH DULU (kartu, pratinjau, koreksi massal) dengan nama berasnya; beberapa nama yang kedatangan sasarannya sama dinilai BERSAMA.
  Bon yang terbayar lewat aliran saja (dibayarMesin > 0, tanpa pembayaran bertunjuk) tetap bisa dihapus, tetapi tanggalnya terkunci.
  Nilai pembanding = bon yang AKAN TERTULIS (baris karung saja; baris bal lama ikut terbuang saat dikoreksi = temuan no. 30, cabangnya sendiri) —
  bon berbayar berbaris bal karena itu ditolak koreksinya sampai no. 30 dibangun (uangnya terlindung).
- `ckEjaanPemasok`: nama yang sama kecuali huruf/spasi ditulis dengan ejaan yang sudah dipakai (kedatangan terbaru, lalu pembayaran/bon lama);
  kedatangan yang sedang dikoreksi tidak memaksa ejaan lamanya sendiri. Kabar menyebut ejaan yang dipakai.
- `stok.js` lembar koreksi: pita "Bon ini sudah dibayar …" menyebut apa saja yang terkunci.
- Uji: `uji_stok_baru.py` +13 pemeriksaan (pemasok uji tersendiri, pembayaran bertunjuk, umpan pemasok lain, FIFO, bon lunas penuh, kelebihan
  bayar yang terserap, koreksi HPP dini & massal dua nama, kedatangan berbaris bal), asap data toko (tiap bon kedatangan: yang dibayar terkunci — bon di bulan terkunci periode dihitung
  terpisah —, yang belum tetap bebas, Σ sisa = mesin, bertunjuk = mesin, ejaan tidak tergeser), +13 kontrol. Tinjauan independen 30 Sep
  (peninjau + penyanggah): 6 temuan lolos lalu 3 lagi dari verifikasi tambalannya — semuanya ditambal di cabang ini.
- Belum dibangun (catatan pemetaan 30 Sep): pembetulan / pemindahan pembayaran bon di sistem baru (urung hanya 90 detik), jejak bonId saat tutup
  buku & batal tutup buku, dan baris bal yang ikut terbuang saat kedatangan berbaris bal dikoreksi (temuan no. 30: pratinjau, pita, kartu Jumlah,
  dan pembagian bongkar di riwayatModal harus berubah BERSAMA penahanan baris bal).

## Audit 39b no. 4 — sisa piutang negatif berbunyi; pembayaran bon di HP kasir tahan muat ulang (30 Sep 2026, cabang `audit/39b-piutang-negatif-berbunyi`)

Temuan PP-3: mesin beku `hitungPiutang` menghitung sisa = kredit + saldoAwal − bayar − dihapus dan BOLEH negatif (pembayaran melebihi sisa).
Semua pembaca menyaring sisa > 0 atau menjepit 0: nama bercap "lunas", hilang dari papan/katalog/Perlu perhatian, neraca turun hanya sebesar
sisa (kekayaan naik palsu), tutup buku melenyapkannya (saldo pembuka hanya sisa > 0). Sumber utamanya `kasir.html`: sisa sesudah membayar hanya
dikurangi di memori — muat ulang / katalog disegarkan = sisa lama kembali, bon yang sama bisa dibayar penuh lagi. Mesin TIDAK diubah.
- `inti/format.js`: SATU aturan untuk semua pembaca (berkas ini ikut di semua bundel uji) — `LEBIH_AMBANG` (−0,5 = tekor pemasok),
  `kalimatLebih` ("kelebihan bayar Rp X — uang pelanggan dipegang toko"), `lebihBayarDari(hitungPiutang(…))`. Kata sama dengan sisi
  pemasok/owner; "titipan" sudah berarti lain (titipan tablet, urusan titipan) — jangan dipakai.
- Pelanggan: status `lebih` (cap "kelebihan bayar" / "hapus buku terbayar") di `semuaBon`; tab Bon memajang pita + nama yang bisa diketuk (angka "sisa semuanya" TIDAK
  berubah); kepala lembar jujur + penjelasan (tidak bisa dibayar/dihapus lagi; nota Kredit berikutnya memakai kelebihannya lebih dulu; uang
  yang dikembalikan tunai belum punya catatan); bayar/hapus bon ditolak lebih dulu dengan kalimat benar; kartu orang (`lebih`), ringkasan
  kartu, pratinjau gabung nama memakai sisa BERTANDA (dulu kelebihan dijepit 0 → bon gabungan terlalu besar).
- Beranda Perlu perhatian, Menu (laci Pelanggan, jawaban piutang & kaya), Neraca (kalimat ikut `catatan` → semua kertas; layar: pita tersendiri,
  tetap tampil walau neraca ditolak karena stok minus; BUKAN `tolak`; objek `neracaPada` TETAP berbentuk sama dengan main — ASAP GLOBAL
  membandingkannya byte-sama; kalimat & daftarnya dari `lebihNeraca`, catatan layar dari `catatanLayarNeraca`), Kartu Piutang ("Kelebihan bayar" bukan "Sisa bon"), struk nota BON
  ("Kelebihan bayar <nama>" bukan "Sisa bon Rp0"), Jual (daftar nama, info Kredit), Tutup Buku (peringatan: kelebihan bayar TIDAK menyeberang
  tahun). Uji laporan menutup: kekayaan naik tepat sebesar kelebihan bayar yang disebut.
- `kasir.html` (v28): buku kecil `kasir_bayar_bon_v1` — tiap pembayaran bon tetap dikurangkan selama masih di antrean; sesudah sampai server
  selama katalog yang dipegang ditulis SEBELUM pembayaran diterima server (dua-duanya waktu server: `updateTime` GET katalog & jawaban PATCH);
  katalog yang ditulis sesudahnya → berhenti begitu sisa nama itu berubah / namanya hilang. Ditolak server = tidak dikurangkan. Pembersih 30 hari.
  Pilih nama dari daftar yang TERLIHAT (dulu nomor urut: katalog berganti tiap 2 menit → bisa jatuh ke orang lain); sisa dibaca ulang saat
  SIMPAN; lembar menyebut "daftar sisa dari sistem per jam" (tanpa ambang). Bentuk katalog TIDAK diubah (keputusan owner 27 Sep "bentuk tetap").
  Sisa celah (jarang): katalog yang ditulis beberapa detik sesudah pembayaran dari data yang belum memuatnya DAN sisa nama itu berubah karena
  catatan lain → pengurangan berhenti terlalu cepat. Jalan persisnya (katalog menyebut id pembayaran yang sudah dihitung) — DISETUJUI owner 30 Sep,
  dibangun di "Audit 39b · cara persis" (kasir v30).
- Versi kasir naik ke `kasir-v28` (sw-kasir.js, kedua berkas kasir, `KK_VERSI_KASIR_TERBARU`). `KK_VERSI_AMBIL_SENDIRI = 'kasir-v27'`: HP v27
  sudah mengambil katalog sendiri → Beranda cukup menyebut "versi kasir-v28 terpasang saat dibuka ulang" dan pemeriksaan katalog lamanya TETAP jalan.
- Uji: `uji_pelanggan_baru.py` +9 (dokumen bayar melebihi sisa DISUNTIK langsung, ambang −0,3 = lunas) + asap data toko (jumlah nama kelebihan
  bayar = sisa negatif mesin = tab Bon), `uji_ringkasan_baru.py` +2, `uji_menu_baru.py` +3, `uji_laporan_baru.py` +6, `uji_jual_baru.py` +3,
  `uji_katalog_kasir.py` +24 jsc (fungsi asli dipotong dari kasir.html: muat ulang, lunas lalu bayar lagi, waktu server, katalog berubah karena
  catatan lain, ditolak, pilih menurut nama, pagar, pembersih) + 2 statis + Beranda v27, `uji_antrean_kasir.py` +4 peramban (layar & klik
  sungguhan, muat ulang di Chrome yang sama). Kontrol baru: pelanggan 7, ringkasan 1, menu 2, laporan 4, jual 3, katalog kasir 13.
- Tinjauan independen 30 Sep (2 peninjau + penyanggah per temuan): 11 diajukan, 10 lolos, semua ditambal di cabang ini —
  B1 sisa di bawah nol DIPECAH (`pecahLebih`): `uang` = bayar melebihi semua bon (uang pelanggan; hanya ini yang menaikkan kekayaan & dicetak di
  struk) vs `hapus` = hapus buku yang ternyata dibayar juga (hapus bukunya yang perlu dibalik; jangan dikembalikan) — kalimat, cap, baris Perlu
  perhatian, Menu, Neraca, Kartu Piutang, Jual, Tutup Buku mengikuti; B2 Kartu Piutang: sisa di bawah nol di ATAS pilihan; B3 Menu Orang › Pembeli
  & cari nama menyebutnya; B4 tanpa titik kas kalimat neraca/"kaya" menyebut akibatnya nanti; B5 struk nota Kredit yang lahir sesudah kelebihan
  bayar: "BON — dibayar dari kelebihan bayar" + "Dari kelebihan bayar" (TOTAL menutup), nota lama tetap "belum dibayar"; B6 berita acara tutup
  buku memuat peringatannya; K1 pembayaran yang SUDAH pernah dikirim tidak lagi dijadikan pembanding selagi di antrean (jawaban PATCH bisa
  hilang padahal tersimpan) + waktu server = `createTime`; K2 katalog tanpa waktu server (kasir darurat menulis kunci bersama — kini ikut
  menyimpannya) tetap dikurangkan tapi bukan pembanding; K3 ditolak dibuang di `pindahKeDitolak`, arsip ditolak ikut dibaca; K5 LABEL_VERSI
  'versi 39b'. Gugur: K4 (penyimpanan penuh — `catatBayarBon` gagal diam; uangnya tetap tercatat, dampaknya kembali ke perilaku lama).

## Rapi isi ulang wadah (30 Sep 2026 malam, cabang `rapi/isi-ulang-sederhana`, di atas perbaikan `perbaikan/impor-takar-wadah`)

Owner 30 Sep: "tidak bisa klik ISI ULANG · CATAT 3 TAKAR … terlalu banyak tombol & tampilan … buat simple, jangan nambah pekerjaan". Penyebab tombol
diam: `jual-logika.js` memanggil `denganCacheSementara` tanpa impor (ditambal di `perbaikan/impor-takar-wadah` + `alat-uji/periksa_impor.py` di CI).
Rapi di sini TIDAK mengubah hitungan apa pun — hanya tampilan:
- `inti/dom.js` `delegasi`: penangan yang jatuh (galat / janji ditolak) mengirim peristiwa `galat-aksi`; `app.js` menampilkan pita merah di `#kabarNav`
  yang bertahan sampai diketuk ("Tombol tadi GAGAL dijalankan … periksa dulu apakah catatannya sudah masuk"). Tidak ada lagi tombol yang diam.
- `wadah-panel.js`: wadah aktif menampilkan SATU cara isi ulang sekaligus — "Karung / ½ / kg" (tiga ketukan, bawaan) atau "Serok takar · bisa campur"
  (− / + takar); pilihan terakhir diingat per perangkat (`miqbal_isi_ulang_cara_v1`). "Beras apa yang dituang" menampilkan karung di belakang dulu,
  tumpukan gudang terlipat di satu tombol "karung lain dari gudang". Kabar ketukan panel tampil tepat di bawah tombolnya (`kabarW`), kabar layar di
  atas tetap.
- `stok.js` rincian wadah: panel isi ulang paling atas; ganti nama, karung di belakang, buku per merek, karung sisihan terlipat di satu tombol
  (diingat per perangkat, `miqbal_rincian_wadah_lain_v1`); selisih catatan karung belakang tetap disebut satu baris di luar lipatan.

## Audit 39b no. 3 — uang QRIS selain penjualan ikut tutup hari; bayar bon di HP kasir memilih caranya sendiri (30 Sep 2026, cabang `audit/39b-bon-qris-tutup-hari`)

Temuan PP-2: mesin (pembantu `daftarGerakanKas`, `kantongBayar`) memasukkan pembayaran bon dan kasbon kembali lewat QRIS ke REKENING, tetapi tutup
hari (K5) hanya menghitung penjualan QRIS: rekap tidak memuatnya, langkah rekening menolak angka bank yang jujur ("lebih besar dari penjualan QRIS"),
potongan QRIS (MDR)-nya tidak pernah jadi biaya → titik kas rekening & laba lebih besar sebesar potongan itu. Di `kasir.html` cara bayar bon
MEWARISI tombol nota (`bayarAktif`) diam-diam: nota terakhir QRIS → uang bon yang diterima tunai tercatat QRIS. Laten: cadangan 29 Sep belum
memuat satu pun bayar bon QRIS. Mesin TIDAK diubah.
- `tutup-hari-logika.js` `ringkasHari`: "uang QRIS hari ini" = penjualan + bayar bon + kasbon kembali lewat QRIS (persis gerakan rekening mesin);
  kolom baru `qrisJual`, `qrisBon`, `qrisKasbon`; OMZET tetap penjualan saja (`tunai + qrisJual + kredit`); "bon dibayar tunai" tetap tanpa QRIS.
  Potongan dihitung PER TRANSAKSI (`trxId`/`grupNota` — satu pindai satu potongan; dulu per baris barang, nota banyak barang di atas batas bisa
  lolos tanpa potongan). Tiap baris QRIS membawa `jenis` & `ket` ("bayar bon <nama>", "kasbon kembali <nama>").
- Langkah rekening menerima angka bank sampai seluruh uang QRIS; penolakan menyebut rinciannya (penjualan + bayar bon + kasbon kembali).
  Rekap: baris "QRIS" = penjualan (bagian omzet), baris "Bon dibayar QRIS" / "Kasbon kembali QRIS" muncul hanya bila ada. Dokumen potongan tetap
  SATU (`mdr-<tanggal>`), keterangannya menyebut jumlah nota + bayar bon + kasbon kembali. Layar: baris QRIS menyebut asalnya.
- Pelanggan: kalimat pratinjau & sesudah bayar bon QRIS menyebut potongannya dicatat saat tutup hari.
- `kasir.html` (v29, 'versi 39b-3'): lembar utang punya tombol TUNAI/QRIS sendiri (`caraUtangAktif`, `pilihCaraUtang`), kembali ke TUNAI tiap kali
  nama dipilih; selain QRIS dibakukan Tunai (bayar bon tidak pernah Kredit). Versi kasir serentak v29; `KK_VERSI_AMBIL_SENDIRI` tetap v27.
- Uji: `uji_uang_baru.py` +13 (K5b: dua baris satu transaksi, bayar bon QRIS di atas batas + tunai, kasbon kembali QRIS; identitas "uang QRIS =
  gerakan rekening mesin"; angka bank diterima; rekap; satu dokumen potongan; titik kas · K5c: nota HP kasir ber-`grupNota` dengan baris Potongan
  harga minus, satu baris nota yang dirapikan) + asap data toko (per tanggal: uang QRIS tutup hari = gerakan rekening mesin + baris QRIS minus;
  asap kini juga membaca `_privat/`, cadangan terbaru menurut tanggal + akhiran unduhan), `uji_kendali_biaya.py` +1, `uji_katalog_kasir.py` +4 jsc
  (fungsi asli: nota QRIS → bon Tunai, ketuk QRIS, reset tiap nama, Kredit dibakukan) + 1 statis, `uji_antrean_kasir.py` +1 peramban (nota QRIS →
  tombol TUNAI menyala, masuk server Tunai), `uji_pelanggan_baru.py` +2. Kontrol baru: uang 10, kendali biaya 1, katalog kasir 5, antrean kasir 1, pelanggan 2.
- Tinjauan independen 30 Sep (2 peninjau + penyanggah per temuan): 11 diajukan, 10 lolos. Ditambal di cabang ini: T1 Kendali biaya "Potongan QRIS
  dari uang QRIS" — penyebut ikut bayar bon + kasbon kembali QRIS (dokumen potongan kini memuat potongannya; dulu rasio menggelembung); T5 baris hasil
  rapikan/rincian ikut transaksi nota ASALNYA (rantai `koreksiDari`, seperti `rtRantaiNota` mesin) — dulu satu pindai terpecah dua kelompok; T6 kalimat
  bayar bon (Pelanggan) bersyarat: hari yang SUDAH ditutup → "uang ini (dan potongan QRIS-nya) baru ikut hitungan kas kalau tutup hari diulang"
  (`kalimatBayarTutup`); T4/K2 komentar & asap jujur soal baris minus; T8 uji jalur `grupNota`; K1 pilihan cadangan asap; K3 DOM palsu = markup.
  Gugur: T7 (label "Dibayar pembeli lewat QRIS").
- Temuan samping (BELUM dibetulkan, dilaporkan ke owner): (A) baris rincian `rumusLaci` memakai aturan tempat uang yang beda dengan
  `saldoKantong`; (C, dibetulkan penjelasannya oleh tinjauan T2) tukar yang dibayar QRIS: baris pengganti ditulis HARGA PENUH ber-QRIS, kredit barang
  kembali jadi uang keluar LACI (retur `nominalRefund`) → uang QRIS tutup hari kebesaran sebesar kreditnya → potongan palsu sebesar itu bila angka bank
  dicocokkan; (D, T3) "Kirim WA"/"Cetak" untuk hari yang SUDAH ditutup sesudah layar dibuka ulang menyusun rekap dari draf kosong ("Laci dihitung:
  belum", langkah "tidak dikerjakan") — sudah ada sebelum cabang ini [DIBETULKAN paket A 2 Des 2026, UK-12: rekap disusun dari dokumen tersimpan
  `tdHitungDariDok` (tutup-hari-logika), Kirim WA & Cetak memakai teks yang sama; belum ditutup = kabar, WA/cetak tidak dibuka]; (E, T4) baris Potongan harga HP kasir (`hargaTotal` minus) dibuang mesin beku dari
  kas → laci/rekening mesin = harga KOTOR: nota tunai berpotongan tampil "kurang" di laci, nota QRIS berpotongan membuat rekening sistem lebih besar
  dari bank (usul: kasir.html membagi potongan ke baris barang seperti Jual `/baru/`); (F, T6) catatan uang yang dicatat SESUDAH tutup hari di tanggal
  yang sama baru ikut kas bila tutup hari diulang sebelum jam 12 esoknya — sesudah itu tidak pernah (tertelan jadi selisih laci esok hari).

## Audit 39b no. 15 — Kartu Gudang: buku wadah & karung belakang ikut umur cocokkan (1 Okt 2026, cabang `audit/39b-kartu-gudang-buku-khusus`)

Temuan G: kartu keempat Gudang ("kapan terakhir dicocokkan") hanya membaca penyesuaian stok dan MELEWATI semua yang bagiannya 'wadah' (putaran 27:
cocokkan wadah cuma menghitung bagian merek itu di kotak, tumpukannya belum). Akibatnya buku KHUSUS — buku wadah, karung di belakang, karung sisihan —
yang justru dihitung UTUH oleh cocokkan wadah tidak pernah "dicocokkan": sesudah aktivasi 8 wadah ada 16 baris awas permanen. Cocokkan yang PAS juga
tidak menulis penyesuaian sama sekali. `stok-logika.js` `jwbCocok` (sisi baca saja):
- penyesuaian bagian 'wadah' atas buku khusus (`petaBukuWadah`) menyegarkan umurnya; atas merek biasa tetap tidak (aturan putaran 27);
- titik samakan isi (`wadahLiteran` tipe isi + `stokWadah`) & isi karung terbuka (tipe karungIsi atas buku khusus) bertanda `dariCocok` = hitungan fisik.
- Uji: `uji_wadah_satu_buku.py` +4 (sebelum, pas, bagian wadah buku khusus vs merek biasa, isi ulang biasa tidak dihitung). Kontrol baru 3.
- Tinjauan no. 15 menemukan kartu bisa padam padahal bukunya belum benar (cocokkan membanding catatan, bukan buku; karung kedua & karung
  sisihan tidak punya pintu hitung; buku wadah 0 membuang hitungan). Akarnya di cocokkan wadah = no. 5, ditambal di cabang yang sama (bagian berikut).

## Audit 39b no. 5 — Cocokkan › Wadah literan menghitung BUKU, semua karung berbuku punya baris (1 Okt 2026, cabang `audit/39b-kartu-gudang-buku-khusus`)

Temuan: karung di belakang wadah aktif punya buku sendiri (putaran 39), tetapi cocokkan wadah membandingnya dengan CATATAN kolam. Sesudah karung
"disamakan" (catatan diset, buku tidak), hitungan yang pas tidak pernah membetulkan bukunya — berputar. Satu wadah cuma satu karung yang bisa dihitung;
karung kedua dst., karung sisihan, dan kemasan adukan yang dibuka lepas tidak punya pintu hitung sama sekali. Buku wadah 0 / minus membuang hitungan isi.
- `stok-catat-logika.js` `barangCocok('wadah')`: karung terdepan yang berbuku sendiri → tercatat = buku di tempat itu (`ckBukuKarungDi`: buku − catatan
  kunci yang sama di tempat lain), catatannya disebut bila beda. Baris baru `karungKhusus|<kunci>|#|<tempat>` (`ckKarungKhusus`) untuk tiap karung berbuku
  di luar slot wadah (karung belakang kedua dst., karung sisihan, adukan lepas) bila buku ≠ 0 atau catatannya masih berisi — satu isian kg.
  Simpan: penyesuaian atas buku itu (bagian 'wadah', `wadah` = tempatnya) + catatan `karungIsi` bertanda `dariCocok` di tempat yang sama.
- Karung kedua dst. yang ditimbang / disamakan bertanda `diamSlot`: `karungUntukWadah` memakai catatan sebelumnya untuk urutan, jadi karung terdepan
  wadah itu tidak pindah (dulu menimbang karung kedua menjadikannya karung terdepan).
- `wbKomposisiBaru`: wadah berbuku sendiri dengan buku ≤ 0 → selisih tetap jatuh ke buku wadah (dulu alokasi kosong: "tidak ada buku yang berubah").
- Kembalikan karung berbuku memindah balik BUKU-nya (dulu sisa catatan — selisihnya tertinggal di buku karung yang sudah tidak ada); buku minus dipindah
  dari merek asal supaya 0. Hapus karung habis: buku minus dicatat LEBIH (ketukan kedua), sisa kecil ≤ 0,5 kg ikut dicatat tanpa ketukan kedua.
- Layar: baris karung menyebut merek asal (bukan kunci buku), "tercatat = bukunya", tombol simpan menyebut wadah + karung; hitungan karung wadah ikut
  dibersihkan dari draf sesudah simpan (dulu tertinggal dan tampil "cocok ✓").
- Kemasan adukan yang dibuka di belakang wadah BELUM aktif (tinjauan G5): tercatat karungnya = buku − bagiannya yang sudah dituang ke wadah itu; umurnya
  di kartu Gudang = yang paling lama di antara karungnya dan wadah-wadah pemegangnya (`stok-logika.js` `jwbCocok`).
- Uji: `uji_wadah_satu_buku.py` +8 (terdepan = buku, karung kedua + diamSlot + kartu Gudang, samakan kedua diamSlot, karung sisihan lepas, buku wadah 0,
  kembalikan = buku, hapus buku minus / sisa kecil, adukan di wadah belum aktif) + 1 statis layar; kontrol baru 10. Tinjauan independen no. 15
  (12 diajukan, 8 lolos) — semua yang lolos ditambal di sini. Di Browser pane atas salinan cadangan (8 wadah aktif) muncul dua
  karung kedua yang dulu tidak bisa dihitung, ditambah karung sisihan sesudah sisihkan 10 kg (SIMULASI).
- Tinjauan independen no. 5 (6 diajukan): H1 TINGGI — komentar `//` di tengah baris menelan `const al` di tombol simpan Cocokkan (ReferenceError sesudah
  dokumen tertulis); ditambal + pemeriksa CI baru `alat-uji/periksa_komentar.py` (komentar di tengah baris yang diikuti kode). H2 satu buku terbuka di dua
  tempat yang dihitung sekaligus: selisih buku−catatan dipotong sekali. H3 kolam yang sudah ditutup (dikembalikan / dihapus) tidak dapat baris; sisa
  bukunya di baris lepas (`kolamDitutup`). H5 baris karung memakai batas selisih % (bukan jatah susut wajar wadah per hari). H6 kalimat konfirmasi
  kembalikan menyebut buku yang dipindah. H4 (adukan di wadah BELUM aktif yang isinya tidak mengenal adukan → tercatat karung kelebihan) dicatat saja:
  hanya terjadi di wadah belum aktif. Uji +5, kontrol +4.
  Peninjau kedua (S1–S8): S1/S3/S4 = H1/H3/H2. S5 samakan karung kedua berbuku APA PUN (juga adukan) bertanda diamSlot. S6 umur buku adukan hanya dari
  timbang karungnya (bukan penyesuaian isi wadah yang kebagian adukan); titik ganti nama bukan hitungan. S7 hitungan minus ditolak, "cocok persis" tidak
  ditawarkan untuk buku minus. S8 (lama, akan kena saat owner mengaktifkan wadah): aktivasi menulis karung yang TADINYA terdepan paling akhir — dulu
  terdepan berganti menurut abjad. S2 (uji tak menjalankan tombol layar) dijawab `periksa_komentar.py` + bukti Browser pane. Uji +4, kontrol +4.
- Belum: karung bertanda `diamSlot` cuma dari cocokkan & samakan; jalur lain yang menulis `karungIsi` bertempat (isi ulang, cek) tetap memakai urutan
  lama. Susut wajar karung kedua memakai batas wadah yang sama (per hari sejak catatannya).

## Audit 39b · cara persis — katalog menyebut pembayaran bon yang sudah dihitung (30 Sep 2026, cabang `audit/39b-katalog-bayar-bon-persis`)

Keputusan owner 30 Sep ("cara persis") atas celah sisa no. 4: buku kecil `kasir_bayar_bon_v1` di HP kasir menebak kapan katalog sudah menghitung
pembayarannya (waktu server + sisa nama berubah) — tebakan meleset bila sisa nama itu berubah karena catatan lain (berhenti terlalu cepat) atau
kebetulan kembali sama (dikurangi dua kali). Mesin TIDAK diubah.
- `data/katalog-kasir.js`: dua kunci terakhir dokumen — `bayarBonTerhitung` (`kkBayarTerhitung`) = id SEMUA piutangMutasi tipe bayar yang dihitung
  `hitungPiutang()` (bernama, persis saringannya), TANPA jendela hari, diurutkan; `bayarBonSejak` (`kkBayarSejak`) = 1 Januari sesudah tahun terakhir
  yang ditutup (saldo pembuka piutang bertanda tutupBuku + tahunDari; '' bila belum pernah). Isinya murni dari DATA — tidak bergantung jam perangkat
  penerbit (dua perangkat owner menyusun katalog yang sama). Ikut di `kkIsi`, `kkDokumen`, `kkKanon`. Empat bagian lain tetap byte-sama index.html.
  Rules `ringkasanKasir` tidak membatasi kolom (tanpa ubah rules). Ukuran: ±600 id/tahun (±12 KB), tutup buku mengosongkannya lagi.
- `kasir.html` (v30, 'versi 39b-4p'): katalog BERDAFTAR → id tercantum = sudah dihitung → catatan dibuang; sudah sampai server & bertanggal (buku
  kecil kini menyimpan `tanggal`, catatan lama: dari `dibuat`) sebelum `bayarBonSejak` = terserap saldo pembuka tutup buku → dibuang; selain itu tetap
  dikurangkan. Katalog tanpa daftar (penerbit lama / salinan kasir darurat lama) → tebakan waktu server no. 4 tetap. Versi kasir serentak v30.
- Tinjauan independen 30 Sep (2 peninjau + penyanggah): 7 diajukan, 6 lolos, semua ditambal di cabang ini — P1/K1 tutup buku mengarsipkan dokumen
  bayar (id hilang dari daftar, pembayaran sudah terserap saldo pembuka → HP mengurangi dua kali) → `bayarBonSejak`; P2/K2 jendela 45 hari memakai
  tanggal dari jam HP & jam penerbit → jendela dicabut; P3/K3 isi katalog bergantung tanggal perangkat penerbit → isi murni dari data (uji: jam
  penerbit dimajukan 400 hari → katalog sama). Gugur: K4 (bentuk id pecahan — kini tetap diuji).
- Uji: `uji_katalog_kasir.py` +6 /baru/ (tanpa jendela, id pecahan, tanpa nama, hapus buku, saldo awal, jam penerbit, tanda awal buku, pembanding) +
  9 jsc kasir (S18: sisa berubah karena bon lain, sisa kebetulan sama, masih di antrean, tanpa daftar · S19: tanggal di buku kecil, awal buku sebelum
  & sesudah sampai server, catatan lama tanpa tanggal), `uji_antrean_kasir.py` +2 peramban (layar & klik sungguhan); `uji_arsip_produk.py` &
  `uji_wadah_stok_sendiri.py` membandingkan katalog tanpa dua kunci baru. Kontrol baru: katalog kasir 11, antrean kasir 1.

## Audit 39b no. 6 — ganti nama wadah aktif memindah buku karung di belakang (1 Okt 2026, cabang `audit/39b-ganti-nama-karung-belakang`)

Temuan G: `wbSusunGantiNama` memindah buku wadah & karung sisihan ke nama baru, tetapi buku "Karung belakang <lama> · merek" (putaran 39) tertinggal
yatim → karung di belakang nama baru terbaca kosong dan isi ulang berikutnya membuka karung BARU dari tumpukan gudang (tumpukan turun tanpa karung
diambil, dua buku untuk satu karung fisik). Tambalan: tiap buku karung belakang → lahir "Karung belakang <baru> · merek" + pindah buku (modal ikut);
kolam catatannya pindah bernama kunci baru di belakang wadah baru, kolam lama dinolkan; karung yang berdiri ditulis terakhir supaya tetap berdiri;
buku karung belakang MINUS → ganti nama ditolak (samakan dulu). Uji `uji_wadah_satu_buku.py` +3 (pindah & tumpukan/nilai tetap, isi ulang tidak
membuka karung baru, minus ditolak). Kontrol baru 2.
- Tambahan 1 Okt: kolam lama dinolkan DI TEMPATNYA (di belakang nama lama; dulu ditulis lepas → 4 karung hantu "dulu di belakang wadah <lama>" di
  deretan & cocokkan). Titik samakan nama baru membawa komposisi turunan (`wbKomposisiTurunanKg`) — dulu nama baru "belum ada isi ulang tercatat".
  Uji +2, kontrol +2.

## Audit 39b no. 16 — cocokkan wadah aktif tidak memutus komposisi turunan (1 Okt 2026, cabang `audit/39b-ganti-nama-karung-belakang`)

Temuan: komposisi isi wadah aktif (merek asal, "Kumala 3 : NG 2") diturunkan dari riwayat isi ulang sejak titik samakan terakhir. Cocokkan wadah
menulis titik samakan baru TANPA komposisi → chip Jual, kartu Stok, panel wadah tampil "belum ada isi ulang tercatat", lalu 100 % merek isi ulang
berikutnya. Buku tidak tersentuh. Tambalan: `ccSimpanWadah` (wadah berbuku sendiri) membawa `komposisi` = komposisi turunan sekarang disebar ke
hitungan (Σ persis). Uji `uji_wadah_satu_buku.py` +1 (banding sama sesudah cocokkan; isi ulang NG sesudahnya menambah bagian NG, tidak jadi 100 %),
kontrol +1.

## Audit 39b no. 7 — takar dari karung sisihan / kemasan adukan yang kosong tidak membuka "karung otomatis" (1 Okt 2026, cabang `audit/39b-takar-buku-khusus`)

Temuan: panel − / + takar (`jual-logika.js` `hitungTakar` → `susunTakarWadah`) membuka karung baru "otomatis" bila karung sumbernya kurang. Untuk karung
berbuku sendiri yang BUKAN karung belakang — karung sisihan wadah, kemasan adukan yang dibuka — tidak ada tumpukan di belakangnya: karung hantu itu
ditulis tanpa buku, takarnya lalu memindah buku khusus jadi minus (adukan: stok kemasan tetap, jadi lebih 1 unit). Belum pernah terjadi di data.
Tambalan: sumber berjenis karung sisihan / adukan tidak pernah dibuka otomatis; kosong / belum ditandai → `habisKhusus` dan catat DITOLAK dengan
kalimat (adukan: buka satu kemasan lagi dulu). Masih berisi tapi kurang → seadanya (39c) seperti biasa. Panel menyebut "KOSONG". Uji
`uji_wadah_satu_buku.py` +1 (+1 statis layar), kontrol +1.

## Audit 39b no. 26 — deretan panel − / + sepakat dengan 8 slot Stok (1 Okt 2026, cabang `audit/39b-deretan-jual-sepakat`)

Temuan: sesudah 39c, layar Stok menggambar deretan sebagai satu slot per wadah (kosong = "?"), tetapi panel isi ulang − / + (Jual & rincian wadah)
masih memakai `deretanKarung()` mentah: slot KOSONG tampil sebagai karung "±0 kg" bernama wadahnya (nama kelas), dan ketukannya menyiapkan buka karung
atas nama itu (dijaga ketukan kedua). Tambalan: `wadah-panel.js` menyaring slot yang tidak tercatat (`!k.no || k.dicatat`) — deretan panel = slot berisi
+ karung lepas, sama dengan Stok. Uji `uji_wadah_satu_buku.py` +1 (+1 statis layar).

## Audit 39b no. 14 — tanda "jual dulu, tandai untuk dicocokkan" tidak dihitung ganda (1 Okt 2026, cabang `audit/39b-selisih-tembus-ganda`)

Temuan (J3 + J4): (J3) dua baris keranjang dari satu buku sama-sama melampaui — tiap baris dibanding buku dikurangi baris LAIN, jadi kekurangan
50 kg ditagih 50 + 50. (J4) literan dari wadah BELUM aktif yang campuran dipecah ke merek asal; tanda & `selisihKg` penuh disalin ke tiap merek asal —
pita Jual & kartu Gudang menagih merek yang bukunya tidak kurang. Buku & uang tidak terpengaruh (tanda saja).
- `jual-logika.js` `barisTembus`: kekurangan dibagi SEKALI — baris sebelumnya memakai buku lebih dulu (`maksSebelum`), baris tanpa sisa kekurangan tidak
  ditandai; kalimat pemeriksaan ulang tetap sama (dari langit-langit tanpa baris itu). Pita "jual dulu" & kabar hanya menyebut yang kurang.
- `pecahItemsWadah`: kekurangan literan campuran jatuh ke merek asal yang bagiannya melebihi buku yang tersisa (Σ = kekurangan baris); tidak ada
  yang kurang di buku → merek yang bukunya paling tipis. Merek lain tanpa tanda.
- Uji: `uji_jual_tandai_cocok.py` +2 (kontrol +2), `uji_wadah_satu_buku.py` +1 (kontrol +1).
- Tinjauan independen (10 diajukan, 9 lolos): T1 kekurangan literan campuran = kekurangan BUKU merek (tidak dibesarkan ke selisih liter wadah); T2 pita &
  kalimat "jual dulu" menyebut merek yang bukunya kurang (`kurangPecahan`), bukan pecahan pertama; T3 riwayat / struk yang menggabung satu takaran membawa
  tanda dari pecahan mana pun (`gabungTakaran`); T5 kabar sesudah simpan menyebut tanda tembus (dulu ditimpa); T6 uji lewat jalur nyata (keranjang →
  simpanNota). T4 (tanda karung dibulatkan ke ½ karung — sejak 31b, tanda saja) dicatat, belum dibetulkan. Uji +1, kontrol +2.
- No. 6/7 dari tinjauan yang sama: W1 ganti nama tidak menghidupkan kolam karung yang sudah ditutup; W2 urutan karung di nama baru = urutan buka (catatan
  diamSlot tidak dihitung); W4 panel kemasan adukan kosong menyarankan buka kemasan lagi, tombol CATAT redup.

## Audit 39b no. 8 — struk nota bayar sebagian menyebut uang yang diterima (30 Sep 2026, cabang `audit/39b-struk-bayar-sebagian`)

Temuan J1: uang kurang saat bayar → semua baris nota jadi Kredit (`uangDiterima` tidak ditulis) + satu pelunasan piutang sebesar uang yang diterima
(index.html menulis bentuk yang sama). Struknya berbunyi "BON — belum dibayar", uang yang diterima tidak tercetak, dan "Sisa bon" = saldo saat struk
disusun tanpa tanggal — struk yang dicetak ulang bisa memuat "belum dibayar" dan "Sisa bon Rp0" sekaligus.
- `jual-logika.js` `susunNotaDokumen`: pelunasan saat beli membawa `notaTrxId` (= trxId nota). Kolom baru; mesin piutang (beku) tidak membacanya.
- `struk-logika.js` `bayarSaatBeli(nota)`: tautan `notaTrxId`; pelunasan lama (index.html & /baru/ sebelum 30 Sep) dicocokkan dari tanggal + jam + nama +
  catatan "Dibayar langsung saat beli — sisa … jadi piutang" DAN angka yang menutup (dibayar + sisa di catatan = TOTAL nota); calon ≠ 1 → tidak ditebak.
  `susunStruk`: "BON — sebagian dibayar", "Dibayar saat beli", "Sisa nota ini" (TOTAL = dibayar + sisa), dan baris "per <tanggal struk disusun>" di bawah
  "Sisa bon" (`pilih.kini`, bawaan hari ini).
- Uji: `uji_jual_baru.py` +7 pemeriksaan (S8: tautan, bunyi struk, hitungan menutup, WA, pelunasan lama, nota bon murni di menit yang sama, nota tunai),
  asap data toko (tiap pelunasan saat beli di cadangan terbaru: uang tercetak, menutup ke TOTAL, tidak ada yang masih "belum dibayar"), +7 kontrol.
- Tinjauan independen 30 Sep (peninjau + penyanggah): (1) Pusat Dokumen › Nota (`laporan-logika.js` `dokumenKecil`) hanya memakai baris struk
  yang berangka, jadi baris "per <tanggal>" terbuang di jalur cetak ulang/PDF. Kini baris "Sisa bon" membawa `sisaBonPer` dan labelnya di Dokumen
  berbunyi "Sisa bon X · per <tanggal dokumen disusun>" (`susunStruk(..., { kini: iso })`). (2) Uji S8 dulu hanya menjaga 2 dari 5 syarat pencocokan data
  lama dan "menutup" dihitung dari rumusnya sendiri: kini 4 umpan (beda tanggal / jam / catatan / bertautan) + 4 kontrol, dan "menutup" dibaca dari
  angka yang TERCETAK (juga di asap). `uji_laporan_baru.py` +1 pemeriksaan + 1 kontrol.
  Lembar struk Jual & WA otomatis memberi `kini` = jam layar, jadi di mode cadangan "per" = tanggal cadangan, sama dengan Pusat Dokumen.

## Audit 39b no. 35 — merek per liter / kelas sendiri tanpa buku per ukuran (30 Sep 2026, cabang `audit/39b-ketan-buku-ukuran`)

Keputusan owner 30 Sep ("kecualikan merek literan/kelas sendiri dari buku per ukuran"). Dasar: temuan hulu H1 (`docs/audit-39b-temuan.md` no. 35) — karung
25 kg Ketan Hitam PK terjebak di buku "Ketan Hitam PK 25 kg" (tanpa jalur jual liter & HP kasir), induknya tinggal beberapa kg.
- `stok-catat-logika.js` `ckTanpaBukuUkuran()` = merek literan langsung (`wbLiteranLangsung`) + kelas sendiri (`kmKelasSendiri`). `hitungMasuk` tidak lagi
  mengarahkan karung 25 kg merek itu ke buku per ukuran (masuk buku induk seperti dulu); `ckCalonPisahUkuran` tidak menawarkannya.
- Buku per ukuran yang terlanjur lahir untuk merek itu → kartu "Gabungkan buku karung 25 kg ke induknya" di Stok › Cocokkan › Tumpukan gudang
  (`ckCalonGabungUkuran` / `ckSusunGabungUkuran`, owner, dua ketukan): SATU pindah buku seluruh isinya → induk, modal ikut, laba & neraca tetap, bertanda
  `gabungUkuran` — bukan cocokkan. `toko.js` `ukuranDigabung()`; `indukTerpisah()` tidak menghitung buku yang sudah digabung, jadi rak, retur, dan katalog
  HP kasir memperlakukan induknya satu buku lagi. Buku per ukuran yang kosong tetap buku khusus (tidak muncul sebagai merek).
- Uji: `uji_buku_ukuran.py` +11 pemeriksaan, asap data toko (gabung balik Ketan Hitam PK 25 kg 25 kg → induk: nilai stok & laba byte-sama, tidak ada induk yang
  masih terpisah), +5 kontrol. Tugas owner sesudah merge: tekan "gabungkan" untuk Ketan Hitam PK 25 kg.

## Audit 39b no. 43 — petunjuk satu ketukan di Barang masuk (30 Sep 2026, cabang `audit/39b-induk-varian-petunjuk`)

Keputusan owner 30 Sep ("petunjuk satu ketukan"). Temuan hulu H8: koreksi kedatangan 28 Sep mengganti nama baris TH, SR, HSj, SB, II, MTJ menjadi nama
variannya ("TH · House" dst.); kedatangan berikutnya yang diketik sesuai tulisan karung ("TH") lahir sebagai buku BARU terpisah tanpa petunjuk.
- `stok-catat-logika.js` `ckSaranVarian(nama)`: nama tanpa " · " yang belum berbuku padahal ada varian berbuku / berkatalog berinduk nama itu → daftar varian
  (yang bukunya paling berisi dulu; huruf besar/kecil & spasi tidak dibedakan; arsip, buku khusus wadah, dan buku per ukuran tidak ditawarkan).
  `hitungMasuk` membawa `saranVarian` per baris (baris baru saja, bukan koreksi).
- `stok.js` Barang masuk: pita emas "TH sudah dicatat sebagai TH · House — pakai itu?" dengan tombol "pakai TH · House · buku … kg" (`mPakaiVarian`: baris
  diganti ke nama varian, jawaban kelas/varian lama dibuang). Bukan penolakan — kalau memang barang lain, baris tetap jadi nama baru.
- Uji: `uji_varian_merek.py` +3 pemeriksaan, asap data toko (keenam nama mendapat saran variannya), +3 kontrol, +1 pemeriksaan statis `periksa43`
  (pita & aksi ada; `KG` di `gambarMasuk` sudah membawa " kg", jadi tombol tidak boleh menambah " kg" lagi — screenshot 30 Sep menangkap "buku 750 kg kg")
  dengan 2 kontrol statis. Tampilan: `stok.css` `[data-k^="msv-pil-"]` flex — grid tiga kolom Stok memecah tombol jadi empat baris di HP 375.
- Tinjauan independen 30 Sep (peninjau + penyanggah): nama yang SAMA kecuali huruf/spasi ("kumala" padahal bukunya "Kumala") dulu hanya ditawari
  VARIANNYA — satu ketukan memasukkan karung biasa ke buku varian. Kini buku aslinya ikut ditawarkan dan selalu paling depan (juga "th · house" → "TH · House").
  Kontrol penyaring dipecah tiga (arsip / buku khusus wadah / buku per ukuran, masing-masing punya contoh di kotak pasir) + kontrol spasi ganda,
  "beda huruf tidak ditawarkan", "tidak paling depan"; asap data toko: tiap nama berbuku yang diketik huruf kecil → buku aslinya paling depan.

## Struktur
```
baru/
  index.html            cangkang: nav bawah (HP/Tablet), menu samping (Mac), formulir masuk, <main id="layar">
  css/identitas.css     token C1 (kaca buram emas/sampanye/platina, Bodoni Moda + Jost, body / body.gelap) + komponen dasar
  css/kerangka.css      SATU markup tiga lebar: HP < 720 · Tablet 720–1099 · Mac ≥ 1100
  css/jual.css          bagian khas layar Jual (ringkasan/stok/pelanggan/menu.css: layar lain)
  js/app.js             pintu masuk: mode, sumber data (Firestore / ?cadangan=), masuk, nav
  js/inti/{format,dom,keadaan}.js   pemformat, penggambar (escape + delegasi data-aksi), penyimpan keadaan
  js/data/koleksi.js    tabel koleksi (28 lama + baru milik sistem baru) + kolom pengurut; `batas` = hanya N terbaru dibaca (logAktivitas)
  js/data/toko.js       cache di memori + ambil*() (nama = sistem lama index.html) + keranjang aktif/parkir
  js/data/firebase.js   Firestore (baca + writeBatch), cache tetap IndexedDB, antrean hasPendingWrites, denyut perangkatStatus, atribusi oleh/lokasi per perangkat
  js/data/cadangan.js   sumber pengganti: berkas backup-batch-*.json (lokal, tidak di repo)
  js/data/katalog-kasir.js   katalog HP kasir (ringkasanKasir): isi, bentuk, pembanding, gerbang terbit, Beranda (25c)
  js/mesin/beku.js      26 MESIN UANG BEKU — SUMBER KEBENARAN sejak 3 Okt 2026 (asal: disalin byte demi byte dari index.html oleh pindah_mesin.py,
                        kini pensiun); sidik alat-uji/beku.sha256, gerbang beku2.py --sidik; dibuka HANYA atas izin owner
  js/mesin/pembantu.js  55 fungsi + 36 konstanta pembantu mesin — sama; sidik alat-uji/pembantu.sha256. Kepala komentar kedua berkas dibetulkan 7 Okt
                        2026 atas izin owner ("boleh mesin"); sidik tetap 26/26 & 91/91
  js/layar/jual-logika.js   logika Jual tanpa DOM (diuji di jsc); wadah-jual-logika.js (wadah dijual, harga jual wadah), struk-logika.js (struk kertas/WA + aturan otomatis)
  js/layar/jual.js          gambar & ketukan
  js/layar/toko-jualan.js, toko-jualan-logika.js, toko-gambar.js, css/toko-jualan.css   layar Jualan tablet bergambar ("layar = toko", owner 24 Des 2026): pembungkus
                        layar Jual — halaman & ketukan, hitungan tanpa DOM, gambar SVG; mesin nota tetap jual.js + jual-logika.js. Saklar owner, bawaan mati
  js/layar/toko-kerja.js, toko-kerja-logika.js   Meja uang & Gudang bergambar (owner 25 Des 2026): halaman kerja di atas mesin layar lama; dipasang toko-jualan.js
  js/layar/wadah-panel.js   panel isi ulang wadah bersama Jual & Stok (takar demi takar sejak putaran 8; 39: tiga ketukan, kepala buku, pita tandai; 3c: blok sisa buku)
  js/layar/sisa-buku-logika.js   sisa buku karung (< 1 karung) → taruh di belakang wadah / tuang ke wadah literan, lalu bisa diarsipkan (owner 8 Des 2026, 3c), tanpa DOM
  js/layar/stok-logika.js, stok-catat-logika.js (ST1/ST3), stok-adukan-logika.js (ST2), stok-karantina-logika.js, stok-kantong-logika.js (ST4), stok-tempat-logika.js (ST5), stok-hpp-logika.js (ST6)   logika Stok tanpa DOM
  js/layar/wadah-bernama-logika.js (komposisi wadah per merek asal, literan langsung, ganti nama wadah; putaran 28: stok wadah sendiri, pindahan awal, katalog kasir; putaran 39: karung belakang = buku sendiri, isi ulang tiga ketukan, aktivasi per wadah, komposisi turunan, cek wadah, selisih dua angka) · varian-logika.js · arsip-logika.js · setengah-logika.js   putaran 27, tanpa DOM
  js/layar/stok.js          gambar & ketukan layar Stok
  js/layar/pelanggan-logika.js (Kenali + THR), bon-logika.js (Bon)   logika Pelanggan tanpa DOM
  js/layar/pelanggan.js     gambar & ketukan layar Pelanggan
  js/layar/menu-logika.js (laci N1, pita jam, tanya, jam, orang, tertutup, cari), sistem-logika.js (SS1–SS5)   logika Menu & Sistem tanpa DOM
  js/layar/menu.js          gambar & ketukan layar Menu + lembar Sistem
  js/layar/harga-logika.js (katalog H1), bon-pemasok-logika.js (H2 + pembetulan bon, owner 7 Okt), foto-bon-logika.js (foto bon, owner 7 Okt), belanja-logika.js (H3)   logika Harga & Pemasok tanpa DOM
  js/layar/harga.js         gambar & ketukan layar Harga & Pemasok (tiga keluarga, tiga lebar)
  js/layar/uang-logika.js   UANG bersama (saldo per tempat uang) + K1 Uang keluar + K4 Pindah uang (tanpa DOM)
  js/layar/upah-logika.js   K2 Orang & upah · owner-toko-logika.js K3 · tutup-hari-logika.js K5 · tutup-buku-logika.js K6 (tanpa DOM)
  js/layar/uang.js          gambar & ketukan layar Uang (enam keluarga, tiga lebar)
  js/layar/laporan-logika.js, pajak-logika.js, kendali-biaya-logika.js (38: jenis · anggaran · lampu · pemicu · impas · pareto)   logika Laporan tanpa DOM
  js/layar/kpi-laba-logika.js PAKET KPI LABA (owner 24 Nov 2026): tiga margin + BPS, saran harga & mark-up, GMROI, siklus uang, target harian, kas minimum, bon dalam kg — memanggil fungsi sumber layar lain
  js/layar/pondasi-logika.js PONDASI (owner 24 Nov 2026): delapan lampu pondasi toko + disiplin dalam — hanya membaca fungsi sumber layar lain; tulisannya cuma setelan ambang aturanToko/pondasi
  js/layar/kuartal-logika.js KUARTAL (owner 24 Nov 2026, Pondasi paket kedua): K1–K4 = Σ tiga bulan rekapTahun, kekayaan & potret lampu akhir kuartal — hanya membaca, tidak menulis apa pun
  js/layar/potret-logika.js POTRET tahun yang ditutup buku (Paket B siap 2027) — disusun saat Kunci tahun, dibaca lewat toko.js potretBulan/potretHari
  js/layar/laporan.js       gambar & ketukan layar Laporan (Laba · Biaya · Harian · Mingguan · Bulanan · Kuartal · Pajak · Tahunan · Neraca · Pondasi · Dokumen · Setelan)
```
Tidak pernah dipindah, PENSIUN bersama sistem lama (3 Okt 2026): `tulisSaldoPembuka` (ritual Tutup Buku lama) & `thPagar` (pagar Tutup Hari lama) —
`/baru/` punya padanannya sendiri (`tutup-buku-logika.js`, `tutup-hari-logika.js`); baris acuannya di `beku.sha256` dibiarkan dan dilewati `--sidik`.
Jangkar warisan: `stokMaksJalur()` membaca `#jualKarungBerat` dari DOM — layar menyediakan `<input type="hidden" id="jualKarungBerat">`.

## Menjalankan di komputer (tanpa Firestore)
```
python3 -m http.server 8760 --directory .
```
lalu buka `http://localhost:8760/baru/index.html?cadangan=/backup-batch-miqbal-YYYY-MM-DD.json` (berkas cadangan diunduh dari Menu › Toko ini › Cadangan & simpanan; tidak pernah masuk repo).
Menjalankan **sistem lama** (hanya untuk pulih darurat, dari tag git, bukan dari situs): `docs/prosedur-pulih-darurat.md`.
Tanpa `?cadangan=`, halaman memakai Firestore toko dan meminta sandi owner (diteruskan ke Firebase Auth, tidak disimpan).

## Gerbang (jalan di CI)
| alat | membuktikan |
|---|---|
| `alat-uji/beku2.py --sidik` / `--uji-diri` | tiap mesin di `js/mesin/beku.js` = sidik `alat-uji/beku.sha256` dan tiap fungsi & konstanta `js/mesin/pembantu.js` = `alat-uji/pembantu.sha256`; alat terbukti melihat mutasi (sampai 2 Okt: `pindah_mesin.py --periksa`, pensiun 3 Okt) |
| `alat-uji/uji_pensiun_sistem_lama.py` (+ `--kontrol`) | 3 Okt: pengalih `index.html` & `kasir.html` ada; `FILES` sw-kasir = berkas yang ada & tanpa `kasir.html`; langkah CI / seed HawkScan / manifest menunjuk berkas yang ada; `/baru/` tanpa tautan sistem lama |
| `alat-uji/uji_csp.py` (+ `--kontrol`) | CSP `/baru/` (bagian "CSP /baru/" di bawah) + **kasir darurat** (hash saja, koneksi persis Firebase REST, `worker-src 'self'`, `data-aksi` ↔ penangan, tanpa handler sebaris — bagian "CSP kasir darurat") + pengalih `index.html` & `kasir.html`: tanpa script, CSP `default-src 'none'`, mengalihkan ke `baru/` |
| `alat-uji/uji_jual_baru.py` (+ `--kontrol`) | 338 skenario logika Jual (baca + catat + batalkan + repack/bonus/pengganti retur/pesanan + retur & tukar + tata letak + wadah literan: takar, karung bernama di belakang, campuran, susunan, rantai stok & pindah nama + WADAH DIJUAL: rak berharga, buku kantong, modal/tanpa modal, hasil samping, repack dijual/ditanggung/upah, atur harga + STRUK: kertas 58/80, WA, menutup, bon, aturan otomatis, setelan) di kotak pasir; 154 kontrol positif berbunyi; kunci dokumen vs baris nyata & vs yang ditulis sistem lama (`KUNCI_DOK_LAMA`, dibekukan dari tag `sistem-lama-terakhir`) |
| `alat-uji/uji_ringkasan_baru.py` (+ `--kontrol`) | 28 skenario logika Ringkasan (jam tetap, zona waktu dikunci WIB) + 14 kontrol; di cadangan toko: omzet hari/bulan/tahun = jumlah langsung barisnya |
| `alat-uji/uji_stok_baru.py` (+ `--kontrol`) | 135 skenario logika Stok (jam & zona waktu dikunci; rantai stok "Berasnya ada di mana?", karung bernama; barang masuk, cocokkan, adukan, karantina; kantong, tempat simpan, HPP: replika rumus = mesin, koreksi = batch yang sama, massal semua-atau-tidak) + 91 kontrol; di cadangan toko: nilai stok layar = mesin neraca, kolom dokumen catat dikenal cadangan, replika HPP = mesin untuk semua nama |
| `alat-uji/uji_pelanggan_baru.py` (+ `--kontrol`) | 57 skenario logika Pelanggan (jam dikunci penuh — `new Date()` pun; orang, wajah, tampah, belanja, jam, minggu, benang, hafalan, kartu, gabung, atur, THR, bon, tagih, bayar, hapus buku, hapus nama, 23b ciri dicabut & Bersihkan) + 56 kontrol; di cadangan toko: kunjungan/belanja/sisa bon = baris nyata & mesin, kolom dokumen dikenal, pratinjau Bersihkan + suntikan byte-sama |
| `alat-uji/uji_menu_baru.py` (+ `--kontrol`) | 53 skenario logika Menu & Sistem (tempo bon per pemasok sejak putaran 17) (jam dikunci penuh; silang jam, laci, tanya, jam, orang, tertutup, cari; perangkat, jejak, peran, persetujuan, cadangan, lokasi & pindah stok, pengingat, atur) + 32 kontrol; di cadangan toko: laci pemasok/piutang = mesin, pita = silang, berkas cadangan memuat semua koleksi lama |
| `alat-uji/uji_harga_baru.py` (+ `--kontrol`) | 124 skenario logika Harga & Pemasok (jam dikunci; katalog: baris, status, draf, pasar, sengaja, usul, kalimat, dampak, belah, papan/WA, terbit satu batch, label; bon: mesin beku, tempo kartu/umum, tusukan, garis & kas, buku, bayar + admin, urung, bon lama, kartu, atur; belanja: saran, sumber harga, truk, penuhi, kertas, pesanan WA, datang/batal, atur; owner 7 Okt: daftar & pesanan per harga beli terakhir; tinjauan E1: perlu & saran per baris harga dari stok & laju gabungan, Daftar lengkap, stok 0, arsip, umur harga, baris hampir kembar, merek lalu) + kontrol; di cadangan toko: tiap dokumen katalog = satu baris dengan angka yang sama (harga milik nama yang diarsipkan dihitung terpisah), total bon = mesin, hari habis = mesin, kolom dokumen dikenal, pesanan per harga Σ = per merek, tiap baris harga Σ sisa / Σ bagian saran = gabungannya |
| `alat-uji/uji_laporan_baru.py` (+ `--kontrol`) | 67 skenario logika Laporan & Dokumen (+ Mingguan & Tahunan) (laba bulan = mesin, tunai = bersih − margin bon, MDR dipisah, tangga menutup; rekap hari = arus kas, teks WA; enam bulan, inti, rekap omzet: kumulatif, tanda lapor hanya final, tarif/batas/tanggal owner, bukti Σ; neraca dua sisi + aset tetap + pembanding; identitas berversi + struk ikut, ragam kop, nomor awal; laporan berkop DRAF/final, arus kas = kasPada, paket bank hanya final, banding; dokumen kecil lima jenis, salinan ke-N, nota batal ditolak; kop belum lengkap menolak semua) + 33 kontrol (NPWP bawaan tidak dicetak, peringatan NIK); di cadangan toko: laba bulan & laba-rugi berkop = mesin, neraca seimbang |
| `alat-uji/uji_uang_baru.py` (+ `--kontrol`) | 129 skenario logika Uang (+ HR, gaji tengah bulan, bonus) (saldo per tempat = kasPada di tiap langkah; K1 arti/penjaga/kasbon owner/titipan/tagihan; K4 pindah + admin + rutin; K2 sejak terakhir dibayar, hari kosong, bayar = baris bertanggal + 'Dipotong upah' + slip; K3 delapan perbuatan; K5 hitung laci, QRIS/MDR, sisih, timbang, amankan, tutup sekaligus, tutup ulang; K6 gerbang, 12 baris sebelum/sesudah, pembuka = sistem lama, kunci + arsip, batal, selesai) + 40 kontrol; di cadangan toko: identitas kantong (bila titik ada), posisi owner, karyawan, tagihan |
| `alat-uji/uji_akses_baru.py` (+ `--kontrol`) | 33 skenario akses per orang (keadaan akun, owner hanya via email, pendengar/layar/tombol per peran, penjaga kiriman = peta, pagar 18, batas per akun, atribusi olehUid, satu jejak per kiriman, salinan antre, SS2 akun & kisi = kebenaran server, tirai 8 layar, ganti orang & isian tujuh layar, pil akun, sambungan firebase.js/app.js diperiksa sumbernya) + 43 kontrol |
| `alat-uji/uji_layar_kunci.py` (+ `--kontrol`) | Chrome headless: (1) tirai — sebelum masuk 0 angka rupiah, 0 kartu, semua `<main>` kosong walau penyimpanan lokal berisi titik kas contoh; (2) ganti orang — Firebase palsu lokal, keranjang tidak terbawa ke akun berikutnya (Keluar lewat pil ditanya, tab lain, akun nonaktif), tirai menyembunyikan pil OWNER/nama, lembar akun & status jaringan; (3) isian lokal tujuh layar ikut pola keranjang, draf katalog harga di server utuh; (4) GAGAL JARINGAN ≠ GAGAL UJI; 19 kontrol (satu per layar) |
| `alat-uji/uji_isian_lokal.py` (+ `--kontrol`) | statis: 85 kolom ketik di 8 layar menulis ke kunci yang dijaga penjaga isian atau tercatat sengaja bukan isian; tiap kunci localStorage layar = draf yang dijaga atau tercatat bukan draf; 7 kontrol |
| `alat-uji/periksa_rules.py` (+ `--kontrol`) | `firestore.rules` v5 statis (putaran 39: `stafBuatWadah` & `stafBuatLahir` masuk daftar fungsi jujur, daftar peran `wadahLiteran`/`batchMasuk` = `BUAT_STAF`; putaran 25: tanpa payung/match rekursif, kunci periode di tiap koleksi bertanggal = `kunci-periode.js`, satu get() kunci per operasi, tenggang minimal = klien) + v3: blok per koleksi, owner & kasir via email, tanpa `masuk()` telanjang, jalur kasir@ utuh, tulis bukan-owner wajib uid, tanpa delete bukan-owner, payung owner yang TIDAK mengalahkan batasan owner (blok yang membatasi owner wajib dikecualikan; dihitung dari rules, bukan daftar tangan), daftar peran = `akses.js`, jejak ≤ 17 dokumen = pagar `akses.js` + 23 kontrol |
| `alat-uji/peta_akses.py --kiriman` (+ `--kontrol`) | access call TERBURUK per jenis kiriman bukan-owner (nota ben/karyawan, adukan, terima bon, pelanggan baru, struk; 39: isi ulang wadah ½ karung 6 / 20 & cek tutup toko, tiga kiriman terlarang wajib ditolak di perangkat) dari fungsi asli di jsc, lewat `periksaKiriman` asli; gagal bila > 18; tiap tindakan yang dibuka server wajib terhitung; layar wajib menyerahkan batasnya + 12 kontrol |
| `alat-uji/uji_pajak_baru.py` (+ `--kontrol`) | 43 skenario modul pajak (batas bebas di tengah bulan, omzet luar tanpa hitung ganda, kosong ≠ nol, badan tanpa angka, setoran & angka berubah, kurang/lebih, lewat tempo, ambang 70/85/95/100 + proyeksi, regresi penulis rekapOmzet, DK3 = layar Pajak, tanpa NIK/NPWP, status pasangan PH/MT/satu kesatuan/belum diketahui, dua angka omzet) + 29 kontrol; di cadangan toko: omzet layar Pajak = mesin laba = DK3 |
| `alat-uji/uji_kunci_periode.py` (+ `--kontrol`) | 45 skenario kunci periode (WIB & tenggang 3 hari, tiap ⛔, hari tanpa tutup, kunci/buka satu langkah, pembalik hari ini, keputusan K1–K6, penjaga pusat & kirim bertahap, final bulanan, pajak) + 39 kontrol; di cadangan toko: kunci Agustus → Juli & Agustus byte-sama, satu retur hari ini mengubah September saja |
| `alat-uji/uji_tutup_buku_bertahap.py` (+ `--kontrol`) | tutup buku bertahap: 40 nama → 3 kiriman ≤ 18, berita acara berjalan di kiriman 1 & penanda di kiriman terakhir, tahun lama utuh sampai penanda (era, FINAL, piutang tidak dobel), putus di kiriman 2 → lanjut tanpa kirim ulang, arsip terputus → lanjut, batal (dari berjalan / terkunci / terputus) per ≤ 18, titik kas tahun dari tutup hari 31 Des, periksa ulang hari ini (penjualan 1 Jan), langkah 7 tahun terkunci; 4 statis uang.js; 17 kontrol; asap data toko 5 Jan 2027 |
| `alat-uji/peta_akses.py --kiriman` bagian owner | kiriman owner yang menyentuh bulan lampau, dua keadaan (tanpa kunci / Agustus terkunci), fungsi asli ≤ 18 pemeriksaan kunci; tiap penulis koleksi bertanggal wajib terdaftar — 25 DIUKUR (semua yang ber-perulangan: nota 40 baris, batal nota, ini dia, cocokkan, tutup hari, tutup buku & batalnya, arsip per 18), 20 beralasan (jumlah dokumen tetap); arsip dipotong `KP_BATAS_GET`; kasir darurat 1 dokumen per permintaan |
| `alat-uji/uji_antrean_kasir.py` (+ `--kontrol`, `--gambar DIR`) | 25b: kasir darurat di Chrome headless + Firestore palsu — karcis ke-2 dari 5 ditolak (sisanya masuk), 401, sinyal/429/503, belum masuk, denyut & versi, tahan muat ulang; tombol sungguhan diketuk (klik DOM) di bawah CSP halaman yang sama — kanari ber-`onclick` sebaris diblokir & tercatat, nol pelanggaran lain (3 Okt); statis versi (darurat = sw = /baru/) & salinan uji (hash halaman + skenario, tanpa `'unsafe-inline'`); /baru/ ⛔ versi & Perlu perhatian. Sampai 2 Okt juga kasir.html (+ buku kecil bayar bon) — dihapus bersama kasir.html |
| `alat-uji/uji_bayar_bon_terkunci.py` (+ `--kontrol`) | 25b C: bayar bon pemasok/pelanggan dari bulan terkunci lolos — teks rules dicocokkan + model + jalur sistem baru; asap data toko lokal |
| `alat-uji/uji_batal_karcis.py` (+ `--kontrol`) | 25b: batal karcis kasir darurat di /baru/ — field = `mulaiBatalkanTrx` sistem lama (`FIELD_LAMA`, dibekukan dari tag `sistem-lama-terakhir`) & dokumen pembatalan sungguhan di cadangan lokal |
| `alat-uji/uji_cocokkan_terpisah.py` (+ `--kontrol`) | 27·1: 23 skenario cocokkan tumpukan vs wadah (selisih ke merek asal, susut wajar, isi ulang lupa, rantai stok tidak bergeser) + 16 kontrol; asap: 8 wadah di cadangan dicocokkan |
| `alat-uji/uji_varian_merek.py` (+ `--kontrol`) | 27·2: 21 skenario varian (batas owner, sama/beda mutu, kolam lama byte-sama, jenis ikut induk, harga varian, induk tanpa nama kelas; owner 7 Okt: varian dari Harga saat induk berstok — ikut / kosong, koreksi kedatangan atau pindah buku, pita Barang masuk; tinjauan E1: buku induk lahir 0 kg di jalur koreksi, koreksi / hapus kedatangan di buku yang sudah bergerak ditolak + pindah buku sisa) + kontrol; asap: tiap merek bermodal jadi varian, nama kelas ditolak, tiap merek berstok "ikut" → nilai stok sama, koreksi/hapus kedatangan nyata yang lolos tanpa stok hantu |
| `alat-uji/uji_arsip_produk.py` (+ `--kontrol`) | 27·3: 19 skenario arsip (hanya yang habis, hilang dari rak/katalog/label/katalog HP kasir = penyusun sistem lama (pembantu.js, terkunci sidik) minus arsip, hapus tanpa transaksi, pulihkan) + 13 kontrol |
| `alat-uji/uji_arsip_hapus.py` (+ `--kontrol`) | 3b (owner 8 Des 2026): hapus permanen nama arsip — penjaga (buku, keranjang, parkir, pesanan, order rutin, pesanan pemasok, wadah — kode `arKonteks` harga.js dijalankan), tanda di dokumen arsip, harga katalog dibuang (jenis beras tetap), dua ketukan, batas sekali kirim, nama hilang dari Jual/katalog/kasir/Stok/HPP/Cocokkan/Kartu stok/Tempat/Retur tanpa nota/Laporan › Harga beli/Kelas mutu/Jenis beras/Cari/Beranda/HET, kemasan senama beras hidup tidak membuang harga karungnya, centang basi, laba & neraca byte-sama, pulihkan dari Menu + statis layar/gerak/rules; asap cadangan: semua yang lolos dihapus, laba Agu–Des & neraca tiap akhir bulan byte-sama |
| `alat-uji/uji_setengah_karung.py` (+ `--kontrol`) | 27·4: 18 skenario ½ karung (harga, langit-langit 50 kg, pemecah Adukan satu kiriman, modal dipindah utuh, batal; 28b: saat merinci karcis — pemecah bertanggal & berjam karcis, tarik balik mencabutnya) + 14 kontrol |
| `alat-uji/uji_wadah_bernama.py` (+ `--kontrol`) | 27·5: 28 skenario wadah bernama (NG 30 + Kumala 20 → 5 L memotong buku 3 : 2, HPP tertimbang, tanpa buku nama wadah, identitas, struk satu baris, karcis, katalog, kelas ditolak, ganti nama, hapus harga liter tidak dipakai) + 21 kontrol; asap cadangan + ASAP GLOBAL omzet/laba/neraca tiap bulan byte-sama dengan main |
| `alat-uji/uji_buku_ukuran.py` (+ `--kontrol`) | 28: 19 skenario buku per ukuran (barang masuk memisah 25 kg merek dua ukuran, nama ukuran tak boleh diketik, koreksi tetap, rak/retur/katalog kasir/harga dari buku ukuran, pisah stok lama dengan hitungan + dua ketukan, nilai & laba tetap, karung terbuka 25 kg, jenis ikut induk) + 14 kontrol; asap cadangan: merek dua ukuran dipisah tanpa menggeser nilai stok & laba |
| `alat-uji/uji_uang_karyawan.py` (+ `--kontrol`) | 29 · Bagian 1 & 3: 28 skenario tiga tujuan uang keluar & kartu "Laba kotor → ke mana" (untuk karyawan = biaya toko di laba; pribadi bentuk lama; belum dipilah disebut; atur perluKaryawan, kembar ditolak, pindah tombol; penulis otomatis untuk toko; kartu menutup ke laba kotor & laba bersih mesin, upah dipisah non-upah, susut & hapus buku di bawah laba kotor, prive & sisa, final, tanpa catatan) + 12 kontrol; asap cadangan: kartu tiap bulan menutup; ASAP GLOBAL byte-sama dengan main |
| `alat-uji/uji_upah_per_orang.py` (+ `--kontrol`) | 29 · Bagian 2: 20 skenario upah per orang (tarif per hari menurut tanggal berlaku & sumbernya, bulanan ÷ hari bulan itu dibulatkan dulu, Februari 28, minggu ÷ 7, dua orang tiga upah, buku upah terbelah di pergantian tarif, upah baru hanya sesudah tanggalnya, gajian = Σ rupiah per hari, slip merinci tiap ruas, riwayat tidak ditulis ulang, tarif bersama hanya untuk yang tanpa upah sendiri, entri cacat ditolak, bentuk lama tetap terbaca) + 13 kontrol |
| `alat-uji/uji_bayar_pemasok_transfer.py` (+ `--kontrol`) | 29 · Bagian 4: 29 skenario bayar bon tunai/transfer (cara dari `dari`, kantong dijaga, transfer menurunkan REKENING & kas, admin = pengeluaranHarian untuk toko dari rekening satu kiriman, utang turun sebesar bayar, laba turun sebesar admin, buku bon menyebut cara, urung mencabut keduanya, tunai brankas, rekening belum diisi → tawaran catat isi rekening, catat isi rekening = titik kas kemarin tanpa menggeser laci/brankas/amplop, titik hari ini ditulis ulang) + 12 kontrol; asap cadangan |
| `alat-uji/uji_wadah_stok_sendiri.py` (+ `--kontrol`) | 28: 53 skenario stok wadah sendiri (buku NG yang habis menahan literan sebelum pindahan, tidak sesudahnya; pindahan awal = batch lahir 0 kg + pindah buku per wadah, nilai/laba/tumpukan tetap; nota satu baris atas buku wadah; takar memindah buku karung → wadah; cocokkan = susut wadah; ganti nama membawa stok; atur susunan menolak wadah berstok; katalog kasir; tiga pintu karung termasuk buka kemasan hasil adukan; tidak bocor ke daftar merek; tutup buku membawa tanda; sisihkan · tuang balik · bongkar ke karung wadah; kemasan adukan dibuka = buku sendiri) + 30 kontrol; asap cadangan: pindahan semua wadah tanpa menggeser nilai stok, laba, tumpukan; 1 L dari tiap wadah lewat bukunya sendiri |
| `alat-uji/uji_kelas_merek.py` (+ `--kontrol`) | 30: 45 skenario kelas mutu (peta baca/tulis & bentuk lama tanpa `asal`, tebakan tiga sumber & urutannya, riwayat kelas = `riwayatModal` tanpa fondasi, harga lalu kelas per pemasok & batch dikoreksi, ▲▼=, kalimat lunak tidak memblokir, simpan satu kiriman + tebakan tercatat sebagai tebakan + keputusan owner tidak ditimpa, kelas tanpa wadah = buku kelas + `merkPemasok`, mesin beku mengabaikan kolomnya, varian atas nama kelas, dua merek pemasok satu mobil, kartu per bulan tertimbang & kalimat periode & dua kuartal, ganti nama wadah membawa peta & menolak nama kelas) + 8 statis (layar, rules owner saja, tanpa DOM, tanpa impor balik) + 18 kontrol; asap cadangan: tebakan menunjuk wadah yang ada, riwayat kelas per nama = riwayatModal, harga lalu merek = mesin, harga lalu kelas batch terbaru = kedatangan nyata terakhir kelas itu sebelum batch (pemetaan di kotak pasir saja), buku byte-sama |
| `alat-uji/uji_pemantapan_31.py` (+ `--kontrol`) | 31: 15 skenario (karcis: dua nama seharga = satu tebakan bertanya, literan seharga, pilih nama mengisi keranjang, kelompok per bentuk, lepas karcis; tanggal mundur: cocokkan terakhir per nama & kemasan, barang masuk sebelum cocokkan ditolak dua ketukan dengan tanggal & jam, sesudah/sehari tidak, wadah & rework bukan hitungan, koreksi tidak ditanya, adukan bahan & hasil, urutan penjaga) + 3 statis + 13 kontrol |
| `alat-uji/uji_jual_tandai_cocok.py` (+ `--kontrol`) | 31b: 14 skenario (stok cukup tanpa tanda; barisTembus = kalimat periksa; staf ditahan walau yakin; owner ketukan pertama kalimat nama & kg + perluTembus; ketukan kedua = nota tercatat, baris bertanda, baris lain tanpa kolom; buku minus, modal tetap; belum dicocokkan → pita & kartu keempat; tuntas hanya cocokkan ≥ tanggal nota, rework & nama lain tidak; nota batal hilang; kemasan unit × ukuran; alasan lain menang dulu) + 4 statis + 11 kontrol |
| `alat-uji/uji_riwayat_penjualan.py` (+ `--kontrol`) | 32: 16 skenario riwayat (kunci nota & urutan, takaran digabung, status batal/dirinci/karcis, retur per baris + alasan, total = Σ berlaku, per hari − retur = rekapHari, ringkas, tampilkan batal, periode & tepinya, jenis, cara, cari nama/barang/nominal/kata ganda, saringan menumpuk tanpa retur, halaman 50 & hitungan per hari, kosong) + 4 statis + 13 kontrol; asap cadangan: tiap hari omzet = rekapHari mesin, nota & total = panel Hari ini, Σ total nota = Σ baris berlaku |
| `alat-uji/uji_kendali_biaya.py` (+ `--kontrol`) | 38: 45 skenario kendali biaya (tiap catatan tepat satu jenis & urutan pemilahannya, menutup ke mesin laba, kata owner menang, belum dipilah disebut, anggaran & lampu jatah hari ke-N, upah belum dibayar ikut, acuan median terukur, perkiraan hanya variabel, titik impas dari omzet ber-HPP & mesin sampai hari ini, pemicu per satuan & arah dibalik, pareto 80 % per kata, peringatan berurutan menunjuk pintu, tren, atur ditolak/tersimpan, tambah kata satu-kata-satu-jenis) + 23 kontrol; asap cadangan tiap bulan menutup; ASAP GLOBAL byte-sama main |
| `alat-uji/uji_wadah_satu_buku.py` (+ `--kontrol`) | 39: satu buku per kotak — karung belakang = buku sendiri (buka = pindah merek → karung belakang, tuang = pindah karung belakang → wadah, kolam vs buku disebut), isi ulang tiga ketukan (1 karung / ½ / kg satu kiriman, batas menggunung), buku merek kurang → tolak + `perluTandai` → tandai (`perluCocokkan` + `selisihPerMerk`, tuntas = cocokkan bertanggal ≥ dokumen), aktivasi per wadah dari daftar (kekurangan disebut; nilai / laba / tumpukan tetap), komposisi turunan & banding, cek tutup toko (dikosongkan = sisihkan tanpa timbang), selisih dua angka; asap cadangan §8.4 & ASAP GLOBAL byte-sama dengan main |
| `alat-uji/uji_karung_bekas_lahir.py` (+ `--kontrol`) | owner 7 Okt: karung di belakang wadah yang habis (isi ulang, − / + takar, buka karung, hapus karung habis, samakan, cocokkan) = +1 karung bekas di kiriman yang sama, sekali per karung; karung yang hidup lagi dicabut DI kiriman itu; pencabutan = hapus kelahiran hari ini atau catatan pembalik hari ini (lintas bulan & bulan terkunci tidak pernah dihapus, kiriman tidak ditolak kunci); dua sisi neraca = laba; nilai = setelan owner (bawaan 15 Sep) diterapkan ke buku dua ketukan, kas & bulan lalu tetap; bukan-owner dititip lalu dicatat owner; Jual meneruskan r.hapus; asap cadangan |
| `alat-uji/uji_pembetulan_bon.py` (+ `--kontrol`) | owner 7 Okt: pindah pembayaran / jumlah pembayaran / nomor bon / bon lama — dokumen yang sama + riwayat + alasan wajib; utang total, kas, laba tetap saat pindah, kelebihan disebut (berapa, bon mana — juga bon asal); jumlah BESAR = dua ketukan menyebut lama → baru; tanggal bon lama = pemilih tanggal; bon sesudah pembayaran & bulan terkunci ditolak; asap cadangan |
| `alat-uji/uji_foto_bon.py` (+ `--kontrol`) | owner 7 Okt: pengecil & penyimpan foto bon dengan kanvas tiruan (jsc); fotoBon tidak didengar, dibaca sekali per bon, tanpa salinan antre lokal milik aplikasi; foto yang menunggu server dibatasi & tidak disebut tersimpan (ditolak → dibuang dengan kabar); tombol mati selama proses; kalimat cache jujur; input kamera/galeri; CSP img-src |
| `alat-uji/uji_identitas_baru.py` (+ `--kontrol`) | mesin lama & baru diberi cadangan toko yang sama → hasil identik (lokal saja; sisi lama dari `git show sistem-lama-terakhir:index.html` sejak 3 Okt). Sejak 19 Nov dua perubahan sengaja sesudah sistem lama pensiun DISETARAKAN dengan aturan tertulis (`setarakan`): buku karung ber-FIFO dibandingkan lewat angka rata-rata lamanya (`hppRataPerKg`) lalu saklar dimatikan di salinan cadangan → karung wajib sama mentah; buku kantong per merek yang kosong & tanpa dokumen boleh hanya di satu sisi. Aturan itu diuji dengan data karangan tiap kali jalan (juga di CI, tanpa cadangan); 3 kontrol aturan + 9 kontrol mesin (2 di antaranya hanya bila saklar FIFO menyala di cadangan) |
| `alat-uji/uji_safari_webkit.py` (+ `--kontrol`) | owner 3 Okt (web app Safari Mac + Safari iPhone/iPad): sembilan cacat khas WebKit, statis + jsc tanpa peramban — sandi tidak dikunci readonly selagi fokus & dilepas di pointerdown; tiap `main.layar-*` berjarak poni sesudah shorthand padding; `:hover` kerangka hanya di `@media (hover: hover) and (pointer: fine)` (menu samping iPad); tanpa kolom `month`/`week` & pil bulan Omzet di luar sistem tergambar (jsc); touchstart pasif di document (`:active` iOS); penjaga muat-ulang modul kenal "Importing binding name" Safari (jsc menjalankan script sebaris); body berjarak aman kiri/kanan, ≥1100 tetap 72px; `#rtSelisih` tanpa inputmode angka (minus); Laporan `keluarkan()` membuka WA / dialog cetak di ketukan lalu mencatat nomor (jsc dengan pemblokir jendela ala Safari); 26 kontrol |
| `alat-uji/uji_dokumen_sisa.py` (+ `--kontrol`) | owner 7 Okt: daftar harga & harga yang naik untuk pelanggan (katalog terbit, riwayat `hargaTerbit`, draf tidak ikut, turun/kembali/baru disebut, tanpa riwayat ditolak), paket bank bernomor dihitung dulu, jalan pintas Harga/Pelanggan → Laporan, simpanan lokal sistem lama (daftar beku = tag dikurangi kunci `/baru/` & kasir darurat — di CI tag diambil dulu & `--wajib-tag`; antrean berisi dijaga sampai berkasnya dinyatakan tersimpan; berkas tanpa PIN owner; dua ketukan; dihitung saat lembar dibuka), kartu piutang hanya untuk hak Laporan, peringatan kuota, kalimat "lewat sistem lama" / jalur berkas di layar (jsc kotak pasir + statis; kontrol) |
| `alat-uji/uji_jual_nego.py` (+ `--kontrol`) | owner 7 Okt (JS2-C): batas nego per orang — bawaan & setelan (ngAtur = ssAtur/ssPeran), batas naik ke langkah & tidak di atas katalog, putusan owner / peran Ben / karyawan (dalam jatah, minta owner, di bawah modal + alasan, kisi "tidak", modal belum tercatat), alur minta → owner memutus (papan persetujuan) → dipakai sekali, baris bernego dibangun ulang, kolom nego di nota, penjaga kiriman, Buku Nego, layar asli (lembar nego & Buku Nego); tinjauan 7 Okt: nego + bonus memakai modal per satuan bayar, kalimat & tombol jujur saat minta owner belum dibuka server (pakai batas / parkir / owner mencatat), setujui sekaligus melewatkan nego di bawah modal, permintaan atas nama akun lain ditolak, harga pas karcis + 30 kontrol |
| `alat-uji/uji_jual_bonus.py` (+ `--kontrol`) | owner 23 Nov 2026: penjaga bonus +1 staf — rumus satu (layar = penjaga kiriman), putusan owner/jatah/minta/tolak, alur minta owner → disetujui → dipasang sekali (jumlah sama), nego + bonus bersama, penjaga kiriman menghitung ulang kolom nota, Buku Nego mendaftar bonus; 20 kerusakan wajib berbunyi |
| `alat-uji/uji_keranjang_tahan.py` (+ `--kontrol`) | owner 7 Okt: keranjang & struk parkir bertahan saat dimuat ulang — layar Jual asli di jsc + penyimpanan sesi tiruan: per akun + hari ini, tanpa tukar / karcis / nota terakhir / uang, cermin stok ikut pulih, akun & hari lain dibuang, layar berisi tidak ditimpa, dibersihkan sesudah nota & ganti orang, tidak menulis sebelum pemulihan, mode privat tidak jatuh; tinjauan 7 Okt: muat ulang SELAGI nota menunggu server tidak memulihkan keranjangnya (tetap satu nota), ditolak / gagal / tercatat (asinkron), tab salinan, baris pulihan dibangun ulang dari katalog sekarang (modal diam-diam, harga ditahan, nego dilepas), web app layar penuh tetap tab yang sama + 27 kontrol |
| `alat-uji/uji_retur_tahun_lalu.py` (+ `--kontrol`) | owner 3 Jan 2027: layar Jual asli di jsc + arsip server tiruan — nota tahun yang ditutup dibuka seminggu demi seminggu (batas 60 hari, hanya potongan itu yang dibaca, laba / kas / stok / bon / daftar 2027 tidak bergeser, harga dari notanya, tanpa internet, akun staf), uang kembali / potong bon / tukar dari nota arsip, dan tukar tanpa nota: tidak ada yang tertulis sebelum penggantinya dicatat, satu kiriman, laba kotor = selisih yang benar, batal nota menarik dua-duanya |
| `alat-uji/uji_catat_nota_cepat.py` (+ `--kontrol`) | owner 7 Okt: simpan nota lebih cepat — rak identitas = rak penuh tanpa kolom sisa; PEMBANDING dokumen nota cara baru vs lama byte-sama (15 hasil: nota, periksa ulang, tembus, ubah jumlah, bonus, nego); panggilan buku stok mesin ≤ ⅓; cadangan toko lokal: ms simpanNota lama vs baru + dokumen sama + 5 kontrol |
| `alat-uji/uji_kpi_laba.py` (+ `--kontrol`) | paket KPI laba (owner 24 Nov 2026): 67 skenario kotak pasir + 19 statis — per jenis menutup ke laba kotor, laba usaha → laba bersih (identitas), PPh tidak dobel, saran harga & mark-up, GMROI, siklus uang, target harian, kas minimum, nota terbesar, bon kg, batas HPP tegas >, hari bayar pemasok, cek gudang = rules v19, lama pesanan, Dasbor = angka yang sama; 37 kontrol |
| `alat-uji/uji_belanja_tutup_buku.py` (+ `--kontrol`) | siap 2027 · P4: Harga & Pemasok › Belanja sebelum = sesudah tutup buku (pemasok di truk, harga & tanggal per merek, muatan, saran, Pakai saran & WA, status pesanan, kartu pemasok) — juga sesudah kunci & arsip setengah jalan (bagian pemasok), kedatangan 2027 menang, susulan 2026 dihitung sekali, ringkasan lama tanpa pemasok tetap terbaca, Batalkan, tutup buku 2027 membawa ringkasan 2026, bentuk Firestore; sanggahan: id kedatangan & pesanan berupa angka seperti di toko (ejaan pemasok yang berganti, susulan di antara pesanan & kedatangan), kedatangan Januari dicatat sebelum kunci = HANYA Stok beras beda + kalimat prosedur (statis), langkah Kunci latihan memeriksa ringkasan tahun & kunci sungguhan menolak isian yang ditolak server + layar Uang (statis); 22 kontrol (satu mematikan penggabungan); `--cadangan=<cadangan lokal>` (atau `UJI_CADANGAN`) + nota & pesanan tiruan + latihan Kunci, dilewati di CI |

Membuka mesin (HANYA atas perintah owner): sunting `js/mesin/beku.js` / `pembantu.js` langsung → `python3 alat-uji/beku2.py --catat` → sebut di pesan
commit mesin/pembantu mana & kenapa. (Sampai 2 Okt mesin disalin ulang dari `index.html` oleh `pindah_mesin.py` — pensiun 3 Okt.)

## Perbaikan 27 Sep 2026 — JAM YANG TAMPIL (rinci karcis & cap waktu, PR #44)
- Baris rincian karcis kasir darurat membawa **jam karcis asli** (saat penjualan terjadi di kasir); jam merinci ada di `dirinciPada` (ISO/UTC).
  Penulisnya (`susunRinciDokumen`) sudah benar — cadangan 26 Sep: semua baris rincian jamnya = jam karcis. Yang salah TAMPILAN: daftar
  "Rincian hari ini" memajang jam MERINCI di sebelah nomor karcis. Sekarang: tanggal & jam karcis + "dirinci HH:MM" terpisah, urut menurut
  kapan dirinci, hari = hari WIB.
- Cap waktu ISO (`dirinciPada`, `dikoreksiPada`, `pada`, `padaTolak`, …) DIGAMBAR lewat `jamSetempat` / `waktuSetempat` (`inti/format.js`) —
  jam dinding setempat (WIB di perangkat toko). **Jangan pernah** memotong string ISO (`slice(11, 16)`, `slice(0, 16).replace('T', ' ')`):
  itu memajang UTC, meleset 7 jam. Empat tempat lama sudah dibetulkan (jejak koreksi HPP adukan, kiriman bertahap, permintaan akses, tulisan
  ditolak). Penjaganya `alat-uji/uji_jam_tampil.py` (jsc di TZ Asia/Jakarta & UTC + penjaga statis + kontrol).
- `alat-uji/periksa_jam_rinci.py CADANGAN` — laporan pola jam baris rincian vs karcis asal + usulan koreksi (tidak menulis; bulan terkunci
  tidak diusulkan dikoreksi).

## Audit 39b no. 17 — katalog HP kasir yang ikut terbit harga lewat gerbang yang sama (1 Okt 2026, cabang `audit/39b-kksertakan-gerbang`)

Temuan: terbit harga (Harga › Terbitkan, varian baru, harga dari Stok) menambahkan katalog HP kasir ke kiriman yang sama lewat `kkSertakan` TANPA
gerbang `kkBolehTerbit` yang dipakai terbit otomatis. Kalau data di perangkat owner belum termuat penuh / masih salinan perangkat / katalog server belum
terbaca, katalog HP kasir bisa ditulis dari data yang bolong (sisa stok, bon, tuts merek salah) dan baru betul kalau perangkat owner tetap terbuka.
Tambalan: `firebase.js` `gerbangKatalog()` = SATU penilai (dipakai terbit otomatis), dipasang ke `katalog-kasir.js` lewat `kkPasangGerbang`;
`kkSertakan` berhenti bila gerbang tertutup atau tanpa penilai (kotak pasir, cadangan) — terbit otomatis menyusul begitu gerbang terbuka.
Tinjauan: kabar terbit harga dulu tetap berbunyi "katalog HP kasir ikut" walau katalog dibuang gerbang → `kkSertakanKiriman` (dipakai Harga › Terbitkan,
varian baru, harga dari Stok) mengganti kalimat itu dengan "BELUM ikut … (sebabnya) … menyusul".
Uji `uji_katalog_kasir.py` +2 (jsc: gerbang tertutup → katalog tidak ikut; statis: penilai terpasang & dipakai). Uji data toko katalog disesuaikan
cadangan 1 Okt (semua wadah aktif): buku khusus wadah tidak dijual dari HP kasir, harga liter pindah ke buku wadah — aturan wbSaringKatalogKasir.

## Audit 39b no. 31 — arahan titik kas menunjuk Tutup hari sistem baru (1 Okt 2026, cabang `audit/39b-teks-titik-kas-basi`)

Beranda dan Bon pemasok masih menulis "titik kas belum disetel di perangkat ini — setel di sistem lama". Sistem lama hanya-baca, dan titik yang disetel
di sana cuma tersimpan di satu perangkat. Kini: "titik kas belum ada — Tutup hari malam ini (Uang › Tutup hari) menyetelnya" (dokumen titikKas satu
untuk semua perangkat). Uji `uji_ringkasan_baru.py` +1 (pemeriksa kata di dua berkas), kontrol +1.

## Audit 39b no. 20 — Laporan menghitung NOTA, bukan baris (1 Okt 2026, cabang `audit/39b-nota-bukan-baris`)

Temuan: Harian, teks WA, 14 hari, per jam, minggu, enam bulan, tahun, dan rekap omzet Pajak menyebut `jumlahTrx` mesin (jumlah BARIS penjualan)
sebagai "nota" — satu nota berisi beberapa barang terhitung beberapa kali (20–47 % lebih besar dari nota sungguhan di data toko). Mesin beku tidak
diubah. Tambalan: `data/toko.js` `kunciNota` (grupNota / trxId / id — sama dengan pil Jual) + `jumlahNota(cocok)` atas penjualan yang masih berlaku;
semua "n nota" di `laporan-logika.js` & `pajak-logika.js` memakainya. Kartu "Nota yang rugi" & "Nota tanpa modal" menyebut "N baris (M nota)".
Uji `uji_laporan_baru.py` +1 (satu nota dua baris = satu nota di tujuh tempat), kontrol +2, kontrol lama "nota batal ikut" dipindah ke jumlahNota.

## Audit 39b no. 11 — "LAHIR BUKU" bukan pemasok (1 Okt 2026, cabang `audit/39b-lahir-buku-bukan-pemasok`)

Temuan: batch lahir buku khusus (buku wadah, karung belakang, karung sisihan, adukan — `wbDokLahir`, pemasok "LAHIR BUKU") tampil sebagai pemasok di
daftar pemasok, Buku bon, pil Bon lama, Rekap Bon; bon lama / kartu atas nama itu bisa dicatat → utang toko ke pemasok yang tidak ada. Tambalan:
`bon-pemasok-logika.js` `namaSistemPemasok` (STOK AWAL, TUTUP BUKU…, LAHIR BUKU; huruf besar/kecil sama) — `pemasokSungguhan` memakainya, bon lama
& kartu atas nama sistem ditolak dengan kalimat. Uji `uji_harga_baru.py` +1, kontrol +1.

## Audit 39b no. 10 — kartu HPP buku per ukuran hasil pisah (1 Okt 2026, cabang `audit/39b-hpp-buku-ukuran`)

Temuan: buku "Merek 25 kg" yang lahir dari PISAH stok (Stok › Cocokkan › pisahkan buku 25 kg) tidak punya kedatangan sendiri — kartu HPP memakai harga beli
terbaru 0: pembanding "bila dinilai harga beli terbaru" kurang senilai seluruh buku itu dan kartunya memajang penurunan modal palsu. Tambalan:
`stok-hpp-logika.js` `kartuHpp` — tanpa kedatangan sendiri → kedatangan terakhir INDUKNYA (`petaUkuran`, merek yang sama); tanpa pembanding sama sekali →
modalnya sendiri (beda 0), harga beli "belum ada" di layar Stok. Uji `uji_buku_ukuran.py` +1, kontrol +1.

## Audit 39b no. 13 — kertas "lihat hitungannya" tutup hari hanya menyebut uang laci (1 Okt 2026, cabang `audit/39b-rumus-laci-kantong`)

Temuan: `rumusLaci` menganggap SEMUA uang keluar hari itu keluar dari laci, sedangkan "seharusnya" (saldoKantong) memakai tempat yang disebut dokumennya
(brankas / rekening). Tiap ada uang keluar dari brankas atau rekening, Σ baris kertas ≠ seharusnya; angka seharusnya sendiri tetap benar. Tambalan:
`uang-logika.js` `kantongGerakan()` (aturan tempat yang sama dengan saldoKantong) dipakai `tutup-hari-logika.js` untuk masuk DAN keluar. Uji
`uji_uang_baru.py` +1, kontrol +1.

## Audit 39b no. 24 — potongan QRIS dikenali dengan SATU aturan (1 Okt 2026, cabang `audit/39b-mdr-satu-pengenal`)

Temuan: catatan potongan QRIS yang diketik tangan (tanpa tanda `mdr`, keterangannya "Potongan QRIS …") dikenali Kendali Biaya lewat kata, tetapi laporan
laba-rugi berkop hanya membaca tanda `mdr` — dokumen berkop menulis baris potongan QRIS lebih kecil dari yang sebenarnya (laba bersihnya tetap sama,
cuma salah baris). Tambalan: `uang-logika.js` `adalahMdr(h)` (tanda `mdr` ATAU keterangan berawal "mdr / potongan qris / potongan mdr") dipakai
`pilahHarian`, `laporan-logika.js` `lpMdrRentang` (kategori toko atau tokoDompet) dan `kendali-biaya-logika.js`. Uji `uji_laporan_baru.py` +1, kontrol +1.

## Audit 39b no. 25 — "belum dipilah" tidak lagi berarti dua hal (1 Okt 2026, cabang `audit/39b-belum-dipilah-dua-nama`)

Temuan: di layar Laporan kata "belum dipilah" dipakai untuk DUA hal — catatan uang keluar tanpa tujuan toko/karyawan (kartu "Laba kotor → ke mana",
dari catatan lama sebelum ada pilihan tujuan; tidak bisa dipilah ulang) dan catatan yang jenis biayanya tidak cocok kata kunci (Kendali Biaya; dibereskan
dengan memberi kata kunci). Owner yang membereskan satu tidak melihat yang lain berkurang (jalan buntu). Tambalan (kata saja; hitungan tidak berubah):
kartu laba kotor & buku hari ini Uang → "tanpa tujuan"; Kendali Biaya (cip, kartu, peringatan, baris catatan) → "jenisnya belum dikenali".
Uji `uji_kendali_biaya.py` +2 (peringatan + pemeriksa kata di `laporan.js`), kontrol +1; `uji_uang_karyawan.py` cap disesuaikan.

## Audit 39b no. 12 — tutup buku: uang yang tidak bisa dihitung bukan nol dan bukan "sama" (1 Okt 2026, cabang `audit/39b-tutup-buku-titik-kas`)

Temuan: kalau titik kas terakhir LEBIH MUDA dari 31 Des (mis. tutup hari 1–2 Jan sudah menyetelnya), uang per tempat pada 31 Des tidak bisa dihitung
(mesin tidak menghitung mundur dari titik). Empat baris uang lolos "sama" (tidak diketahui = tidak diketahui) dan jumlah harta & laba yang tinggal di
berita acara menjumlahnya sebagai nol — harta tertulis kurang seukuran kas (uangnya tidak hilang). Tambalan: `tutup-buku-logika.js` `barisBuku` —
jumlah harta & laba tinggal "belum bisa dihitung" (null) dengan kalimat tanggal titik kasnya; `bandingBuku` — baris tak terhitung bertanda "?" dan
KUNCI ditolak; teks berita acara menulis "tidak bisa dihitung", bukan Rp0. Cara mengunci tahun dalam keadaan itu = rancangan K6 (hitungan uang tutup
hari 31 Des) — belum dibangun, menunggu rancang ulang tutup buku sebelum Desember. Uji `uji_uang_baru.py` +1, kontrol +2.

## Tinjauan rantai laporan (no. 20 11 10 13 24) — tambalan (1 Okt 2026, cabang `audit/39b-rantai-laporan`)

Dua peninjau independen (uang; layar & uji). Yang ditambal:
- Tutup hari menghitung NOTA seperti Laporan & Jual (`ringkasHari.nota` = kunciNota; dokumen tutupHari tetap menyimpan `jumlahTransaksi` = baris,
  arti sistem lama, ditambah `jumlahNota`).
- "Nota bon" di kartu Laba & rekap WA = nota (`jumlahNota(cocok, saring)`), bukan baris. Hitungan tanpa modal dari mesin (baris) kini ditulis "baris
  tanpa modal" di Laporan & Kendali Biaya.
- (DITARIK sesudah tinjauan kedua) tutup hari yang mengurangi potongan QRIS yang diketik tangan: catatan ketikan lama tidak bertempat (dianggap laci),
  jadi tambalan itu membetulkan laba tapi menyalahkan saldo rekening. Kembali ke perilaku lama: potongan QRIS dicatat TUTUP HARI — jangan diketik
  di Uang keluar (catatan ketikan membuat laba hari itu terpotong dua kali).
- `adalahMdr`: kalimat biaya admin otomatis (bayar bon / pindah uang, "Biaya admin …") bukan potongan QRIS; kata harus utuh.
- Barang masuk menolak nama pemasok milik sistem (stok awal / tutup buku / lahir buku); `namaSistemPemasok` pindah ke `data/toko.js`.
- Daftar kartu HPP menulis "harga beli terbaru belum ada" (dulu Rp0/kg; panelnya sudah "belum ada").
- Uji: nota HP kasir (grupNota saja) & nota bon; sisi MASUK kertas laci; asap Laporan kini mencari cadangan di `_privat/` (audit 39b no. 46 untuk
  uji ini); syarat SENGAJA asap global diperketat (selisih potongan QRIS = catatan yang diketik, dihitung ulang dari cadangan; hitungan nota > 0 dan ≤
  baris) — sabotase "semua catatan = potongan QRIS" dan "jumlah nota 0" kini GAGAL.

## Pindah balik buku karung yang tertinggal (keputusan owner 1 Okt 2026, cabang `perbaikan/karung-tertinggal`)

Temuan di cadangan 1 Okt: 30 Sep beberapa karung di belakang wadah aktif "dikembalikan ke tumpukan" dengan kode LAMA (sebelum no. 5) yang tidak memindah
buku karung belakang balik ke buku mereknya. 6 buku karung yang karungnya sudah tidak ada masih berisi (total 167,8 kg); 2 karung yang lalu dibuka lagi
di tempat yang sama bukunya ikut memuat sisa itu (49,2 kg dan 14 kg; FAKTA dokumen: persis sisa pengembalian 02.11 yang tanpa pindah). Keputusan owner
(dua kali, 1 Okt): pertama "tertutup pindah otomatis, yang berdiri timbang dulu"; sesudah tinjauan putaran 2 (alur timbang melahirkan cacat TINGGI —
sisa lama tercatat lebih/susut lewat jalur isi ulang, hapus karung habis, kembalikan) → "PINDAH BALIK SEMUA", alur timbang khusus DIBUANG.
- `wadah-bernama-logika.js` `wbSisaKembaliLama` = sisa pengembalian lama sebagai FAKTA dokumen: pengembalian sebelum 1 Okt (karungIsi `dikembalikan`,
  `sisaSebelumKg` > 0) yang di kiriman yang sama (tanggal + jam + tempat) tidak disertai pindah buku balik, dikurangi pembetulan `betulkanTertinggal`.
- `wbKarungTertinggal` (pemeriksa d2f3a29): tertutup — karungnya sudah tidak ada, buku ≤ sisa lama → SELURUH buku pindah (juga sesudah diambil isi
  ulang); berdiri — catatan tidak minus → pindah min(sisa lama, buku − catatan), buku tidak pernah di bawah catatan; karung yang sudah ditutup lagi
  dengan kode baru (dikembalikan / dihapus habis sejak 1 Okt) → sisa lama dianggap habis (tidak dipindah dua kali).
  `wbSusunPindahTertinggal`: SATU kiriman untuk semua (modal ikut; laba tidak berubah). Timbang karung sesudahnya lewat Cocokkan biasa.
- Cocokkan › Wadah literan: karung tertutup bersisa lama tidak dapat baris (diisi 0 = susut padahal berasnya di tumpukan); timbangan karung berdiri
  bersisa lama DITOLAK: "pindah balik dulu". Kalimat selisih wadah (layar Jual): tertutup/berdiri → pindah balik, lainnya → Cocokkan.
  Papan Kapur menulis pengembalian & pembetulan sebagai itu sendiri (dulu "takar wadah").
- `stok.js` Stok › Wadah literan: kartu "Buku karung yang tertinggal" — satu tombol dua ketukan, owner saja (`tombolLuarKisi`). Nama keadaan `ttg*`
  (`kt*` sudah dipakai layar Kantong — bentrok itu melahirkan pemeriksa CI `alat-uji/periksa_penangan_ganda.py`, yang juga membaca peta kedua
  `Object.assign(…, aksiPanelWadah(…))` dan keadaan awal; dua `tombolMati` kembar identik dibuang, versi panel yang selama ini menang).
- Yang BELUM dijaga (catat): menghitung tumpukan (Cocokkan › Tumpukan) SEBELUM tombol ditekan akan mencatat beras itu "lebih", lalu tombol memindahnya
  lagi → tekan tombolnya dulu. Ketuk dari SATU perangkat (dua perangkat bersamaan = dua kali pindah; id dokumen acak).
- Σ nilai stok bisa bergeser sedikit saat pindah balik ke merek yang sudah terjual (rata-rata modal mesin) — keputusan owner no. 42; laba tetap.
  Data toko 1 Okt: 8 karung, 231 kg; geser nilai kecil (di bawah batas asap), laba tetap (asap uji_wadah_satu_buku).
  Itu cara rata-rata (saklar FIFO mati). Saklar FIFO nyala (toko sejak 11 Okt; buku wadah ikut sejak SBW-3, 8 Des) = pindah masuk jadi lapisan baru, Σ nilai
  stok tidak bergeser — kecuali buku minus / pindahan bertanggal mundur (`docs/peta-wadah-satu-buku.md` §8.5 butir Nilai stok).
- Uji `uji_wadah_satu_buku.py` blok 12t (tertutup, hanya sisa lama, berdiri, keadaan sebelum tombol ditekan, Cocokkan & kalimat, Papan Kapur) + asap data toko; kontrol +11;
  `uji_cocokkan_terpisah.py` asap membereskan kartu dulu sebelum mencocokkan semua wadah.

## Audit 39b no. 19 (versi 2) — "omzet" satu arti di SEMUA layar: penjualan − uang retur (1 Okt 2026, cabang `audit/39b-omzet-satu-arti-v2`)

Keputusan owner 9 Sep: uang kembali SELALU mengurangi omzet. Versi 1 ditarik karena baru separuh layar yang pindah (Jual tidak sepakat lagi dengan
Tutup hari). Versi 2 sekaligus:
- `data/toko.js` `returUangPerHari()` — rumus mesin laba (`uangKembaliRetur`), per tanggal + jam.
- Ringkasan: angka besar, hari/minggu/bulan/tahun, sel hari, sel per JAM dan jendela 15/60 menit (retur dikurangkan di jamnya), pembanding jam segini;
  hari/jam yang minus digambar tipis (bukan NaN) dan angkanya "−Rp 125.000". Kunci nota = `kunciNota`.
- Jual "Hari ini": omzet bersih; per cara bayar tetap PENJUALAN dan kartu menulis "retur −Rp…" (dokumen retur tidak punya cara bayar) → Σ menutup.
- Laporan Harian: pemilih 14 hari = rekap harinya; di bawah petak Tunai/QRIS/Bon tertulis "penjualan − uang retur = omzet" bila ada retur.
- Tutup hari (kertas & WA): hari dengan retur → "Penjualan · N nota", tunai/QRIS/bon baru, "retur & refund −Rp…", "Omzet (sudah dikurangi retur)";
  hari tanpa retur tetap "Omzet · N nota". Dokumen `tutupHari.omzet` TETAP penjualan (dibaca sistem lama: "lawan kemarin" & WA lama).
- Menu › Lokasi: omzet hari & bulan per lokasi dikurangi retur lokasi itu (retur tanpa lokasi = lokasi utama).
- Label: "Penjualan QRIS" (Kendali Biaya), rasio bukti QRIS "dari Rp … penjualan" (Menu › Tanya).
- Uji: Ringkasan +3, Jual +1, Laporan +1, Tutup hari +1, Lokasi +1; asap Ringkasan & Riwayat dibanding mesin laba; kontrol +9.
- Tinjauan independen (3 agen, tanpa Chrome) → dibetulkan: pembanding "kemarin jendela ini" (skala Menit) ikut dikurangi retur kemarin;
  menit yang punya nota tetap titik/sel walau returnya lebih besar (Σ sel 60 menit = angka 60 menit); tanpa adegan (kurangi gerakan) yang
  dirayakan = kenaikan SUNGGUHAN Hari ini (nota tukar membawa retur); Menu › Lokasi "belum ada" menurut ada-tidaknya nota (omzet Rp0/minus
  karena retur tetap ditulis); kertas Tutup hari: "Retur & refund" sejajar "Penjualan" & "Omzet" (bukan anak Penjualan); angka SEBELUM retur
  di Laba & laba-rugi berkop bernama "Penjualan terhitung" — "Omzet terhitung" hanya angka sesudah retur (Banding). Uji +8, kontrol +14.
  Tidak diubah: Kendali biaya "omzet nyata / hari" = ber-HPP (dasar yang sama dengan impas/hari, sengaja).

## Audit 39b no. 21 — batas sekali kirim akun bukan-owner dihitung per DOKUMEN, bukan per baris (cabang `audit/39b-pagar-dokumen-staf`)

Laten: 0 akun staf; data toko 1 Okt — 8 wadah sudah aktif, resep 1 merek (literan = 1 baris, isi ulang resep 2–4 catatan). Dulu: batas 7 baris nota
mengira ≤ 2 dokumen per baris, padahal literan dari wadah campuran yang BELUM aktif = satu baris penjualan per merek asal (6 merek × 3 baris = 18 →
ditolak pagar umum saat SIMPAN, sesudah berasnya diberikan); panel − / + takar di wadah aktif 6 merek dengan karung belakang baru = 20 catatan →
ditolak dengan kalimat "pecah jadi dua nota" di panel takar.
- `akses.js` `batasDokumenKirim(akun)` = 17 (pagar 18 − baris jejak), owner 0. Layar menyerahkannya ke logika sebagai `s.batasDok`: `jual.js` `SB()`
  (nota) & panel isi ulang (`keranjang: SB`), `stok.js` `keranjangJual()` (panel di Stok).
- `jual-logika.js` `alasanBatasDokumen(s, keranjang)` = jumlah dokumen `susunNotaDokumen` yang sama — dipanggil di `masukkan` (baris yang membuat
  nota kelewat ditolak saat DITAMBAH) dan `alasanTolak` (keranjang dari antrean / bayar sebagian / pesanan). `susunTakarWadah`: isian > batas
  ditolak dengan kalimat takar ("catat dua kali …"), dua cabang (wadah aktif & belum).
- Pagar umum `periksaKiriman`: kiriman tanpa penjualan berakhir "catat dalam dua kali" (bukan "nota").
- Uji: `peta_akses.py --kiriman` bagian 6 (nota wadah campuran 6 merek di tiap cara bayar × pesanan, alasanTolak keranjang membesar, takar 6 merek
  ditolak / 5 merek diukur 18/20, owner tanpa batas, kalimat pagar umum) + statis SB / panel / keranjangJual; `kirim()` menghitung SEMUA penolakan
  pagar umum (dulu hanya kalimat "nota"); kontrol +9. `uji_akses_baru.py` +1 (batas dokumen & kalimat), kontrol +2.

## K1 · Kunci bulan 2026 ditunda sampai tutup buku 2026 (keputusan owner 1 Okt 2026, cabang `audit/k1-tunda-kunci-2026`)

Kunci bulan berbentuk awalan: mengunci September 2026 ikut mengunci semua bulan sebelumnya (sampai 2022). Tutup buku menulis saldo pembuka
bertanggal lama (piutang ikut tanggal utang tertua, bon pemasok ikut tanggal bon) dan menghapus catatan tahun lama ke arsip — semuanya jatuh di bulan
terkunci dan pasti ditolak server, jadi tutup buku 2026 mustahil begitu satu bulan 2026 dikunci. Owner memilih **A**: kunci bulanan mulai Januari 2027.
- `data/kunci-periode.js` `KP_KUNCI_MULAI = '2027-01'`; daftar periksa Kunci bulan punya butir ⛔ pertama "Kunci bulan dimulai Januari 2027" — bulan
  sebelumnya tidak bisa dikunci (kalimat sebabnya di layar). `K.kunciMulai` / `uji.kunciMulai` = jalan pintas uji saja.
- Beranda tidak lagi menyuruh mengunci bulan 2026; peringatan pajak bulan 2026 menyebut "masih bisa bergeser sampai tutup buku 2026".
- Untuk 2027: pembuka bertanggal 1 Jan + arsip tanpa hapus (pilihan C) dirancang di putaran sendiri.

## Tutup buku bertahap (rancangan Okt 2026; owner 1 Okt: "atur saja dengan semestinya; lolosin dulu 18 nama yang berhutang")

Batas 18 pemeriksaan kunci per kiriman TETAP. Saldo pembuka tidak lagi ditolak bila > 18 — dipecah (`kunci-periode.js kpPotong`, aturan yang sama dengan
penjaga pusat). Cadangan toko 1 Okt dihitung seolah 5 Jan 2027: 57 dokumen pembuka, 24 pemeriksaan (19 nama berutang + 4 bon pemasok + titik kas 31 Des)
→ 2 kiriman (18 + 6). Batalkan juga dipecah (dulu satu kiriman 23+ → ditolak penjaga, tutup buku tak bisa dibatalkan).
- **Urutan**: kiriman 1 = berita acara `tutupBukuAcara/{tahun}` status **`berjalan`** (rencana: daftar kiriman + id; dokumen pembuka lengkap; tanpa
  pemeriksaan) + potongan pembuka pertama · kiriman berikutnya = potongan pembuka · kiriman TERAKHIR = + **penanda**: titik kas 31 Des · `pengaturan/tutupBuku`
  · berita acara `terkunci`. Satu kiriman saja (≤ 18) = sama dengan dulu (tanpa `berjalan`). Lalu arsip per 18 seperti dulu.
- **Tahun lama utuh sampai penanda**: `data/toko.js pembukaBerlaku` — saldo pembuka tahun yang berita acaranya `berjalan` / `membatalkan` / `dibatalkan`
  TIDAK terlihat mesin (9 `ambil*` koleksi pembuka) dan era (`bkEra`, `ssEraTutupBuku`). Pembuka sistem lama (tanpa berita acara) & yang terkunci/selesai
  tetap terlihat. Tanpa berita acara seperti itu `ambil*` mengembalikan larik yang sama (asap global laporan byte-sama dengan main).
- **Lanjut** (`lanjutBuku`): kiriman yang belum masuk saja (dokumen pembukanya belum ada menurut id; kiriman penanda = berita acara belum `terkunci`), isi & id
  sama dari berita acara — hanya dari perangkat yang memulainya (putaran 4). Ditolak bila 12 baris 31 Des berubah sejak mulai (`bkBerubah`). Mulai baru ditolak selama ada yang `berjalan`
  / `membatalkan` atau pembuka sisa percobaan yang dibatalkan (`bkTertunda`).
- **Kemajuan** (`kemajuanBuku`): pembuka n dari N kiriman (tahun MASIH TERBUKA) · arsip m dari M (angka DOBEL sampai habis) · selesaikan · batal. Pita di
  atas K6 dengan lanjutkan / batalkan (dua ketukan) / unduh cadangan sesudah · selesai. Langkah 7 memakai tahun yang TERKUNCI (dulu tahun layar = tahun
  berikutnya → "Kunci tahunnya dulu", berita acara tak pernah selesai).
- **Batal** (`susunBatal`): kiriman 1 = berita acara `membatalkan` (+ era & titik bila sudah terkunci) + potongan tarik pertama; lalu tarik sisanya, kembalikan
  arsip, `akhir` = `dibatalkan`. Titik kas dikembalikan hanya bila titik sekarang masih titik 31 Des tulisan tutup buku itu.
- **Titik kas tahun** (`titikTahun`): titik kas sekarang bila ≤ 31 Des; kalau tutup hari Januari sudah memajukannya → kolom **`titik`** dokumen `tutupHari`
  terakhir ≤ 31 Des (ditulis tiap tutup hari sejak rancangan ini = isi tempat uang sesudah tutup). Titik kas 31 Des ditulis HANYA bila patokan belum melewati
  31 Des; titik Januari (hitungan fisik lebih baru) dipertahankan. `saldoKantong(sampai, titikPakai)`, `barisTahun(tahun)`.
- **Periksa ulang** (`periksaUlangBuku`, ganti `sesudahHidup`): 12 baris pada HARI tutup buku dimulai (disimpan di berita acara) sebelum vs sesudah kunci & arsip
  — dulu 1 Jan vs 31 Des, penjualan 1 Jan membuat stok & laci "tidak sama" palsu.
- Penulis: `tulisDokumen(…, { tunggu: true })` → `firebase.js tulisBerkas` menunggu pengakuan server (30 detik), bukan 1,5 detik.
- Uji `uji_tutup_buku_bertahap.py` (+ `--kontrol`, CI): 30 skenario + 4 statis, 17 kontrol, asap data toko; `uji_uang_baru.py`, `uji_kunci_periode.py`
  (asap: 2 kiriman 18 + 6), `peta_akses.py --kiriman` (25 nama → 2 tahap) disesuaikan. Rules TIDAK berubah.
- BELUM: arsip yang menghapus vs bulan terkunci (K1) — keputusan owner; cadangan yang diunduh di tengah tutup buku membawa pembuka setengah (jangan dipulihkan
  lewat sistem lama).
- **Syarat §8 (tinjauan 1 Okt) dibereskan** — rincian `docs/rancangan-tutup-buku-bertahap.md` §9: pembuka ber-`bertahap` terlihat hanya bila batch PENANDA
  (`penandaBuku`, koleksi yang staf baca) ada → HP staf = HP owner di tiap titik putus (rules tidak berubah); Lanjutkan menilai titik kas saat kirim, memecah
  ulang sisa dengan jam sekarang, dan menyegarkan patokan periksa ulang; tulisan yang masih menunggu server (`toko.js dokTertunda`, diisi `firebase.js`) =
  fase `tunggu`; "selesai" menjalankan periksa ulang (beda = ketukan kedua); kalimat berhenti dari `kabarBerhentiBuku`; tanggal pembatalan lama dibuang saat
  mulai baru; daftar periksa Kunci bulan punya butir ⛔ `tutupBukuTuntas`. Uji N1–N9 di `uji_tutup_buku_bertahap.py`.
- **Putaran 3 (tinjauan + sanggah sesudah §9) dibereskan** — rincian `docs/rancangan-tutup-buku-bertahap.md` §10: arsip berhenti bila tahun itu dibatalkan
  dari perangkat lain (potongan yang terlanjur pindah dikembalikan, pembatalan membaca arsip ulang); tombol pita mati sungguh mati; hasil periksa ulang
  dibekukan saat arsip habis (`periksaArsip`); "belum bisa dihitung" ≠ TIDAK SAMA; penanda tahun lalu diarsipkan paling akhir; `terkunci` dengan pembuka
  kurang = fase `rusak` (batalkan); Lanjutkan & Batalkan hanya dari data server (`toko.js koleksiDariCache`); hapus yang menunggu server = fase `tunggu`
  (`setelHapusTertunda`); satu satuan pita / kalimat / Lanjutkan (saldo pembuka, "kiriman lanjutan i dari n"). Uji P3-… di `uji_tutup_buku_bertahap.py`.
- **Putaran 4 (owner 1 Okt: SATU PERANGKAT SAJA)** — rincian `docs/rancangan-tutup-buku-bertahap.md` §11: berita acara mencatat PEMEGANG (perangkat yang
  memulai); Lanjutkan, Batalkan, lanjut arsip, periksa ulang & selesai hanya dari pemegang (`bkBukanPemegang`, satu tempat di logika); perangkat lain melihat
  keadaan saja + tombol **ambil alih** (`susunAmbilAlih`: tersambung & data dari server, antrean kosong, berita acara diam ≥ 60 menit, pemegang tidak
  berdenyut 15 menit, dua ketukan dengan kalimat peringatan); arsip membaca status sesudah potongan terakhir juga; hasil beku periksa ulang di
  `pengaturan/periksaArsip<tahun>` tanpa status, bertanda percobaan; lembar K6 sesudah kunci memakai kalimat pita, sisi mesin yang tak terhitung "?".
  Pembatalan lanjutan dari `dibatalkan` dipegang perangkat yang memulainya. Kiriman yang tertahan di perangkat lain tetap bisa mendarat belakangan (sekarang
  lewat jalan MULAI — kiriman pertama yang tertahan sebelum server mengenal pemegangnya — atau ambil alih) — penangkal sungguhan = rules, TUGAS OWNER.
  Uji P4-… di `uji_tutup_buku_bertahap.py` (110 lulus, 85 kontrol berbunyi).
- **TRV6-EKOR-1 (2 Okt, owner: "Tambal sekarang")** — ekor pembatalan (`uang.js jalankanBatal`: kembalikan arsip → baca ulang → kembalikan sisa →
  `dibatalkan`) berhenti bila tutup buku tahun itu diubah perangkat lain (`pulihBerhentiBuku`); potongan yang membuatnya berhenti diarsipkan lagi hanya bila
  percobaan lain terkunci / selesai (`pulihBalikBuku`). Rincian `docs/rancangan-tutup-buku-bertahap.md` akhir §11. `uji_tutup_buku_bertahap.py`: 123 lulus,
  102 kontrol berbunyi.

## CSP /baru/ (keputusan owner 1 Okt 2026: "Pasang"; temuan HawkScan)

`<meta http-equiv="Content-Security-Policy">` di `baru/index.html`, sebelum script & stylesheet pertama: `default-src 'self'`; script dari sendiri +
`www.gstatic.com` (SDK Firebase) + HASH script sebaris (tanpa `'unsafe-inline'`); gaya sendiri + `'unsafe-inline'` (atribut style di templat) + Google Fonts;
koneksi HANYA Firestore & Auth Firebase; `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`. Ubah script sebaris → `python3 alat-uji/uji_csp.py --pasang`.
Templat layar TIDAK boleh memakai `on…="…"` / `javascript:` (diblokir) — tetap `data-aksi`. Pensiun `kasir.html` sudah mendarat (3 Okt 2026); CSP
**kasir darurat** juga sudah (kasir-v32, bagian "CSP kasir darurat" di akhir berkas). Nomor versi `kasir-v*` kini dipegang kasir
darurat, `sw-kasir.js`, dan `KK_VERSI_KASIR_TERBARU`. Pengalih `index.html` & `kasir.html`: CSP `default-src 'none'` tanpa script (`uji_csp.py`).

## Audit 39b no. 40 — bulan sebelum awal buku tampil, tidak dijumlah sebagai rugi (2 Okt 2026, cabang `paket/39b-keputusan-36-45`)

Keputusan owner 30 Sep: Juli (sebelum awal buku) tetap tampil, dengan keterangan. Dulu laba-rugi berkop 3/12 bulan, Σ Tahunan dan tren Biaya menghitung
biaya Juli (tagihan bulanan + uang keluar, tanpa satu nota pun) sebagai bulan rugi. Sekarang: `laporan-logika.js` `lpAwalBuku()` (bulan catatan pertama) +
`lpKetSebelumBuku()`; laba-rugi berkop dijumlah sejak bulan awal buku dengan baris "Jul 26 · sebelum awal buku — tidak dijumlah" (tanpa angka) dan
catatan yang menyebut biayanya; `rekapTahun` menandai `sebelumBuku` (baris Tahunan "sebelum awal buku · biaya … · tidak dijumlah", Σ "bulan sejak awal
buku", pita keterangan); `trenBiaya` menandai `sebelumBuku` (batang tidak merah, kalimat di kaki). Arus kas, neraca, rekap omzet (sudah "absen") dan mesin
beku tidak diubah. Uji `uji_laporan_baru.py` +2, `uji_kendali_biaya.py` +2 (satu pemeriksa kata di `laporan.js`), kontrol +7.

## Audit 39b no. 45 — tulis ulang kiriman ditolak membawa pencatat asli (2 Okt 2026, cabang `paket/39b-keputusan-36-45`)

Keputusan owner 30 Sep: jejak pencatat asli wajib ikut saat kiriman ditolak ditulis ulang owner. Dulu Menu › Sistem › Perangkat › "tulis ulang atas
nama owner" membuang `oleh`/`olehUid`, jadi riwayat, struk ("Dilayani …") dan jejak menyebut owner. Sekarang `antre-lokal.js` `susunTulisUlang()`
membiarkan kolom pencipta (`oleh`, `olehUid`, `perangkat`, `lokasi`) dan menambah `pencatatAsli` {nama, uid, peran, perangkat, jam kirim} di tiap
dokumen beratribusi (katalog kasir apa adanya; yang sudah punya tidak ditimpa); owner tercatat sebagai penulis ulang di `diubahOleh*`, dan baris jejaknya
(`jejakTulisUlang`) berbunyi "… · ditulis ulang owner, pencatat asli <nama> (<peran>)". Juga berlaku untuk "catat ulang bertanggal hari ini". Rules v6
tidak diubah (tulisan owner tidak dibatasi kolomnya). Uji `uji_akses_baru.py` +4, kontrol +7.

## Audit 39b no. 38 — selisih laci = baris "Lebih/kurang kas" di laba (2 Okt 2026, cabang `paket/39b-keputusan-36-45`)

Keputusan owner 30 Sep: selisih laci tutup hari (lebih +, kurang −) masuk LABA sebagai baris sendiri. Dulu selisih hanya menggeser kas (titik kas dipasang
dari hitungan fisik) tanpa jejak di laba/neraca. Mesin beku tidak diubah: `uang-logika.js` `ugLebihKurangKas(dari, sampai)` (Σ `selisihLaci`/`selisih`
tutupHari + riwayat tutup ulangnya; tidak bisa dihitung = 0) dan `ugLabaBersih()` = `hitungLabaBersihRentang` + baris itu (`labaMesin` = tanpa selisih).
SEMUA pemakai laba bersih membacanya dari sana: Laba (tangga + diterima tunai), Ke mana laba kotor, laba-rugi berkop (+ kalimatnya), Banding, Mingguan,
Tahunan, inti Bulanan, neraca (laba kumulatif ikut → beda "belum terjelaskan" bergeser sebesar itu), Biaya (tangga & "menutup"), Menu (laci Laporan,
"Bulan ini toko untung berapa?"), batas aman ambil pribadi, potret kunci bulan. Baris "Lebih/kurang kas" hanya digambar bila bukan nol. Tetap: titik
impas Biaya = margin lawan biaya (`labaMesin`; lebih/kurang kas bukan biaya); lembar tutup hari ("Laba hari ini", dasar sisihan) = laba SEBELUM selisih
laci — selisih malam itu sudah punya barisnya sendiri di rekap. Sistem lama (hanya-baca) tetap laba mesin. Uji: `uji_laporan_baru.py` +4,
`uji_uang_baru.py` +2 (+1 SENGAJA: laba hari ini sesudah tutup KURANG 30.000 = 44.600, dulu 74.600), `uji_kendali_biaya.py` +2, `uji_menu_baru.py` +1,
`uji_kunci_periode.py` +1, asap toko `uji_uang_karyawan`/`uji_kendali_biaya`/`uji_laporan_baru` = mesin + selisih (dihitung ulang dari tutupHari);
ASAP GLOBAL `uji_wadah_bernama.py`: perubahan SENGAJA "no. 38" (geser = selisih laci per bulan, dihitung ulang dari cadangan); kontrol +20.

## Audit 39b no. 39 — margin bon kembali ke "diterima tunai" saat bonnya dibayar (2 Okt 2026, cabang `paket/39b-keputusan-36-45`)

Keputusan owner 30 Sep: margin bon lama dikembalikan ke "diterima tunai" saat bon dibayar. Dulu Laporan → Laba memotong margin nota bon bulan itu
dan tidak pernah mengembalikannya, jadi angka itu selalu di bawah laba yang sudah jadi uang. Sekarang `laporan-logika.js` `lpMarginBonLepas(dari, sampai)`:
margin bon DITAHAN sampai bonnya tertutup, dengan urutan potong yang sama dengan buku bon (`hitungPiutang` / `rincianBelumLunas`: bon TERTUA dulu, uang
lebih menunggu bon berikutnya, bon & pembayaran di hari yang sama = bon dulu); bon yang baru dibayar sebagian melepas marginnya sebanding. Diterima tunai
= laba bersih − margin nota bon bulan itu + margin bon yang dibayar bulan itu (bon bulan itu sendiri yang sudah dibayar ikut) + margin bon yang dihapus
bukunya (laba bersih sudah memotong seluruh nilai bon; disebut terpisah di panel). Panel "Syarat diterima tunai" menyebut semua komponennya. Laba bersih,
margin, omzet, neraca & mesin beku tidak berubah. Uji `uji_laporan_baru.py` +3 (lintas bulan Agu → Sep, uang lebih, hapus buku; 2 angka lama diubah
SENGAJA: Sep kotak pasir kini + 7.267) + pemeriksa kata panel, kontrol +8; ASAP GLOBAL `uji_wadah_bernama.py`: perubahan SENGAJA "no. 39" (margin yang
lepas per bulan dihitung ulang dari cadangan; didaftarkan sebelum no. 38).

## Audit 39b no. 36 — paket bank: kas bulan final dari hitungan tutup hari akhir bulan (2 Okt 2026, cabang `paket/39b-keputusan-36-45`)

Keputusan owner 30 Sep. Dulu neraca & arus kas bulan FINAL memakai `kasPada` dari titik kas sekarang — selalu lebih muda, jadi kasnya "—" dengan
kalimat salah "titik kas belum disetel", dan paket bank tetap mencetaknya. Sekarang `laporan-logika.js` `lpKasAkhirBulan(key)`: kas akhir bulan final =
kolom `titik` tutup hari TERAKHIR di bulan itu (+ catatan uang sesudahnya sampai akhir bulan, `saldoKantong`); neraca & arus kas berkop bulan final
(Dokumen → laporan berkop, paket bank) memakainya, kas awal arus kas = hitungan akhir bulan sebelumnya. Tanpa hitungan itu: "Kas akhir <bulan> belum bisa
dihitung — tidak ada tutup hari di <bulan>". Paket bank ditahan bila salah satu dokumennya menolak. Bulan DRAF, layar Neraca per tanggal & mesin beku
tidak diubah. Uji `uji_laporan_baru.py` +4 (1 lama dipindah ke kotak bertutup hari), kontrol +9 (1 lama disesuaikan).

## Audit 39b no. 37 — retur nota BON memotong bon (2 Okt 2026, cabang `paket/39b-37-retur-bon`)

Keputusan owner 2 Okt: "37 buka" — mesin beku boleh diubah HANYA untuk retur nota bon. Dulu nota BON tidak bisa diretur di /baru/ (retur ketik tangan
mengeluarkan uang laci padahal bonnya belum dibayar) dan mesin `hitungPiutang` melewati mutasi piutang bertipe lain diam-diam.
- Mesin beku `hitungPiutang` (diubah di `index.html`, disalin `pindah_mesin.py`, sidik `beku2.py --catat` = pembekuan ulang yang disengaja, hanya mesin
  ini): mutasi piutang `tipe: 'retur'` mengurangi sisa seperti pembayaran (bon tertua dulu, umur bon ikut), kolom `retur` sendiri — bukan uang (kas &
  buku kas menyaring `bayar`), bukan rugi. Neraca, saldo tutup buku, KR1 & katalog kasir ikut sendiri. Pembantu `uangKembaliRetur` + `potongBon`: laba &
  semua omzet mengurangkannya; kas (`hitungArusKasInti`, `daftarGerakanKas`) membaca `nominalRefund` langsung → tidak bergerak.
- Jual → Retur (owner saja): nota bon bisa ditunjuk (`retur-logika.js` `rtDasarRetur` = aturan `rtDasarNota` atas salinan baris bercara bayar tunai;
  `rtDasarNota` tidak diubah). SATU kiriman: `retur` {penyelesaian `potongBon`, nominalRefund 0, `potongBon`, `namaPelanggan`, `piutangMutasiId`} +
  `piutangMutasi` {tipe `retur`, nominal, `returId`, `notaAsalId`} (+ karantina bila rusak); barang utuh kembali ke stok. Pembulatan bon ikut dipotong saat
  sisa baris nota kembali semua. Tukar langsung ditolak (retur dulu, lalu jual penggantinya). Melebihi sisa bon / bon sudah lunas → DITOLAK dengan kalimat,
  sama dengan bayar & hapus buku: kelebihan bayar (no. 4) tetap hanya uang pelanggan sungguhan; bon lunas → retur ketik tangan bila uangnya dikembalikan.
- Layar: Pelanggan → Bon (rincian, Buku bon, riwayat "barang kembali (retur), bon dipotong"), Kartu Piutang ("− retur"), Riwayat (nota bon bisa diretur),
  "diterima tunai" (`marginDiretur`, hanya ada bila bukan nol), `pecahLebih` tahu retur, kalimat retur Laporan tanpa kata "uang". Rules v6 tidak diubah.
- Uji: `uji_laporan_baru.py` +15 (sebagian / penuh / rusak / melebihi / lunas / kelebihan bayar sesudah retur: sisa, bon tertua dulu, KR1, katalog, saldo
  tutup, neraca, kas tetap, laba, stok, diterima tunai, Kartu Piutang, Bon) + pemeriksa kata panel, kontrol +18 (3 jangkar lama disesuaikan);
  `uji_jual_baru.py` +2 (1 lama dibalik SENGAJA: nota KREDIT kini bisa), kontrol +4 (1 lama diganti); `uji_akses_baru.py` +1 (staf ditolak), kontrol +1;
  `uji_riwayat_penjualan.py` 1 dibalik SENGAJA, kontrol +1; `uji_pelanggan_baru.py` 1 jangkar kontrol; `peta_akses.py` mendaftarkan `susunReturBon`.
  Cadangan 1 Okt: 0 retur nota bon, 0 mutasi retur → ASAP GLOBAL byte-sama (tanpa perubahan SENGAJA baru).

### Tinjauan no. 37 (2 Okt 2026) — satu putaran tambal, satu commit per cacat
- U37-U1 (+ MM6): nota / karcis BON yang barangnya sudah kembali lewat retur nota bon (dokumen `retur` ber-`potongBon` yang `notaAsalId`-nya baris itu) DITOLAK
  dibatalkan — "Batalkan nota barusan" (`susunPembatalan`) dan Karcis kasir (`susunBatalKarcis`), kalimat dari `retur-logika.js` `tolakBatalReturBon`. Dulu
  pembatalan mencabut bonnya, tetapi retur & mutasi piutang tipe `retur` tetap tinggal: bon jadi minus dan terbaca "kelebihan bayar — uang pelanggan dipegang
  toko", bon berikutnya orang itu terpotong diam-diam. Retur uang kembali (nota tunai) tidak disentuh. Uji `uji_jual_baru.py` +1, kontrol +3.
- U37-U2: kalimat tolak retur nota bon membedakan PEMBAYARAN dari HAPUS BUKU (`retur-logika.js` `tutupHapus`, dari `bayar` / `dihapus` mesin
  `hitungPiutang`): bon yang dihapus buku ditulis "sudah DIHAPUS BUKU (Rp…), bukan dibayar" — tidak lagi "sudah dibayar", dan tidak menyuruh owner
  mengembalikan uang laci lewat retur ketik tangan untuk barang yang tidak pernah dibayar; bon yang ditutup keduanya menyebut keduanya dan membatasi uang
  kembali sebesar yang memang dibayar. Penolakannya sendiri tidak berubah. Uji `uji_laporan_baru.py` +3, kontrol +2 (1 jangkar lama disesuaikan).
- U37-U3: kalimat tolak "melebihi sisa bon" (bon sebagian dibayar) tidak lagi menjanjikan jalan yang tidak bisa diikuti — bagian yang sudah dibayar hanya
  disarankan lewat retur ketik tangan bila kelipatan setengah karung (kemasan: per unit), dengan peringatan bahwa catatan ketik tangan TIDAK mengurangi nota
  itu (jangan diretur lagi — barang yang sama kembali dua kali); kg pecahan disebut batasnya apa adanya (`uangKembaliKetik`). Pembulatan bon yang sebagian
  sudah tertutup bayar: retur sisa baris nota memotong bon sebesar sisanya saja, bon jadi nol (`potongBulat`, lembar & kiriman satu aturan; dulu "paling banyak
  50,02 kg" untuk nota 50 kg, lalu Rp440 tertinggal). Batas yang disebut tidak bisa melebihi isi nota karena kasus itu kini diterima — tanpa penjepit. Tidak
  dibangun: mengikat retur ketik tangan ke nota (di luar paket). Uji `uji_laporan_baru.py` +4, kontrol +3.
- MM4: sisa bon lebih kecil dari satu satuan nota (1 unit kemasan / 0,01 kg) — kalimat tolak menyebut "sisa bon itu lebih kecil dari harga 1 unit nota ini
  (Rp…), jadi retur nota ini tidak bisa memotong bon" alih-alih "paling banyak 0 unit" (mengetik 0 ditolak). Cadangan 1 Okt: satu nota kemasan seperti ini,
  kini tanpa saran mustahil. Uji `uji_laporan_baru.py` +2, kontrol +1.
- MM3: nota bon milik pembeli yang bonnya sudah tertutup (lunas / dihapus buku) DITANDAI tak-bisa di daftar Retur dan lembarnya tidak menggambar "sisa bon
  Rp0, sesudah retur −Rp…" (`bonMasihAda` di `daftarNotaRetur` — satu `hitungPiutang` per daftar — dan `notaDitunjuk`), dengan kalimat yang sama dengan
  penolakan kiriman (`kalimatBonHabis`). Dulu baru ditolak sesudah kg, alasan, kondisi diisi. Riwayat penjualan tetap menawarkan "retur nota ini" (tanpa
  hitungan bon per baris); lembarnya langsung menyebut sebabnya. Cadangan 1 Okt: 11 dari 42 nota bon 60 hari kini ditolak di depan, 31 tetap bisa.
  Uji `uji_laporan_baru.py` +2, kontrol +1.
- U37-U4: rekap harian (Laporan › Harian, kartu rekap & teks WA) punya baris "Retur nota bon (bon dipotong)" = uang retur hari itu − refund kas
  (`laporan-logika.js` `lpReturBonHari`, dipakai `teksRekapHari` dan `barisRekap` laporan.js) — omzet = tunai + QRIS + bon − refund − retur nota bon menutup.
  Hanya tampil bila bukan nol (hari tanpa retur nota bon: teks byte-sama). Uji `uji_laporan_baru.py` +1 + pemeriksa kata kartu rekap, kontrol +3.
- MM5: mesin beku `hitungArusKasInti` (diubah di `index.html`, disalin `pindah_mesin.py`, sidik `beku2.py --catat` = PEMBEKUAN ULANG yang disengaja,
  keputusan owner 2 Okt "37 buka") — baris "Refund retur" menghitung kejadiannya tanpa retur nota bon (`potongBon`, rupiahnya memang sudah nol di refund):
  satu ekspresi `n`, rupiah tidak berubah. Retur lama tanpa `potongBon` dihitung persis seperti dulu. Uji `uji_laporan_baru.py` +1, kontrol +1.
- MM1: mesin beku `hitungPiutang` (PEMBEKUAN ULANG yang disengaja, keputusan owner 2 Okt "37 buka"; diubah di `index.html`, disalin `pindah_mesin.py`,
  sidik `beku2.py --catat`) — retur nota bon memadamkan NOTA ASALNYA dulu: mutasi retur membawa `notaAsalId`, bagian yang cocok dengan utang jual ber-`idTrx`
  sama dicatat di utang itu (`diretur`), sisanya (nota asal tak ada di buku orang itu / sudah habis) ikut bon tertua dulu bersama bayar & hapus buku. Umur
  bon (`tanggalTertua`, `umurHari`) dan saldo pembuka tutup buku ikut sendiri. Dulu retur memotong bon TERTUA: rincian, Buku bon, tagihan WA & umur menunjuk
  nota yang barangnya sudah kembali (cadangan 1 Okt: 2 dari 42 nota bon 60 hari berbentuk begitu). Pembaca di `bon-logika.js` (`rincianBelumLunas`, Buku bon)
  memakai nominal − `diretur`. Sisa total tidak berubah; data tanpa mutasi retur byte-sama. Uji `uji_laporan_baru.py` +3, 1 dibalik SENGAJA (A37: nota 15 Sep
  yang barangnya kembali kini tinggal 420.000, nota 10 Sep 500.500 — dulu 700.000 / 220.500), kontrol +3 (2 jangkar lama disesuaikan); `uji_pelanggan_baru.py` 1 jangkar kontrol (rincian FIFO) disesuaikan.
- U37-U5: "diterima tunai" (`laporan-logika.js` `lpMarginBonLepas`) — retur nota bon melepas margin NOTA ASALNYA dulu (mutasi retur membawa `notaAsalId`,
  sama dengan mesin, MM1), sisanya bon tertua dulu. Dulu margin yang dilepas diambil dari bon tertua: pelanggan bersaldo awal (margin 0) membuat diterima
  tunai turun seukuran margin barang yang kembali padahal tidak ada uang bergerak. Uji `uji_laporan_baru.py` +1, 1 dibalik SENGAJA (A37: margin dilepas
  20.000 = margin barang yang kembali, dulu 20.186 dari nota 10 Sep), kontrol +1.
- U37-U6: SISTEM LAMA (`index.html`, hanya-baca) — hitungPiutang sudah membaca retur, empat pembacanya ikut: `rincianBelumLunas` (tagihan WA sistem lama:
  nominal − `diretur`, sisa retur ikut yang tertua — Σ rincian = sisa mesin = rincian /baru/), riwayat lembar piutang (retur bertanda kurang, bukan +),
  kolam bulan ini (retur di keran keluar "barang kembali (retur nota bon)", bukan utang baru), panel "Belum tertagih" (rumus "− retur" menutup ke sisa).
  Bukan mesin beku. Uji `uji_laporan_baru.py` +1 (rincianBelumLunas index.html disalin apa adanya oleh uji) + pemeriksa kata tiga pembaca, kontrol +5.
- MM2 (sisa pembaca sistem lama di luar U37-U6, semuanya teks tampilan `index.html`): kepala lembar piutang menyebut "barang kembali (retur)" supaya
  utang − dibayar − dihapus − retur menutup ke sisa; daftar retur memajang retur nota bon sebagai "Bon dipotong Rp… (retur nota bon, tanpa uang)" (dulu
  "Tukar (selisih Rp0)"); linimasa menulis nilai potong bonnya (dulu "−0"); kartu laba menyebut "retur (uang kembali & bon dipotong)" (dulu "refund retur").
  Retur lama tanpa `potongBon` tergambar persis seperti dulu. Uji `uji_laporan_baru.py` pemeriksa kata +4, kontrol +4.

## Pensiun sistem lama & kasir.html (3 Okt 2026, owner: "bumi hanguskan"; cabang `pensiun/bumi-hangus`)

Prasyarat owner beres hari itu (HP kasir melapor 0 antrean / 0 ditolak; perangkat lama ditandai tidak dipakai). Rincian: `docs/peta-pensiun-sistem-lama.md` §8.
- **`index.html` & `kasir.html` di akar = halaman pengalih** ke `baru/`: tanpa script, meta refresh + tautan, CSP `default-src 'none'; img-src 'self';
  style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'` (+ `manifest-src 'self'` di `index.html`). Tidak dihapus: perangkat tanpa service worker
  tidak kena 404. Versi terakhir keduanya di tag `sistem-lama-terakhir`. Menu samping tidak lagi menautkan "Sistem lama"; kode mati tujuan `'lama'` di
  `menu.js` dibuang; kalimat "pulihkan lewat sistem lama" di Menu › Cadangan & Laporan › Setelan menunjuk `docs/prosedur-pulih-darurat.md`.
- **sw-kasir.js v31**: `FILES` = kasir darurat + ikon 180/32 (berkas yang ADA); `kasir.html` tidak disajikan dari cache. Kasir darurat hanya naik versi
  (kasir-v31, "versi 3 Okt"); `KK_VERSI_KASIR_TERBARU` kasir-v31; `KP_VERSI_KASIR_25B` tetap kasir-v26. Beranda katalog kasir tidak menyebut perangkat
  `kasir.html` (aplikasi `kasir`) lagi.
- **Dihapus**: `lib/`, `manifest-kasir.json`, `icon-kasir-192/512.png`, `alat-uji/harness/`, `pindah_mesin.py`, `uji_sistem_lama_bacasaja.py`,
  `uji_dua_arah.py`, `uji_gagal_tertutup.py`, `uji_onclick_aman.py`, `uji_stok_minus.py`, `ukur_jepitan.sh` (objeknya hilang; alasan di `pages.yml`).
- **Pembanding uji**: yang dulu membaca teks `index.html`/`kasir.html` kini kunci sidik `alat-uji/pembantu.sha256` (dicatat saat byte-sama dengan
  `index.html` 48a694d) + kunci dokumen yang dibekukan dari tag. Bagian uji yang objeknya hilang (penjaga tulis `index.html`, buku kecil bayar bon
  `kasir.html`, pembaca piutang sistem lama, `golonganJawaban` kembar) dihapus beserta kontrolnya; alasannya di docstring masing-masing.
  `periksa.sh` & `lingkup.py` kini memeriksa kasir darurat (`periksa.sh --kontrol` baru menggantikan kontrol harness).
- **Tidak dikerjakan di sini (tindak lanjut owner):** tab Kasir & PIN tanpa pembaca, `piutang` + `bayarBon*` di katalog kasir tanpa pembaca, hak kasir@
  yang tidak dipakai di rules, pembersih salinan lokal sistem lama, pemulih dari berkas di `/baru/`, CSP kasir darurat (mendarat di bagian berikut),
  `404.html`. (7 Okt: tab Kasir & PIN, pembersih salinan lokal, dan `404.html` SELESAI — bagian "Paket dokumen & sisa".)

## CSP kasir darurat (3 Okt 2026, kasir-v32; cabang `pensiun/csp-darurat`, di atas main sesudah PR #103 `pensiun/bumi-hangus`)

Sisa perintah owner "hapus sistem lama + kasir.html + CSP kasir darurat". `kasir-darurat-nominal.html` (HP penjaga) kini memasang
`<meta http-equiv="Content-Security-Policy">` tepat sesudah `<meta charset>`, sebelum `<style>`/`<link>`/`<script>`:
- `script-src` = HANYA hash script sebaris (satu script klasik) — tanpa `'unsafe-inline'`, `'unsafe-eval'`, `'self'`. Ubah script → `python3
  alat-uji/uji_csp.py --pasang` (kini menulis hash `/baru/` DAN kasir darurat).
- `connect-src 'self'` + PERSIS Firestore / identitytoolkit / securetoken (REST tanpa SDK — tanpa gstatic, beda dengan `/baru/`); `worker-src 'self'`
  (tanpa itu pendaftaran `sw-kasir.js` jatuh ke `script-src` yang cuma hash → diblokir); `style-src 'self' 'unsafe-inline'` (blok `<style>` & satu
  atribut style); `img-src 'self'`; `default-src 'self'`; `object-src 'none'`; `base-uri 'none'`; `form-action 'none'`.
- **Handler sebaris dipindah** (CSP tanpa `'unsafe-inline'` memblokirnya diam-diam — tombol tampil tapi mati): 24 di HTML statis (23 `onclick` + 1
  `oninput`) dan 3 di string `innerHTML` (hapus barang, tuts bernama, tuts harga) → `data-aksi` (ketukan) / `data-aksi-ketik` (ketikan) + `data-nilai`,
  satu fungsi `jalankanAksi` di `document` untuk `click` & `input`, tabel `AKSI` memanggil fungsi yang SAMA dengan argumen yang sama (angka papan
  & cara bayar sebagai teks — `'000'` tetap `'000'`; nomor baris / tuts / harga sebagai angka). Tombol nonaktif tidak bereaksi (seperti dulu).
  Fungsi tetap global (`tekanAngka`, `simpanNominal`, dll. dipanggil alat uji).
- Rantai versi: `sw-kasir.js` `kasir-v32`, `VERSI_APLIKASI` `kasir-v32` + `LABEL_VERSI` "versi 3 Okt b", `KK_VERSI_KASIR_TERBARU` `kasir-v32`;
  `KP_VERSI_KASIR_25B` tetap `kasir-v26`. Literal di `uji_antrean_kasir.py` & `uji_katalog_kasir.py` ikut.
- `uji_csp.py`: aturan per halaman + 25 kontrol kasir darurat (yang mengubah script menulis ulang hash salinannya, dan wajib menjatuhkan pemeriksaan
  yang dituju — bukan sekadar hash basi). Pemeriksaan statis baru: tiap `data-aksi` punya penangan, tiap penangan dipakai, tiap `<button>` membawa
  `data-aksi`, pendengar delegasi ada, tanpa handler sebaris di HTML maupun string yang dirangkai / `setAttribute('on…')`.
- Uji peramban yang menyuntik script ke salinan kasir darurat (`uji_antrean_kasir.py`, `uji_katalog_kasir.py`, dan `beban_kasir_darurat.py` lewat
  `uji_antrean_kasir.siapkan`) memakai CSP halaman yang SAMA: `script-src` salinan = hash halaman (apa adanya; dihitung ulang lewat
  `uji_csp.tulis_hash` hanya kalau kontrol mengubah halaman) + hash skenario yang disuntik, TANPA `'unsafe-inline'` (`csp_salinan` — lihat
  "Perkuat" di bawah; versi pertama cabang ini masih melonggarkan ke `'unsafe-inline'`).
- **Perkuat (temuan tinjauan, owner 3 Okt):** (A) jaring statis punya titik buta — `<script type="…">` sebaris tidak di-hash & tidak dipindai,
  `onClick` (huruf besar) dan `on…=` TANPA kutip lolos, di `uji_csp.py` maupun `periksa.sh` bagian 4 (yang tetap mencetak "LULUS — tidak ada
  handler sebaris"). Kini: script sebaris = semua `<script>` tanpa `src` (atribut & huruf besar apa pun), jumlah tag `<script>` kasir darurat WAJIB =
  jumlah yang di-hash, pola atribut `re.I` + kutip opsional (`ATRIBUT_ON`, `PERISTIWA_JS`); `periksa.sh` bagian 4 mengimpor `uji_csp.cari_sebaris`
  (satu pola, satu tempat) dan GAGAL bila ada satu saja handler sebaris di halaman ber-CSP tanpa `'unsafe-inline'`. Kontrol baru `uji_csp.py`
  (8, semuanya DIAM di alat lama) + `periksa.sh --kontrol` (5, wajib gagal DI bagian 4). (B) uji peramban tidak bisa menangkap tombol yang mati
  karena CSP — salinannya `'unsafe-inline'` dan skenarionya memanggil fungsi langsung. Kini: CSP salinan = hash halaman + hash skenario;
  `PENJAGA_CSP` (disisip sebelum meta, tidak terkena CSP) mencatat tiap `securitypolicyviolation`; tiap pemuatan mengetuk tombol KANARI
  ber-`onclick` sebaris yang WAJIB diblokir & tercatat (bukti CSP berlaku & pendengar hidup) dan menuntut NOL pelanggaran lain; skenario baru
  `ketukTombol` mengetuk papan angka, "000", + BARANG BERIKUTNYA, hapus barang (tombol `innerHTML`), HAPUS, KREDIT, ketik nama, SIMPAN lewat klik
  DOM; muat ulang mengetuk pita, Tutup & arsip (dulu fungsi langsung). Salinan uji diperiksa statis tanpa peramban (`periksa_salinan`), +10
  kontrol `uji_antrean_kasir` & +2 `uji_katalog_kasir` (yang mengganti alat uji sendiri lewat kunci `'@nama'` — `ganti_alat`). Uji peramban
  HANYA di CI; di Mac dijalankan bagian statis/jsc dengan Chrome ditolak, dan salinan dibangun dengan server & Chrome ditiru.

## Paket dokumen & sisa (owner 7 Okt 2026: "harus selesai semua sebelum tanggal 13"; cabang `perbaikan/dokumen-dan-sisa`)

**D1 · Pusat dokumen — sensus visi owner 17 Sep + rancangan DK1–DK4 lawan `/baru/`:**

| Kebutuhan | Di `/baru/` | Status |
|---|---|---|
| Kop & identitas usaha (DK1), dua ragam kop, versi kop | Laporan › Setelan | sudah ada |
| Laba-rugi · neraca · arus kas 1/3/12 bulan, cap DRAF, cetakan bernomor (DK2) | Laporan › Dokumen › Laporan berkop | sudah ada |
| Paket bank (bulan FINAL saja), banding dua bulan | Laporan › Dokumen › Paket bank / Banding | sudah ada; dialog cetak Safari dibetulkan (D2) |
| Rekap omzet 12 bulan + bukti omzet bernomor (DK3) | Laporan › Bulanan | sudah ada |
| Kantor pajak | Laporan › Pajak (rekap untuk konsultan) | sudah ada (tidak disentuh paket ini) |
| Bukti setoran modal · slip upah · rekap bon pemasok (DK4) | Laporan › Dokumen kecil (+ bukti/slip teks di Uang) | sudah ada |
| Pelanggan minta daftar utangnya: kartu piutang | Laporan › Dokumen kecil | ada, tapi tidak bisa dibuka dari Pelanggan → **dibangun**: tombol di lembar bon |
| Struk pembelian / cetak ulang nota (SALINAN ke-N) | Jual › struk + Dokumen kecil | sudah ada |
| Pelanggan minta **daftar harga** (kertas berkop, bernomor) | Harga › teks WA saja | **dibangun**: Dokumen kecil › Daftar harga |
| Pelanggan minta daftar harga yang **NAIK** | — | **dibangun**: Dokumen kecil › Harga yang naik |
| Pemerintah | tidak ada formulir khusus di DK1–DK4 | laporan berkop + kop penuh (NIB) dipakai; formulir instansi belum dirancang |

- **Daftar harga** (`daftarHargaBerlaku`): katalog yang SEDANG dipakai kasir (harga terbit; draf tidak ikut, jumlah drafnya disebut), per merek dalam urutan
  katalog, satuan bahasa pembeli (per kg · per liter · kemasan N kg · karung N kg), pilihan kelompok (semua / per kg / literan / kemasan & karung utuh) dengan
  jumlah harga. Nama yang diarsipkan tidak ikut (`hgSemua`).
- **Harga yang naik** (`hargaNaik`): harga sekarang (katalog) dibanding harga sebelum = `lama` di terbit PERTAMA barang itu dalam periode (barang yang baru
  diberi harga di periode itu: harga pertamanya). Hanya yang naik dicantumkan; turun, kembali ke harga semula, dan baru diberi harga lalu tidak berubah
  DISEBUT jumlahnya. Periode 30 (bawaan) · 7 · 90 hari · sejak awal tahun (pilihan dokumen, bukan angka kebijakan). Riwayat terbit (`hargaTerbit`) baru ada
  sejak putaran 17 — periode yang mulai sebelum terbit pertama disebut di kertas; tanpa riwayat sama sekali dokumen DITOLAK. WA: `(+RpX)`, bukan "saldo".
- Kop `harga` (ringkas, bisa ditukar di Setelan). Pilihan dokumen kecil yang bukan rupiah memakai `teksN`. Jalan pintas: Harga › lembar WA → dua tombol;
  Pelanggan › lembar bon → "Kartu piutang berkop" (app.js meneruskan `keTujuan`, `laporan.buka` menerima `pilih`).

**D2 · Sisa Safari (#104):** `bukaWa` Uang & Harga tanpa `'noopener'` (pola laporan.js — dulu selalu null → kabar "ditahan" palsu). Paket bank: SEMUA nomor
dihitung dulu (`susunPaketCetakan`, urut dari nomor berikut, bentuk catatan = `susunCetakan`), dialog cetak dibuka SINKRON di ketukan, catatan nomornya
SATU kiriman sesudahnya; gagal → kabar menyebut paketnya sudah keluar tanpa nomor tercatat. Semua `:hover` di stylesheet `/baru/` (jual, menu, pelanggan,
stok ×2, identitas) dibungkus `@media (hover: hover) and (pointer: fine)` di TEMPAT aturan aslinya (kaskade tetap); zona denah `.aktif` dipisah dari `:hover`.

**D3 · Sisa pensiun sistem lama (#103):**
- Tab **Kasir & PIN** dicabut dari Menu › Peran & persetujuan (dokumen `pengaturan/aksesKasir` & `keamanan` tidak dibaca aplikasi yang tayang sejak 3 Okt —
  PIN owner hanya dibaca gerbang sistem lama saat prosedur pulih darurat menjalankannya dari tag; `docs/prosedur-pulih-darurat.md` langkah 0 & 2; datanya
  TIDAK dihapus; `akses-kasir-logika.js` tidak diimpor layar mana pun lagi, tetap diuji `uji_operator_pin.py`, yang kini juga menjaga tidak ada layar
  yang menulis dua dokumen itu).
- **Sisa sistem lama di perangkat ini** (Menu › Cadangan & simpanan): daftar kunci `SS_KUNCI_LAMA` (sistem-logika.js) DIBEKUKAN dari tag `sistem-lama-terakhir`
  dikurangi kunci yang dibaca `/baru/` (nomor & nama perangkat, titik kas, peta jenis beras, cap cadangan otomatis lama) dan kunci kasir darurat (akun,
  operator, katalog HP kasir). Layar hanya membaca/menghapus kunci daftar itu. Antrean lama yang masih berisi (catatan yang tidak pernah sampai server; yang
  tak terbaca dianggap berisi) DIJAGA sampai salinannya diunduh DAN owner mengetuk "berkasnya sudah tersimpan" ("unduh salinannya" = berkas JSON apa
  adanya, tanpa salinan PIN owner `SS_KUNCI_LAMA_TAK_DIUNDUH` — tetap ikut dibersihkan). Bersihkan = dua ketukan. Kalimat kuota tidak lagi meramal
  "±62 KB/hari → N hari lagi penuh" (itu pertumbuhan cadangan sistem lama yang sudah berhenti).
- **Tinjauan 7 Okt** (sanggahan, semua ringan): (1) unduhan tidak lagi memasang penanda "sudah diunduh" — `a.click()` tidak memberi tahu apa pun dan iOS bisa
  membatalkan lembar unduhan; penandanya dipasang tombol "berkasnya sudah tersimpan" (`lamaTersimpan`). (2) Sisa lama DIHITUNG sekali saat lembar Sistem
  dibuka / Menu tampil / sesudah unduh-nyatakan-bersihkan (`hitungLama` → `lamaInfo`), bukan 50× `getItem` tiap Menu digambar; localStorage tak terbaca =
  keadaan sendiri. (3) Tombol "Kartu piutang berkop" di lembar bon hanya untuk akun yang boleh membuka Laporan (`bolehBukaLayar`, akses-layar.js = gerbang
  `pindah()` app.js). (4) Peringatan kuota menunjuk tombol bersihkan hanya kalau ada sisa lama; ada/tidak ada diputuskan dari JUMLAH simpanan (`lamaN`),
  bukan KB yang dibulatkan. (5) Kalimat layar tidak menyebut jalur berkas repo. (6) Di CI tag `sistem-lama-terakhir` diambil dulu (satu commit, dangkal) dan
  `uji_dokumen_sisa.py --wajib-tag` GAGAL kalau tag tetap tidak ada — pencocokan daftar beku dengan tag tidak lagi dilewati diam-diam di CI.
- **`404.html`** di akar: pengalih tanpa script & CSP ketat seperti `index.html`, tujuan **jalur penuh** `/Toko-Beras-M.IQBAL/baru/` (disajikan di alamat
  mana pun yang tidak ada), tanpa ikon/manifest. Dijaga `uji_csp.py` (di CI jalurnya dicocokkan ke `GITHUB_REPOSITORY`) & `uji_pensiun_sistem_lama.py`.
- Kalimat layar yang menyuruh "lewat sistem lama" diganti jalan di `/baru/` (bayar bon pemasok → Harga & Pemasok › Bon pemasok; karcis → Jual; kasir KR1 →
  Jual) atau kalimat jujur (hapus uang keluar / batalkan bayar bon sesudah 90 detik, memberi tanggal bayar gaji baris lama: belum ada tombolnya).
  "Minta Claude" untuk memulihkan cadangan → catatan "Prosedur pulih darurat" (`docs/prosedur-pulih-darurat.md`; di layar disebut dengan nama, bukan
  jalur berkas).

## Paket Jual (owner 7 Okt 2026): batas nego per orang · keranjang bertahan saat dimuat ulang · simpan nota lebih cepat (cabang `perbaikan/jual-nego-keranjang`)

**J1 · BATAS NEGO PER ORANG (JS2-C "Buku Nego", dikunci owner 18 Sep)** — `js/layar/nego-logika.js` (tanpa DOM), dipakai `jual-logika.js` (`terapkanNego`,
`putusNego`, `susunMintaNego`, `setujuSiap`, baris bernego yang dibangun ulang) dan `jual.js` (lembar nego, Buku Nego).
- **Jatah** = persen MARGIN barang (katalog − modal per satuan BAYAR = modal baris ÷ satuan yang dibayar; tinjauan 7 Okt: kemasan berbonus — modal unit
  bonus ditanggung unit yang dibayar, jadi nego + bonus tidak bisa membuat uang baris di bawah modal tanpa izin; tanpa bonus = modal per unit seperti dulu). Bawaan rancangan: owner 100 % (tetap — owner tidak meminta ke dirinya sendiri), peran Ben 50 % (`jatahBen` yang sudah ada), karyawan giliran
  0 % (tidak boleh nego). **Setelan owner** di Menu › Toko ini › Peran & persetujuan › Atur (dokumen `aturanToko/peran`, dibaca juga oleh akun karyawan): `jatahBen`,
  `jatahKaryawan`, `jatahAkun` (per akun terdaftar, kosong = ikut peran), `bawahModal` (siapa boleh menjual di bawah modal: `owner` / peran / `uid:…`,
  bawaan owner saja), `langkahNego` (bawaan Rp500). Bawaan satu sumber: `NG_BAWAAN` (nego-logika) dipakai `SS_ATUR_BAWAAN.peran` (sistem-logika).
- **Batas** = katalog − margin × jatah, dibulatkan ke kelipatan langkah KE ATAS (tidak pernah melewati jatah, tidak pernah di atas katalog); jatah 100 % =
  modal (rupiah bulat ke atas). Modal belum tercatat = batas belum bisa dihitung.
- **Putusan** (`ngPutus`): sama dengan katalog → nego dilepas; di atas katalog → boleh; dalam jatah → dipakai; di bawah jatah (≥ modal) → **minta owner**,
  harga baris TIDAK berubah (rancangan: "harga notanya belum berubah sampai disetujui"); di bawah modal → hanya yang diizinkan DAN dengan alasan (owner
  langsung; bukan-owner tetap minta owner); kisi SS2 `nego` = "tidak boleh" → di bawah jatah ditolak; modal belum tercatat → owner boleh (diberi tahu),
  bukan-owner minta owner. Lantai Rp500 tetap. Modal hanya disebut ke owner.
- **Minta owner**: dokumen `persetujuan` `{ tindakan: 'nego', status: 'menunggu', negoUid, barang (kunci baris), label, satuan, jumlah, hargaAsli,
  hargaMinta, batas, jatah, alasan, nominal = selisih total }` — papan yang SAMA dengan Menu › Toko ini › Peran & persetujuan › Persetujuan; owner memutus lewat
  `susunPutusPersetujuan` (menolak wajib alasan) dari Buku Nego atau papan itu. Disetujui → yang meminta mengetik harga yang sama (atau ketuk "pakai" di
  pita) → baris `negoStatus: 'disetujui'` + `negoSetujuId`; **sekali pakai** (nota berlaku / keranjang lain yang memegangnya), untuk jumlah ≤ yang diminta.
  **HIDUP untuk akun karyawan sesudah rules v7 FINAL terbit & cabang `perbaikan/hemat-baca` digabung** (owner 7 Okt): rules v7 `stafMintaNego` membuka
  create `persetujuan` untuk ben/karyawan (hanya `tindakan 'nego'`, `status 'menunggu'`, `negoUid` = `olehUid` = uid sendiri, tanpa kolom keputusan) dan
  baca koleksinya; `akses.js` `BUAT_STAF.persetujuan` & `BACA_STAF` memuatnya (periksa_rules menyamakan) → `bolehMintaOwner` hidup. Sebelum itu (main
  sebelum gabung) layar JUJUR (tinjauan 7 Okt): kalimat putusan di bawah jatah berkata "minta owner dari perangkat ini belum bisa" + jalan keluar yang sungguh
  ada; tombol lembar nego "PERLU OWNER — LIHAT PILIHANNYA ›" (bukan "MINTA OWNER ›"); kartunya: PAKAI BATAS (bila batas jatah di bawah katalog) · PARKIR
  STRUK · MINTA OWNER mati berkata sebabnya, atau owner yang mencatat nota; akun tanpa jatah (0 %) yang kisinya "minta owner" → tombol nego mati dengan jalan
  keluar yang sama (`ngBolehNego(…, bisaMinta)`; `SBN()` membawa `negoBisaMinta`). Penjaga bentuknya sudah ada di `periksaKiriman` (+ `negoUid` = uid
  pengirim); begitu rules membuka, `BUAT_STAF.persetujuan` & `BACA_STAF` di `akses.js` ikut (periksa_rules menyamakannya) dan alurnya hidup.
- **Bonus +1 dari staf masuk jatah nego** (owner 23 Nov 2026; temuan tinjauan 30 Sep: bonus staf = diskon tanpa penjaga). Bonus kemasan dihitung sebagai
  potongan dari MARGIN baris: diberikan = katalog × (bayar + bonus) − harga × bayar ≤ margin baris × jatah (margin = katalog × (bayar + bonus) − modal baris;
  nego + bonus dihitung BERSAMA). Satu rumus `bonusDalamBatas` (`data/akses.js`) dipakai layar (`ngPutusBonus`) dan penjaga kiriman (`bonusDalamJatah` →
  tindakan `nego` di `tindakanKiriman`, dihitung ulang dari kolom nota). Owner bebas (`bonusStatus 'owner'`); dalam jatah → dipasang (`'jatah'` +
  `bonusJatah`); lewat jatah / rugi / modal belum tercatat / karyawan 0 % → pita "Bonus +1: … · minta owner" (baris TIDAK berubah) → dokumen `persetujuan`
  `{ tindakan: 'nego', bonus: 1, … }` (bentuk rules v7 `stafMintaNego`, rules TIDAK berubah) → owner memutus di papan / Buku Nego (`ngPeriksaMinta` menghitung
  "diberikan") → ketuk bonus lagi → `'disetujui'` + `bonusSetujuId` (sekali pakai, jumlah bayar SAMA, harga ≥ yang disetujui; bukan persetujuan nego harga).
  Baris berbonus yang diubah (jumlah, nego, pembeli, pulih) diputus lagi. Nota membawa `bonusStatus`, `bonusJatah`, `bonusSetujuId`, `bonusNilai` (katalog
  unit gratis); Buku Nego mendaftar bonus hari itu + totalnya. Dijaga `alat-uji/uji_jual_bonus.py`.
- **Setujui sekaligus** (papan persetujuan): permintaan nego yang beralasan (di bawah modal) atau tanpa batas jatah (modal belum tercatat) TIDAK ikut "setujui
  semua yang kecil" — dilihat satu per satu.
- **Harga PAS karcis kasir darurat** = penjualan yang sudah terjadi: owner yang merinci tidak tunduk pada daftar "boleh di bawah modal" (alasan "harga pas
  karcis kasir darurat" tetap tercatat); bukan-owner tetap lewat owner, dan harga pas yang tidak terpasang DISEBUT (dulu diam-diam harga katalog).
- **Jejak per baris nota**: `hargaAsliSatuan` (katalog), `negoSelisih`, `negoStatus` (`jatah` · `naik` · `disetujui` · `bawahModal`), `negoBatas`,
  `negoJatah`, `negoAlasan`, `negoSetujuId`; siapa = atribusi `oleh`/`olehUid`. **Buku Nego** (owner: pita "N permintaan nego menunggu owner", tautan di
  lembar nego & tab Riwayat): tiap nego hari ini + permintaan yang menunggu, selisih per satuan × jumlah, total potongan.
- **Penjaga kiriman** (`akses.js negoDalamJatah`): baris bukan-owner yang DALAM jatah (`negoStatus 'jatah'`, harga ≥ `negoBatas`, 0 < `negoJatah` ≤ jatah
  akun yang mengirim — app.js `setelSumberHak` menambah `jatahNego`) atau disetujui (`negoSetujuId`) bukan tindakan "nego di bawah jatah"; nego bentuk
  lama / di bawah batas / jatah lebih besar / di bawah modal tetap tindakan nego (tertutup untuk bukan-owner). Potongan nota TIDAK berubah (tetap
  tindakan nego, owner saja untuk bukan-owner).
- Tombol nego: owner selalu; bukan-owner bila punya jatah > 0 atau kisi nego bukan "tidak boleh" (`ngBolehNego`). Karyawan bawaan (0 %, "tidak") → mati.

**J2 · KERANJANG & STRUK PARKIR BERTAHAN SAAT DIMUAT ULANG** ("Ya, simpan di perangkat") — penyimpanan **SESI** tab ini (`sessionStorage`,
`KUNCI_SIMPAN_KERANJANG`), bukan localStorage. Penyimpanan sesi SENDIRI tidak menjamin satu keranjang hanya di satu tab: "Duplikat tab" (dan `window.open`)
menyalinnya — karena itu ada tiga penjaga (tinjauan 7 Okt, `uji_keranjang_tahan.py`):
- **Nota yang sedang dicatat**: dokumen nota masuk antrean perangkat seketika, server ditunggu ≤1,5 detik. Sebelum dokumennya diserahkan ke penulis, simpanan
  diganti penanda `isi.mencatat = { trxId, ringkas }` TANPA keranjang itu (`tahanSimpanan`); ketukan lain selama menunggu tidak mengembalikannya; hasil
  diketahui (tercatat / ditolak / gagal) → simpanan biasa dari keadaan sesudahnya (`lepasSimpanan`, `finally`). Dimuat ulang di jendela itu → keranjang itu
  TIDAK dipulihkan (lapis kedua: `pulihSimpanKeranjang` mengabaikan keranjang bila ada penanda), kabar: "SUDAH tercatat" bila trxId-nya terlihat di data
  perangkat, selain itu AWAS "periksa Riwayat dulu: kalau notanya belum ada, masukkan barangnya lagi". Dulu: keranjang dipulihkan → dicatat lagi → NOTA GANDA.
- **Tab salinan**: kunci `KUNCI_TAB_KERANJANG` = `{ id, ditinggal }` — ditulis "dipakai" saat layar dipasang, "ditinggal" di `pagehide` (tutup / muat
  ulang wajar), "dipakai" lagi di `pageshow` dari tembolok mundur. Tanda yang masih "dipakai" saat halaman baru dibuka = penyimpanan sesi DISALIN dari tab
  yang masih terbuka (atau halaman tadi mati tidak wajar) → id tab BARU (`bacaTandaTab`); simpanan membawa `tab` dan hanya dipulihkan di tab yang sama →
  salinan memulai keranjangnya sendiri, kabar AWAS menyebutnya. Web app layar penuh (`navigator.standalone` / `display-mode: standalone`) tidak punya tab
  untuk digandakan → tanda "dipakai" di sana = halaman yang dimatikan iOS di latar tanpa `pagehide` → tetap tab yang sama (keranjang pulih bila penyimpanan
  sesinya masih ada).
- **Harga & modal baris pulihan**: baris yang dipulihkan ditandai (`pulihPeriksa`) dan dibangun ulang dari katalog SEKARANG saat nota dicatat
  (`periksaPulih` di awal `simpanNota`: `bangunUlang` + `negoUlang`, rumus yang sama dengan ubah jumlah / bonus). Cuma modal berubah → dipakai diam-diam
  (modal tidak ditagih ke pembeli); harga katalog / harga baris / total / status nego berubah → nota DITAHAN, keranjang diperbarui, uang diterima
  dikosongkan, kalimatnya menyebut barang & harga lama → baru; nego yang tidak sah lagi → dilepas ke harga katalog & disebut; barang tidak ada lagi di rak →
  ditahan. Kabar pemulihan: "stok, harga & modal diperiksa lagi dengan katalog sekarang saat nota dicatat" (dulu menjanjikan harga tanpa memeriksanya).
- Isi per akun (uid) + tanggal: keranjang, struk parkir, struk aktif, pelanggan, cara bayar, potongan, ikatan pesanan. TIDAK: tukar (struk / keranjang
  bertukar tidak disimpan), karcis yang dirinci, nota terakhir, uang diterima, buka kredit sekali. Batas 200.000 huruf.
- Dipulihkan saat akun yang masuk diketahui (`app.js gambarAkun` → `layar.pulihkanKeranjang`) bila akun & tanggal sama dan layar belum berisi; sebelum
  itu layar tidak menulis (gambar pertama tidak menghapus simpanan). Akun lain / hari lain → dibuang. Cermin stok yang dipegang ikut (rak memakai
  `sinkronKeranjang` atas keadaan yang dipulihkan). Dihapus begitu keranjang & parkir kosong (nota tercatat / dibuang) dan saat ganti orang
  (`lupakanOrang`). Semua akses dibungkus try/catch (mode privat Safari). Tidak bertahan bila TAB / web app ditutup (penyimpanan sesi ikut hilang).
- **Belum dibuktikan di perangkat nyata (langkah owner)**: web app Safari iPhone/iPad — (1) tarik-muat-ulang, (2) pindah ke aplikasi lain lama lalu kembali
  (iOS bisa mematikan web app di latar), (3) tutup lalu buka web app. Yang diharapkan: (1) keranjang pulih; (2) pulih selama iOS menyimpan penyimpanan
  sesinya (layar penuh = tab yang sama walau tanpa `pagehide`); bila iOS ikut membuang penyimpanan sesi → tidak pulih; (3) tidak pulih. Di Safari biasa
  (bertab), halaman yang dibuang tanpa `pagehide` dianggap salinan → TIDAK pulih (aman, tidak ganda). Jsc hanya membuktikan logikanya.

**J3 · SIMPAN NOTA LEBIH CEPAT** — `simpanNota` memeriksa ulang stok lewat `chipDariBaris` → `rakUntukChip`, yang dulu menyusun SELURUH rak (sisa tiap
chip, Sering) tiap kali data berubah — dan data selalu berubah sesudah tiap nota. Kini rak IDENTITAS (`susunRak(s, { identitas: true })`: chip, nama,
harga, modal, urutan, rak Wadah, isian berat karung sama; tanpa sisa/Sering/kelompok). Cadangan toko lokal (jsc): simpanNota ±84 ms → ±18 ms; dokumen
nota byte-sama (`uji_catat_nota_cepat.py`, pembanding cara lama vs baru).

## Paket E-2 — karung bekas dari karung habis · pembetulan bon pemasok · foto bon (owner 7 Okt 2026, cabang `perbaikan/karung-bekas-bon-foto`)

Mesin beku tidak disentuh; `firestore.rules` tidak diubah (kebutuhan rules v7 di bawah, diterbitkan owner sekali bersama paket lain).
- **Karung bekas lahir dari karung habis** (owner: "karung yang ada di belakang wadah literan ketika habis 0 kg jadi karung bekas, dan stok karung bekas
  bertambah"). `wadah-bernama-logika.js` `wbKarungBekasKiriman` / `wbSertakanKarungBekas`: tiap kiriman yang menyentuh kolam karung di belakang wadah —
  isi ulang tiga ketukan (`wbSusunIsiUlangTiga`), − / + takar (`susunTakarWadah`), buka karung (`susunBukaKarung`), hapus karung habis, samakan karung,
  cocokkan wadah (`ccSimpanWadah`), kembalikan — dibandingkan sebelum ⇄ sesudah pada himpunan karung yang SAMA (semua karung kolam itu sejak terakhir
  ditutup + yang dibuka di kiriman ini). Karung yang berdiri = karung terbaru sebanyak ⌈(sisa − 0,5) ÷ berat⌉; ≤ 0,5 kg = habis (batas deretan), karung
  terbarunya masih tegak sebagai karung kosong (lahir saat kolamnya disentuh lagi — juga saat karung baru dibuka). LAHIR = berdiri sebelumnya / dibuka di
  kiriman ini ∧ tidak berdiri sesudahnya → `stokBahanLiteran {tipe 'opname', jenis 'karungbekas', jumlah 1, hargaTotal 0, lahirKarungBekas, karungId,
  kolam, wadah, merkAsal, ukuranKg, dariId, nilaiRp}` di kiriman yang SAMA. BATAL = sudah karung bekas ∧ berdiri lagi sesudahnya (samakan / cocokkan
  menemukan isinya — juga karung yang lebih tua dari yang berdiri sebelumnya: dicabut DI kiriman itu, bukan di takar berikutnya) atau dikembalikan ke
  tumpukan. Sekali per karung (`karungId`); urutan peristiwa per karung (kelahiran, catatan pembalik, tanda titipan, menurut waktu) yang menentukan.
  **Pencabutan tidak pernah mengubah catatan hari / bulan lain** (sanggahan E2): kelahiran bertanggal HARI INI yang nilainya masih = harga buku dihapus di
  kiriman yang sama; selain itu `wbKbCabut` menulis CATATAN PEMBALIK bertanggal hari ini (`opname` jumlah −1, `lahirKarungBekas` + `batal`, `lahirId`,
  nilaiRp −harga buku) — laba bulan lalu tidak bergeser surut, dan samakan / cocokkan / "Catat karung bekas" tidak lagi ditolak seluruhnya karena bulan
  terkunci. Jalur opname = jalur mesin untuk lembar gratis (sisa bergeser, rata-rata tidak); neraca naik = laba naik sebesar `nilaiRp` (baris "Susut &
  selisih stok"). Kelahiran, pembalik, dan penyetel nilai bukan hitungan fisik: Cocokkan (terakhir dicocokkan, riwayat), Menu Opname, pengingat opname
  melewatinya. Panel isi ulang di **Jual** (`tulisWadah`) meneruskan `r.hapus` seperti penolong Stok — kabar "dicabut" tidak lagi berbohong.
  **Akun bukan-owner**: rules v5 hanya membuka `stokBahanLiteran` tipe `pakai` → kelahiran / pembatalan DITITIP sebagai tanda `karungBekas [{aksi,
  karungId, …}]` di catatan wadahLiteran kirimannya sendiri; Stok › Wadah literan kartu "Karung bekas menunggu dicatat" (owner, dua ketukan,
  `wbSusunKarungBekasTunda`, pencabutannya pun lewat `wbKbCabut`).
- **Nilai karung bekas = setelan owner** (angka kebijakan, `aturanToko/karungBekas.nilaiLembar`; bawaan `WB_KB_NILAI_BAWAAN` = keputusan owner 15 Sep 2026,
  Rp1.500/lembar). Mesin menilai rak karung bekas dengan rata-rata baris beli / saldo awal, jadi kelahiran dinilai HARGA BUKU itu (memasang setelan di
  `nilaiRp` tanpa buku ikut bergerak membuat neraca ≠ laba). Di data toko harga buku itu masih jauh di bawah setelan (baris belanja lama — TIDAK diubah):
  sampai owner menerapkan setelan, kabar kelahiran menyebut terang "dinilai Rp…/lembar = harga buku karung bekas; setelan owner Rp… belum diterapkan".
  Kartu **Stok › Wadah literan › Nilai karung bekas** (owner, `wbSusunNilaiKarungBekas`, dua ketukan bila rupiah bergerak): simpan setelan + terapkan ke
  buku dengan dua catatan bertanggal HARI INI bertanda `nilaiKarungBekas` — penyetel `saldoAwal` jumlah 0 (bukan uang: pembaca kas hanya membaca `beli`;
  buku tanpa baris berharga: jumlah 1 dinetralkan opname −1) sebesar nilai × Σ lembar − Σ harga, dan selisih nilai `opname` jumlah 0 = lembar di rak ×
  (nilai baru − harga buku). Neraca naik = laba HARI INI naik (selisih nilai, bukan uang masuk); bulan lalu & kas tidak bergerak; diperiksa ulang lewat
  mesin sebelum dikirim. Sesudahnya kelahiran dinilai setelan dan pemakaian / penjualan karung bekas dibebankan setelan (keputusan 15 Sep, buku dua sisi).
- **Pembetulan bon pemasok** (owner: "Bon 31 Agustus sudah tidak ada … sepertinya gua salah catat"; dulu salah tunjuk cuma bisa diurungkan 90 detik).
  `bon-pemasok-logika.js`: `bpSemuaBon` (semua bon satu pemasok termasuk yang lunas, sisa = mesin), `hitungPindahBayar` / `susunPindahBayar` (pembayaran ke
  bon lain pemasok yang sama; bon yang datang sesudah pembayaran ditolak; utang total, kas, laba tetap — KELEBIHAN (pembayaran > sisa bon tujuan) disebut:
  berapa, kenapa, dan bon mana yang menerimanya, juga bila itu bon ASAL), `hitungNominalBayar` / `susunNominalBayar` (salah ketik jumlah: utang & kas bergeser
  sebesar selisihnya; **penjaga besaran**: jumlah baru ≥ 2× / ≤ ½ yang lama, kenaikan melebihi sisa bon yang ditunjuk, uang toko jadi minus, atau pembayaran
  tunai laci di hari yang sudah ditutup → ketukan kedua dengan kalimat yang menyebut angka lama → baru), `susunNoBon` (kolom `noBon` di kedatangan / bon
  lama; kedatangan TANPA `alasanKoreksi` — bukan koreksi barang; Koreksi kedatangan membawanya), `hitungBetulBonLama` / `susunBetulBonLama` (tanggal & nilai
  bon lama; tanggalnya pemilih tanggal `type="date"` — papan angka iPhone tidak punya "-"). Semua menulis ulang dokumen yang SAMA + `riwayat` (jenis, dari,
  ke, alasan, tanggal, jam) + `alasanKoreksi`; alasan wajib; bulan terkunci ditolak (`tolakKunci`). Tanggal & nilai bon KEDATANGAN = tanggal & harga barangnya
  → Stok › Barang masuk › koreksi (terkunci bila dibayar — pindahkan dulu pembayarannya). Layar Harga › Bon pemasok: cap "betulkan · foto" di kertas bon,
  daftar "Semua bon … · betulkan & foto" di Buku bon, lembar Betulkan bon (`gambarBetul`); nomor bon tampil di tusukan & Buku bon.
- **Foto bon** (owner: "buatkan fitur foto BON kalo bisa"). `foto-bon-logika.js` (`fbn*`): dikecilkan di perangkat (kanvas; sisi panjang ≤ 1600 px, JPEG
  0,6 → turun → ukuran diperkecil; sasaran ≤ 300 KB, batas 700 KB < 1 MiB dokumen), satu dokumen per foto di koleksi TERPISAH `fotoBon`
  `{id, idBon, pemasok, tanggalBon, noBon, tanggal, jam, jenis, base64, byte, lebar, tinggi}` + atribusi; paling banyak 6 per bon. `fotoBon` TIDAK ada di
  `KOLEKSI` — tidak didengar, tidak ikut baca penuh harian, cache TOKO (`toko.js`), maupun cadangan berkas; `firebase.js` `bacaFotoBon` (getDocs where idBon,
  saat lembar bon dibuka) · `simpanFotoBon` / `hapusFotoBon` (owner saja, tanpa salinan antre lokal milik aplikasi). **Jujurnya**: `db` memakai
  `persistentLocalCache`, jadi Firestore sendiri menyimpan foto yang pernah dibaca & yang menunggu kirim di IndexedDB perangkat (dibersihkan Firestore sesuai
  batas cache bawaannya). Kiriman yang belum diakui 20 detik → `{ antre, selesai }`: layar menandai foto itu "BELUM sampai server" (bukan "tersimpan"),
  mengabarkan saat server mengakui, dan MEMBUANG foto itu dari daftar dengan kabar bila server menolak (mis. rules v7 belum terbit); paling banyak
  `FBN_ANTRE_MAKS` (1) foto menunggu sekaligus; foto dari cache dengan kiriman yang belum diakui bertanda `antre` saat lembar dibuka lagi; tombol foto MATI
  selama proses / antre. Firebase Storage tidak dipakai (Spark). Input berkas `accept="image/*"` (+ `capture="environment"` untuk kamera), pilihan lewat
  peristiwa `change`; CSP `img-src 'self' data: blob:` sudah memuatnya. Mode cadangan = simulasi di memori layar.
- **Kebutuhan rules v7** (owner menerbitkan): blok `match /fotoBon/{id}` — read & delete owner; create owner dengan `idBon is string`, `base64 is string`
  & ukurannya ≤ ±960.000 karakter; tanpa update. `periksa_rules.py` mengenalnya sebagai koleksi di luar `KOLEKSI` (seperti `arsipTahun`). Opsional:
  `stokBahanLiteran` create bukan-owner tipe `opname` hanya bila `lahirKarungBekas == true && jenis == 'karungbekas' && jumlah == 1 && hargaTotal == 0`
  (sesudah itu titipan kelahiran karyawan bisa langsung tertulis; pencabutan tetap titipan karena catatan pembaliknya bernilai minus & bukan-owner tidak
  menghapus). Setelan `aturanToko/karungBekas` & penyetel nilai: TIDAK butuh rules baru (owner).
- Uji (CI): `uji_karung_bekas_lahir.py`, `uji_pembetulan_bon.py`, `uji_foto_bon.py` (+ kontrol); `uji_safari_webkit.py` (8 tanggal: kolom tanggal = pemilih
  tanggal); `uji_wadah_satu_buku.py` & `uji_jual_baru.py` (lima skenario lama yang menghabiskan karung kini membawa +1 karung bekas); `peta_akses.py`
  (OWNER_JALUR semua jalur yang dibungkus).

## Paket E-1 — belanja per harga beli & varian dari stok induk (7 Okt 2026, cabang `perbaikan/belanja-harga-varian`)

Dua butir owner 7 Okt. Tanpa koleksi baru, rules tidak berubah, mesin beku tidak disentuh. Kolom baru hanya `pesananPemasok.barisHarga` dan tanda
`jadiVarian` di dokumen pindah buku (`produksiKemasan`); keduanya diabaikan mesin.
- **Belanja pakai harga modal, bukan nama merek** (owner: "belanja pakai harga modal yang sudah ada sebelumnya"; nama merek karung berganti-ganti,
  pemasok mengenal barangnya dari harga). `belanja-logika.js` `blKelompokHarga`: baris belanja satu pemasok dikelompokkan per **harga beli terakhir
  per kg dari pemasok itu** (harga yang sama yang menghitung rp barisnya) × berat karung × jenis beras. Merek yang seharga = satu baris, karung/kg/rp
  dijumlah apa adanya (Σ kelompok = Σ per merek, diuji di kotak pasir & data toko). Jenis ikut di kunci supaya IR64 & IR42 yang kebetulan seharga
  tidak digabung (pemasok bisa salah kirim); buku per ukuran memakai jenis induknya. Merek tanpa harga beli = baris sendiri "harga belum tercatat".
  - Pesan WhatsApp: `• <jenis> Rp<harga>/kg — <n> karung × <berat> kg (merek lalu: <kode karung>)`, termurah dulu; kode = bagian nama sebelum " · "
    (nama mutu buatan toko tidak dikenal pemasok). Dokumen `pesananPemasok` tetap mencatat `baris` per merek (penanda "sudah dipesan" per merek) +
    `barisHarga` [{hargaPerKg, berat, jenis, karung, kg, merk[]}] = yang dikirim. Daftar "Pesanan ke pemasok" memakai `barisHarga` bila ada.
  - Layar: tab **Daftar** dan daftar di bawah **Isi truk** = satu baris per harga, merek-merek seharga jadi keterangan kecil (karung, sisa, hari);
    − / + / centang membagi karung ke merek di dalamnya (`ubahKelompok`: + ke merek yang paling cepat habis sesudah pesanan, − dari yang paling
    lama cukup; `ketukKelompok`). Potongan bak truk per harga. **Kapan habis** & kartu ringkas tetap per merek (itu soal stok); ganti pemasok tetap di sana.
  - Ikut ditambal: buku per ukuran `'Merek 25 kg'` yang dipisah lewat pindah jadi-karung-utuh dulu tampak "punya karung 50 kg" → disarankan & dipesan
    dalam karung 50 kg. Kini beratnya dari peta ukuran (25 kg); kg saran tetap, jumlah karungnya yang benar.
- **Varian merek baru dari Harga ketika induknya masih berstok** (kejadian nyata: barang masuk diketik nama pendek, lalu "+ Varian merek baru" —
  stok tetap di nama pendek, varian kosong: stok bercabang diam-diam). `varian-logika.js` `vrStokInduk` / `vrSusunBuatDariHarga(…, bawa)`:
  induk bersisa WAJIB dijawab (`perluBawa`) — **"Ya — stok ikut jadi varian ini"** atau **"Bukan — varian kosong"**. Ikut, di kiriman yang sama:
  - buku induk UTUH (isinya hanya kedatangan; tidak ada jual / adukan / pindah buku / retur / cocokkan / stok awal atas namanya; tidak di bulan
    terkunci) → kedatangannya **dikoreksi**: baris atas nama induk jadi nama varian (baris lain, uang, pemasok, tanggal tetap; `alasanKoreksi` +
    `riwayat` seperti koreksi Buku kedatangan). Stok, modal, riwayat harga beli & pemasok ikut varian — Belanja langsung tahu harganya.
  - selain itu → buku varian **lahir** (batch 0 kg, supaya penjualannya dipotong mesin) + **pindah buku** seluruh sisa induk (jadi-karung-utuh,
    modal rata-rata ikut, tanda `jadiVarian`); kedatangan lama tetap atas nama induk.
  - modal untuk "di bawah modal" & `modalSaatSetel` katalog = modal induk (`vrSusunTerbitHarga(…, modalDari)`). Nilai stok & laba tidak berubah.
  - nama varian yang SUDAH ADA dengan buku kosong sedangkan induknya berstok (stok bercabang yang terlanjur, `vrBisaIkutKeAda`): kartu yang sama
    menawarkan "PINDAHKAN STOK <induk> KE <varian>" — hanya dokumen stok di atas (`vrDokIkut`), katalog & harganya tidak diubah. Varian yang berisi tetap "sudah ada".
  - paling banyak 10 kedatangan dikoreksi sekaligus (`VR_KOREKSI_MAKS`, batas pemeriksaan kunci server); lebih dari itu → pindah buku.
- **Barang masuk**: nama yang SUDAH berbuku tapi punya varian berbuku/berkatalog → pita emas "<merek> punya varian … — karung yang datang ini
  yang mana?" dengan tombol "masuk <varian>" (`hitungMasuk` → `varianInduk`; tidak memblokir; koreksi & baris yang sudah dijawab sama/beda mutu
  tidak ditawari). Melengkapi petunjuk audit 39b no. 43 (yang hanya untuk nama tanpa buku).
- Uji: `uji_harga_baru.py` (+7 skenario per harga, asap data toko: dua daftar pesanan, Σ per pemasok sama, tiap merek di tepat satu kelompok,
  baris "Jumlah" WA sama; +11 kontrol), `uji_varian_merek.py` (+16 skenario: tanya wajib, koreksi kedatangan, pindah buku + penjualan varian
  terpotong, modal induk, kosong, varian yang sudah ada kosong / berisi, bulan terkunci, pita Barang masuk; asap data toko: tiap merek berstok "ikut" di cache sementara → buku varian =
  sisa & modal induk, nilai stok sama; salinan kedatangan nyata terbaru lewat jalur koreksi → buku & total bon sama; +15 kontrol termasuk 2 statis). `peta_akses.py`:
  `vrSusunBuatDariHarga` dicatat di OWNER_JALUR (paling banyak 10 kedatangan dikoreksi, atau 1 lahir + 1 pindah buku hari ini).
- **Tinjauan E1 (sanggahan, 7 Okt) — semua temuan sedang & ringan dibereskan di cabang yang sama:**
  - **Perlu & saran per BARIS HARGA** (`blBagiSaran`): pemasok mengenal barangnya dari harga, jadi stok barang itu = Σ sisa merek seharga (pemasok × harga
    × berat × jenis) dan lakunya = Σ laju. Hari = Σ sisa ÷ Σ laju; saran = laju × target − sisa, ke atas ke karung penuh; perlu = hari ≤ ambang, saran > 0,
    tidak ada pesanan menunggu di baris itu. Karung saran dibagi ke merek di dalamnya satu-satu ke yang paling cepat habis (tanpa laju / sudah dipesan
    tidak menerima). Merek sendirian = rumus lama persis. Dulu: merek habis 1 hari disarankan penuh padahal merek seharga punya stok ratusan kg.
    "Pakai saran" per pemasok & semua (`pakaiSaran`, satu pintu), centang baris harga (`ketukKelompok`), dan **Penuhi truk** (baris harga yang stok
    gabungannya paling cepat habis dulu) memakai hitungan yang sama. Tombolnya menyebut "N baris harga · K karung".
  - **Daftar** memuat baris harga yang perlu (atau sudah berisi) LENGKAP dengan merek seharganya, juga yang tidak perlu — stoknya terlihat; merek itu
    tidak muncul lagi di "Belum perlu — tapi boleh ditambah". **Kapan habis** tetap per merek, tapi merek yang stoknya sendiri ≤ ambang dan ditutup merek
    seharga pindah ke kelompok "Habis dalam N hari — ada yang seharga" dengan kalimat gabungannya (`tutup`, `gabungTeks`).
  - Ikut ditambal karena memengaruhi saran gabungan: stok 0 (atau minus) yang MASIH laku = "habis hari ini" (`hariHabis`; dulu "belum ada gerak — tidak
    ditebak", tidak pernah disarankan — Stok › Apa yang harus dibeli sudah menghitungnya habis); nama yang **diarsipkan** tidak ikut belanja.
  - **Umur harga**: harga yang lebih tua dari kiriman terakhir pemasok itu ditulis umurnya, juga di WhatsApp — `• IR64 Rp…/kg (harga 18 Sep) — …` —
    supaya tidak terbaca harga yang diminta toko. Tanggal & "merek lalu" satu baris dibaca dari SEMUA merek seharga pemasok itu, bukan hanya yang dipesan.
  - **Baris hampir kembar dirapikan bila aman** (`blHargaKelas` / `blPakaiHarga`): merek berkelas mutu yang DIPETAKAN (owner / nama wadah / kelas sendiri;
    tebakan tidak) yang harganya lebih tua dari kiriman terbaru kelas yang sama dari pemasok itu ikut harga kelas terbaru itu — hanya bila di kiriman
    terbaru itu harganya SATU dan bedanya masih dalam batas "sama barangnya" owner (Barang masuk › Atur, `vrBatas`, bawaan 5 %). Selain itu harganya
    sendiri, ditandai umurnya. Rp perkiraan & dokumen pesanan memakai harga yang dipakai (`pakai`); harga lamanya tetap disebut di keterangan baris.
  - **Merek lalu** tidak lagi menyebut nama buatan toko (nama wadah / kelas mutu `wbNamaKelas`, kelas sendiri `kmKelasSendiri`, nama berisi "campuran");
    merek pemasok yang tercatat di baris kedatangan (`merkPemasok`, kelas tanpa wadah) dipakai bila ada (`daftarPemasok` kini menyimpannya per riwayat harga).
  - **Jalur koreksi kedatangan varian** (`vrDokIkut`, buku induk utuh) kini juga menulis **batch lahir 0 kg atas nama induk** di kiriman yang sama
    (dihitung sesudah koreksi diterapkan sementara — `wbDokLahir` melewati nama yang masih tertulis). Dulu buku induk hilang dari `hitungStokKarungPerMerk`,
    sehingga catatan atas nama induk yang tiba sesudahnya (perangkat dengan cache lama, keranjang parkir, kiriman tertunda — juga bila cache baca tidak
    lengkap) lenyap diam-diam dari stok. Kini memotong buku induk jadi minus yang terlihat. Total kg & nilai stok seluruh toko tetap sama (kotak pasir & data toko).
  - **Koreksi / hapus kedatangan di buku yang sudah bergerak** (`ckGeserKoreksi`, satu tempat; gerak buku = `vrGerakBuku`, juga dipakai `vrStokInduk`):
    koreksi yang memindah kg antar nama (ganti nama baris, atau satu nama turun sementara nama lain naik) DITOLAK bila buku nama lama sudah terjual /
    diaduk / dipindah / diretur / dicocokkan pada tanggal kedatangan itu atau sesudahnya (gerak sebelum kedatangan, dengan kedatangan lain yang masih ada,
    tidak menolak). Koreksi yang menghapus baris & hapus kedatangan DITOLAK bila namanya hanya tertulis di situ dan bukunya pernah bergerak — tanpa baris
    batch mesin melewatkan catatan itu (stok hantu; kotak pasir: total 1.250 → 1.300 kg). Jalan lain di layar: tombol **pindah buku** SISA buku nama lama
    ke nama baru (`ckSusunPindahKoreksi`, dua ketukan, buku nama baru lahir bila perlu, modal ikut, kedatangan tidak diubah) atau **Cocokkan hari ini**.
    Jumlah satu nama turun sekaligus baris lain ditambah (tanpa ganti nama) → petunjuk: simpan sebagai dua koreksi terpisah (keduanya boleh sendiri-sendiri).
  - Kecil: penangan mati `blKetuk` dibuang; kalimat & sorotan kartu Varian hanya untuk pilihan yang tersedia sekarang (`pilihSah` — "kosong" yang
    tertinggal dari nama mutu sebelumnya tidak digambar); kontrol "dokumen pesanan tanpa barisHarga" kini berbunyi lewat `ok()`, bukan karena jsc jatuh.
  - Uji: `uji_harga_baru.py` +11 skenario E1 (gabungan tidak perlu / perlu & pembagian, Daftar lengkap, pakai saran & centang, WA, stok 0, arsip, penuhi
    per baris harga, baris hampir kembar & yang tidak aman, umur harga, merek lalu) + asap data toko (tiap baris harga: Σ sisa = gabungan, Σ bagian =
    saran, perlu konsisten, tanpa nama arsip) + 16 kontrol E1 (7 jangkar lama diperbarui). `uji_varian_merek.py` +12 skenario & 1 pemeriksaan statis (batch lahir induk, penjualan
    terlambat terpotong, koreksi ganti nama ditolak + bukti hantu, pindah buku sisa, nama belum bergerak / bergerak sebelum kedatangan boleh, cocokkan &
    adukan, hapus baris / kedatangan) + asap data toko (kedatangan nyata terbaru: tiap ganti nama & hapus yang lolos tanpa stok hantu; koreksi kedatangan
    FJN yang sudah diaduk ditolak; jalur koreksi varian: total kg sama, penjualan terlambat terpotong) + 11 kontrol logika + 5 kontrol statis. `peta_akses.py`:
    `ckSusunPindahKoreksi` dicatat. Rules v7 tidak perlu: semua tulisan owner ke koleksi yang sudah ada (batch lahir & produksiKemasan create hari ini).

## Siap 2027 · P4 — Belanja ke pemasok tidak kosong sesudah tutup buku (audit 8 Okt 2026, cabang `perbaikan/belanja-sesudah-tutup-buku`)

Dulu, sesudah ritual Januari, Harga & Pemasok › Belanja kehilangan SEMUA pemasok & harga beli terakhir: `daftarPemasok` hanya membaca kedatangan hidup,
arsip memindah semua kedatangan ≤ 31 Des, batch pembuka bernama "TUTUP BUKU <tahun>" bukan pemasok, dan ringkasan tahun hanya membawa KR1, laju & pelanggan.
Akibatnya truk kosong, muatan 0, "Pakai saran" 0 karung (padahal ada merek yang perlu), dan pesanan Desember yang sudah datang tanpa diketuk kembali "menunggu".
- **Ringkasan tahun versi 2** (`tutup-buku-logika.js ringkasTahun`, batch penanda): + `pemasok` & `pesananDatang`, disusun `bon-pemasok-logika.js`
  `ringkasPemasokTahun` / `ringkasPesananTahun`. Per kunci pemasok: nama (ejaan terbaru), jumlah kedatangan / belanja / kg, terakhir, 12 kedatangan terakhir
  `{ id, tanggal, kg, utang }`, harga beli terakhir per merek `{ tanggal, id, hargaPerKg, kg, merkPemasok }`, `ids` = kedatangan yang dihitungnya.
  `pesananDatang` = `{ id pesanan: tanggal datang }` untuk pesanan ≤ 31 Des yang statusnya belum tersimpan dan sudah ada kedatangan sesudahnya.
  Rules tidak berubah (kolom batch penanda tidak dibatasi; cadangan 6 Okt: ±6 KB). Tahun berikutnya membawa ringkasan era sebelumnya (pemasok yang hanya
  mengirim di tahun-tahun lalu tetap ada).
- **Satu sumber**: `bpKumpul(sampai, R)` membaca kedatangan nyata per pemasok untuk `daftarPemasok` (layar) DAN ringkasan; `bpPesananDatang` = aturan
  "sudah datang" untuk `pesananSemua` DAN ringkasan; `muatanTerukur` membaca kedatangan dari `daftarPemasok` (dulu salinan sendiri dari `ambilSemuaBatch`).
- **Penggabungan** (`toko.js ringkasArsip`, pola `kreditLintas` / `lajuLintas`): jumlah = ringkasan + kedatangan hidup yang tidak ada di `ids` (sebelum arsip,
  selama arsip, dan susulan bertanggal 2026 tidak dihitung dua kali / tidak hilang); 12 kedatangan terakhir & harga per merek = yang paling baru dari keduanya
  (kiriman 2027 menang per merek); kebiasaan bayar (3 terakhir) & muatan (median 12 terakhir) dari daftar gabungan. Pesanan: tanggal datang = yang pertama
  dari ringkasan & catatan hidup. Ringkasan versi 1 (tanpa kedua kolom) = catatan hidup saja; Batalkan = penandanya hilang = catatan hidup lagi.
- Selama arsip berjalan stok toko memang DOBEL (saldo pembuka + catatan 2026 yang belum pindah); bagian pemasok sudah sama sejak kunci, saran belanja baru
  sama lagi sesudah arsip habis.
- Dijaga `alat-uji/uji_belanja_tutup_buku.py` (+ `--kontrol`, CI) — lihat tabel uji; asap cadangan 6 Okt + nota & pesanan tiruan (lokal): sebelum = sesudah
  kunci / setengah arsip / arsip habis; pembanding tanpa ringkasan pemasok = truk kosong, 0 merek berharga, muatan 0 (celah yang ditutup).
  Jangkar kontrol `uji_harga_baru.py` (kebiasaan bayar, pesanan datang) mengikuti bentuk baru. Mesin beku & rules tidak disentuh.
- **Sanggahan (audit 8 Okt)**:
  - *Latihan memeriksa ringkasan tahun* (`ringkasLatihan`, `bkRingkasSiap`, `bkIsiDitolak`): langkah Kunci LATIHAN kini juga menyusun ringkasan tahun (fungsi yang sama
    dengan kunci sungguhan, tanpa menulis) — penyusun yang jatuh, isian yang ditolak server (tanpa isi, bukan angka, daftar di dalam daftar, nama isian kosong /
    `__x__`), atau ringkasan + potret di atas `BK_BATAS_ISI` (900 KB; satu dokumen ≤ 1 MiB, berita acara 'berjalan' membawa keduanya) ketahuan di Desember.
    Kunci sungguhan memeriksa isian yang sama dan DITOLAK berkalimat (dulu kiriman pertama yang jatuh); `susunKunci` yang jatuh kini berkalimat di layar Uang
    (`bkKalimatKunciJatuh` — belum ada yang dikirim). Gladi (runner) memeriksa kalimat "Ringkasan 2026: …" di latihan.
  - *Kotak pasir seperti toko*: id kedatangan & pesanan = angka dari jam tulis (dulu 'b01'… → urutan tulis tidak teruji); pemasok yang berganti ejaan &
    susulan di antara pesanan dan kedatangan ringkasan — dua mutasi yang dulu diam kini berbunyi.
  - *Import* `bon-pemasok-logika.js` di `tutup-buku-logika.js` dipindah ke sebelah import ringkasan pelanggan, jauh dari dua baris import yang diubah PR #121
    (P2) — keduanya bisa digabung tanpa konflik.
  - **Temuan di luar P4 (dicatat; kode tidak diubah)**: kedatangan Januari yang dicatat SEBELUM tahun dikunci (ritual tertunda) membuat baris "Stok beras" beda
    di pita & kartu "Pemeriksaan sesudah tutup buku" — nilai stok memakai rata-rata harga beli mesin (sebelum ritual dari seluruh pembelian, sesudahnya dari
    saldo pembuka), kg & uang sama. Kartu menyuruh membatalkan, padahal ulangan ritual beda lagi (kedatangannya tetap ada) → putaran batal-ulang. Pegangan
    owner kini di `docs/prosedur-pulih-darurat.md` (daftar periksa 1 Jan: catat kedatangan SESUDAH pita "arsipnya habis"; bab Pemeriksaan: hanya Stok beras ✗ +
    kelompok 3 ✓ = bukan alasan membatalkan, "selesai" dua kali) — dijaga B8 (perilaku) + statis (kalimatnya). Sisa (tugas terpisah): kartu & pita mengenali
    sebab itu sendiri (periksa-sesudah-logika.js), supaya tidak hanya prosedur yang membedakannya.

## Paket B — Laporan & Pajak membaca tahun yang sudah ditutup (owner 7 Okt 2026, cabang `perbaikan/laporan-pajak-tahun-ditutup`)

Siap 2027, audit kesiapan H1/H2 R1–R5. Tutup buku memindah catatan
tahun lama ke `arsipTahun` (tidak dimuat). Dulu sesudahnya Pajak & Laporan tahun itu jadi Rp0 bertanda FINAL, layar Pajak terkunci di tahun berjalan
(setoran masa Desember tidak bisa dicatat di Januari, rekap SPT tidak bisa dicetak), dan Januari dicap "belum lengkap" karena awal sistem pindah.
- **Potret** (`layar/potret-logika.js` `susunPotret`): saat Kunci tahun (`tutup-buku-logika.js susunKunci`, SEBELUM arsip) keluaran fungsi layar yang SAMA
  ditulis ke berita acara `tutupBukuAcara/{tahun}.potret` (owner saja; ikut kiriman berita acara yang sudah ada — rules tidak berubah): per bulan
  `pjOmzetSistem`, `pjPotonganBulan`, `labaBulan` (L = `ugLabaBersih`), `keManaLabaKotor`, `intiBulan`, `hitungArusKasInti`, `kendaliPotret` (per jenis +
  bahan pemicu), `lpKasAkhirBulan` + `neracaPada` akhir bulan; per hari `hitungLabaRentang` + `jumlahNota`; nota pertama sistem & catatan pertama toko.
  Daftar per catatan TIDAK dipotret (jumlahnya disimpan, layar menyebut "sudah diarsip"). Gagal disusun = kunci DITOLAK; LATIHAN menyusunnya juga
  (`potretLatihan`) dan menyebut hasilnya. Cadangan 6 Okt: ±100 KB per berita acara.
- **Pembaca** (`data/toko.js`): tahun DIARSIP = tahun ≤ era yang berita acaranya di sistem ini terkunci/selesai (`tahunDiarsip`). Diarsip + potret →
  `potretBulan` / `potretHari` menggantikan catatan hidup tahun itu SELURUHNYA (pesanan belum tuntas & catatan susulan tidak dijumlah dua kali).
  Diarsip tanpa potret → `tanpaPotret`: Bukti omzet, laporan berkop & neraca ditolak, DK3/Tahunan/Pajak menulis "—". Dibatalkan → era turun → catatan
  hidup lagi. Era tanpa berita acara (saldo pembuka sistem lama) → catatan hidup seperti dulu.
- **Layar**: Pajak (`pjOmzetSistem`, `pjPotonganBulan`, `pjAwalSistem`), Laporan (`labaBulan`, `keManaLabaKotor`, `intiBulan`, `rekapOmzet`, `rekapTahun`,
  `enamBulan`, `lpPertama`, `rekapHari`, `hariTerakhir`, `rekapMinggu`, `neracaPada`/`neracaTanggal`, `lpKasAkhirBulan`, `laporanBerkop` lewat
  `lpLabaRentang`/`lpArusRentang` = Σ per bulan, `bandingLabaRugi`), Biaya (`kbInti`, pemicu, titik impas, pareto), Dasbor (`dbTren` lewat
  `lpHariRentang`). Neraca sesudah tutup buku: laba ditahan tahun lalu dari potret neraca 31 Des + catatan sesudahnya (`lpLabaKum`).
- **Pilih tahun di Pajak** (`pjDaftarTahun`, `pjTahunBawaan`): tahun berjalan + tahun lalu yang punya nota/potret, isian di luar sistem, atau setoran;
  bawaan Januari–Maret = tahun lalu selama masih ada masa terutang. Tahun lalu = 12 masa (pil setoran & omzet di luar sistem), rekap konsultan dicetak
  untuk tahun pilihan. Beranda (`pjPerhatian`) Januari–Maret juga memeriksa tahun lalu dan menyebut masa lewat tempo yang datanya belum lengkap ("paling
  sedikit"); pengingat (`pjSumberPengingat`) = SEMUA masa terutang yang belum disetor, tahun ini & tahun lalu.
- **Awal sistem** (R4): nota pertama sepanjang masa dari potret; tahun SESUDAH tutup buku sistem ini tercatat sejak 1 Januari (`eraBerAcara`).
- **Rapi-rapi**: omzet tahun lalu per tahun (`omzetTahunan`) + tawaran dari sistem (`pjTawarOmzetTahunLalu`); aturan pajak dicap tahun pajaknya
  (`pjAturanTahun`, `PJ_SUMBER_TAHUN` 2026) — tahun sesudahnya "[BELUM DIPERIKSA UNTUK …]".
- Dijaga `alat-uji/uji_potret_tahun.py` (kotak pasir: sebelum ritual = sesudah ritual rupiah demi rupiah pada 5 Jan & 31 Mar 2027 untuk 23 kelompok
  layar; setoran masa Desember di Januari; pilih tahun; Beranda & pengingat; R4 dengan & tanpa potret; Batalkan; tanpa potret; per tahun; laporan.js ASLI
  digambar di jsc untuk 23 keadaan) + `--kontrol` 57 kerusakan + `--asap=<cadangan lokal>` (cadangan 6 Okt: semua kelompok layar 2026 sama sebelum & sesudah pada kedua jam).
- **Sanggahan Paket B** (sebelum merge):
  - Pajak tahun yang sudah ditutup buku = FINAL: `pjTerkunci` membaca `tahunDitutup` (pembaca yang sama dengan `lpFinal`), jadi 12 masa 2026 bertanda
    "tutup buku" (bukan "belum dikunci") dan setoran Desember tidak lagi diberi pita "masih bisa bergeser".
  - Catatan pertama toko SATU sumber: `toko.js catatanPertama` (Laporan `lpPertama` & Menu — umur buku, pintu "Laporan satu bulan penuh"); salinan di
    menu-logika dihapus.
  - Margin bon tahun lalu yang dibayar sesudah ritual: saldo awal piutang pembuka membawa bon yang masih terbuka (`marginBon` [{ sisa, nilai, margin, nota }],
    `laporan-logika.js lpBonTerbuka`, urutan potong buku bon); `lpMarginBonLepas` memecahnya lagi jadi bon asalnya. Diterima tunai bulan bayar = sebelum ritual.
    Σ sisa ≠ saldo (diubah tangan) → dibaca seperti saldo awal biasa (margin 0).
  - Arus kas lintas tahun yang belum final (mis. Nov – Jan di Januari): kas awal dari potret `kasTitik` (kasPada akhir bulan saat dikunci), kalau tidak ada
    kas akhir bulan dari tutup hari (`lpKasPadaLintas`).
  - Cincin (Ringkasan): hari tahun yang ditutup dibaca dari potret hari (`bangunIndeks`); pembanding "jam segini" yang jatuh di hari tutup buku disebut
    ("rincian per jam ikut arsip"), tidak dihitung Rp0.
  - Aturan pajak PER TAHUN (`aturanToko/rekapOmzet.aturanTahun { 'YYYY': … }`, `PJ_KOLOM_TAHUN`): kolom lama = aturan terbaru (tahun berjalan & DK3);
    begitu aturan terbaru berubah, tahun lalu yang belum punya entri dibekukan dulu dengan aturan lamanya (`pjGabungRekap`). Profil diubah dari layar tahun
    lalu = hanya tahun itu. Tahun ber-potret yang aturannya beda dengan saat dikunci disebut di layar & rekap konsultan ("[DIUBAH SESUDAH TUTUP BUKU]").

## Layar lain mulus (owner 3 Okt 2026: "masih ada lag atau patah-patah"; cabang `perbaikan/layar-lain-mulus`)

Diukur 7 Okt atas cadangan toko (jsc, Apple M2; Jual sudah dipercepat #100/#102): satu angka yang sama dihitung ratusan kali per gambar — `ambilPenjualan`
sampai 936×, buku stok mesin sampai 927×, `petaBukuWadah` 3.366×. Mesin beku TIDAK disentuh; angka tidak berubah (dijaga `alat-uji/uji_layar_mulus.py`).
- **Ingatan per versi cache** (`data/toko.js` `ingatPerVersi(kunci, f)`, pola `rakUntukChip` Jual): hasil fungsi yang HANYA membaca cache diingat sampai
  `_versiCache` naik — versi naik di SEMUA penulis cache (pasok, tulisan simulasi, cache sementara, ganti sumber). Hitungan yang mengubah versi di tengah jalan
  tidak disimpan. Yang diingat: `ambilPenjualan`, `ambilSemuaBatch`, `ambilProduksiBerlaku`, `petaBukuWadah` (dipakai mesin juga); pembungkus mesin
  `ingatStokKarung(sampai)`, `ingatStokKemasan(sampai)`, `ingatMerkDikenal()`, `ingatGerakanKas()`, `ingatKasPada(sampai)`, `ingatNeraca(sampai)` — kasPada &
  neraca juga membaca TITIK KAS (salinan localStorage perangkat bisa berubah tanpa versi naik), jadi titik kas yang terbaca ikut kunci; `karungUntukWadah(W)`
  (jual-logika); `pjOmzetSistem(bulan)`, `pjPotonganBulan(bulan)`, `pjTahun(tahun, kini)` (kunci memuat HARI: lewat tempo, bulan berjalan, proyeksi).
- **Aturan pakai**: hasil ingatan DIPAKAI BERSAMA — jangan diubah di tempat (sort / push / assign ke hasilnya; salin dulu). Fungsi yang membaca jam,
  localStorage, keranjang, atau isian layar TIDAK boleh lewat `ingatPerVersi` kecuali bacaan itu ikut kunci. Jalur Jual yang ongkosnya dijaga uji Jual
  (`susunRak`, `stokMaksJalur`, tulisan nota) dan jalur tulis (susun*) tetap memanggil mesin langsung, kecuali pembacaan yang sama dengan layar.
- **Hitung sekali per gambar**: Stok › Tempat simpan menyusun `siap` (buku, pindahan nama, kolam karung, isi wadah) sekali (dulu tiap tumpukan, ±0,3 dtk).
- **Yang tidak tampil tidak dihitung**: Dasbor ganti rentang = tren saja (`susunDasbor(kini, rentang, lama)`); denyut HP (`perangkatStatus`) & jejak
  (`logAktivitas`) tidak membasikan dasbor/cincin (`BUKAN_DASBOR`, pola `BUKAN_RAK`) — Perlu perhatian tetap dihitung ulang; Menu menyetel ukuran simpanan
  hanya bila berubah (buka lagi tanpa data baru = tanpa gambar ulang).
- Uji: `uji_layar_mulus.py` — tujuh layar asli di jsc lewat `alat-uji/modul_es.py` (lingkup modul ES utuh, 'use strict'): kesetaraan tiap gambar dengan /
  tanpa ingatan, hasil ingatan dibekukan (pemanggil yang mengubah → melempar), fungsi yang diingat = hitung ulang penuh (nota baru, cache sementara, titik kas
  perangkat, ganti hari & bulan), dasbor = Ringkasan segar, ongkos per ketukan; `--cadangan <berkas>` = asap atas data toko (lokal saja). Uji jsc lama
  (bundel_baru, satu lingkup) memuat toko.js juga, jadi ingatannya ikut teruji di sana.
- **Sanggahan (7 Okt) — kunci luar cache**: yang DIGAMBAR layar tetapi tidak menaikkan versi data (hari, jam 12 siang = hari tutup aktif, titik kas
  salinan perangkat) dulu bisa tertinggal: dasbor yang dibuka 11.58 tetap menulis "cek tutup" kemarin sesudah 12.00 (denyut HP, jejak, ganti rentang, detak
  menit), kas per tempat tetap angka lama sesudah titik kas perangkat berubah; Menu yang dibuka lagi esok pagi tetap memajang tanggal & pita jam kemarin.
  - `toko.js kunciLuarCache(kini)` = hari · `tanggalTutupAktif` · JSON titik kas yang terbaca — SATU tempat. Dasbor: `dbKunci` = kunci ini (di `gambarDasbor`
    DAN detak menit); hasil lama (denyut HP, jejak, ganti rentang) dipakai hanya bila kuncinya sama. Ini juga menutup basi lama di detak menit (sudah ada
    sebelum cabang ini: lewat jam 12 / titik kas berubah tanpa data baru).
  - Menu: kunci gambar terakhir = kunci luar + pita jam (+ menit selagi Sistem › Perangkat terbuka: "denyut N menit lalu"); `tampilkan(true)` menggambar
    ulang bila kuncinya berubah. Dibuka lagi dengan kunci sama tetap tanpa gambar ulang.
  - Pola yang sama (sudah ada sejak 29 Sep, `_kotor`): Stok (Wadah literan "cek tutup", Gudang), Harga (Bon pemasok, Belanja), Laporan (Harian, Neraca),
    Uang (Tutup hari, Pindah uang, Tutup buku) dan Pelanggan (kunci + JAM: Kenali membaca jam sekarang) yang dibuka lagi tanpa data baru kini digambar
    ulang bila kuncinya berubah. Indeks cincin (`bangunIndeks`, membaca potret tahun < tahun jam sekarang) dibangun ulang saat tahun berganti.
  - Dijaga `uji_layar_mulus.py` › KUNCI LUAR: 21 kejadian tanpa data baru (dasbor 7, Menu 4, Stok 2, Uang 3, Harga 2, Laporan 2, Pelanggan 1) = gambar segar
    saat itu juga, tiap kasus wajib TAJAM (gambar segar memang berubah); indeks cincin 1× saat tahun berganti, 0× di detak biasa; +13 kontrol yang wajib
    berbunyi KARENA sebabnya (elemen ke-4 RUSAK). Kode sebelum sanggahan: 21/21 basi; main sebelum cabang ini: 12/21 basi (dasbor di detak menit, semua
    kasus layar lain — Menu dulu selalu digambar ulang, dasbor dulu disegarkan denyut HP).

## Paket C — pemeriksaan sesudah tutup buku di aplikasi (7 Okt 2026, cabang `perbaikan/periksa-sesudah-tutup-buku`)

*Catatan tanggal: commit Paket C & sanggahan #111 menyebut 8 Okt; pekerjaannya 7 Okt (WIB).*

Rencana tutup buku 2026 dulu memuat butir "cadangan SESUDAH diperiksa (hanya baca): baris perbandingan + modal, buku 25 kg di rak Jual, pajak 2026 dari
potret, tidak ada minus" yang dikerjakan di luar aplikasi. Sesudah 13 Okt 2026 tidak ada lagi yang mengerjakannya → aplikasi memeriksa sendiri, owner
cukup membaca kartunya. Dibangun di atas Paket B (potret tahun). Mesin beku & `firestore.rules` tidak disentuh.
- **Kartu "Pemeriksaan sesudah tutup buku <tahun>"** di Uang › Tutup buku (paling atas, sesudah pita catatan susulan; `uang.js kartuPeriksa`). Tampil
  sesudah tahun dikunci & arsipnya habis (fase selesaikan), lalu sepanjang Januari–Februari tahun berikutnya — atau 30 hari sesudah tanggal selesai bila
  ritualnya telat. Tahun = tahun TERAKHIR yang berita acaranya terkunci / selesai (dibaca dari berita acara, bukan era: penanda yang hilang tetap berbunyi).
  Juga untuk tutup buku tahun-tahun berikutnya.
- **Logika** `layar/periksa-sesudah-logika.js` (tanpa DOM, awalan `pst`): `pstTahun`, `pstPeriksa(kini, muat)`, `pstBerkas`. HANYA MEMBACA cache — tanpa baca
  server tambahan, tidak menulis apa pun. Tiga keadaan per baris: **sama ✓** · **beda ✗** (dua angka sebelum → sesudah; baris teks — rak Jual, stok minus —
  SATU keadaan sekarang tanpa panah) · **belum bisa diperiksa ?** (sebabnya; BUKAN lulus). Sebab "?": data belum dimuat (`app.js lokalPerangkat`
  `koleksiSiap / koleksiTotal`), data ditolak server (`ditolak`), perangkat tanpa internet (`offline`), data masih salinan perangkat (`toko.js
  koleksiDariCache` — pita tutup buku juga menolak melanjutkan dari salinan perangkat), kiriman tutup buku / berita acara / hasil beku
  (`pengaturan/periksaArsip<tahun>`) masih menunggu server. Sebab ditulis dengan kata toko (`PST_KATA`: "catatan bon pelanggan", "bon pemasok", "modal
  owner" …), bukan nama koleksi; galat cukup di console.
- **27 baris dalam 6 kelompok** (kotak pasir & cadangan 6 Okt):
  1. baris perbandingan sebelum = sesudah ritual (11) — `bkPeriksaDipakai` (hasil yang DIBEKUKAN saat arsip habis; tidak ada → `periksaUlangBuku`, uang per
     tempat yang tidak bisa dihitung mundur = "?"). Diekspor dan membawa `beku` (tanggal, jumlah catatan sesudah kunci).
  2. modal owner: saldo pembuka modal (`modalTertanam(31 Des)` SAAT BUKU DIBUKA — setoran modal susulan bertanggal tahun lama tidak ikut) vs modal di neraca
     31 Des POTRET (tanpa potret: `acara.modal`).
  3. saldo pembuka, buku 25 kg & rak Jual (4): (a) catatan pembuka di rencana kiriman berita acara ada & terlihat mesin, dijumlah lagi dengan rumus langkah
     4 (`sesudahDariPembuka`) = sisi "sebelum" berita acara; (b) buku beras per merek & (c) kemasan jadi per produk SAAT TAHUN BARU DIBUKA = **pembanding
     yang berdiri sendiri** (`pembukaRingkas.sebelum`, lihat bawah); (d) tanda buku dibaca lagi (25 kg, wadah, karung wadah, adukan, karung belakang,
     digabung) vs baris yang DITULIS (`pembukaRingkas.beras`) & `susunRak` (identitas) menampilkan buku 25 kg atas nama induknya, buku khusus bukan karung
     di rak, merek berharga tidak hilang (tanpa harga / diarsipkan disebut). "Saat dibuka" = `toko.js denganCacheSaring` (BARU): koleksi gerak (daftar
     `tbDaftarKoleksi`) disaring SEMENTARA tinggal saldo pembuka tahun itu, tanpa memberi tahu pendengar, dikembalikan persis sesudahnya (pola
     `denganCacheSementara`; `_versiCache` naik 2×; parameter `ganti` = dokumen pengganti sementara). Isian `#jualKarungBerat` dikembalikan.
  4. pajak dari potret (4): 12 bulan lengkap · omzet Laporan › Pajak = `potret.pajak.totalSistem` · setoran per masa = potret (yang dicatat pada/sesudah
     hari tutup buku boleh menambah) DAN tiap NTPN yang dipotret masih ada (setoran lain berjumlah sama tidak menutupi bukti setor yang hilang) · 12 masa
     bertanda tutup buku & tahun itu bisa dipilih. Potret dibaca LANGSUNG dari berita acara (bukan `potretTahun`, yang ikut era).
  5. tidak ada stok minus di saldo pembuka (merek, wadah, kemasan, kantong — `minusBuku`, gerbang g6). Minus HARI INI karena catatan sesudahnya hanya disebut.
  6. utang pemasok, utang toko ke owner, piutang pelanggan — 3 baris kelompok 1 (dipindah, tidak dihitung dua kali) + **per pelanggan / per orang kasbon /
     per pemasok** saat dibuka vs catatan 31 Des (total sama tapi pindah orang tetap berbunyi).
- **Ringkasan**: "Semua 27 pemeriksaan sama — tutup buku 2026 beres" · "K pemeriksaan beda — jangan jualan/menagih dulu, lihat barisnya" · "M dari N
  pemeriksaan belum bisa diperiksa — …". Petunjuk per jenis beda tanpa orang luar: belum selesai = batalkan di pita lalu ulangi; sudah selesai = catatan
  HARI INI (Cocokkan, bon) atau jalan pulang darurat ("Prosedur pulih darurat"). Tombol **unduh hasil pemeriksaan (berkas)**
  (`pemeriksaan-tutup-buku-<tahun>-miqbal.json`) — disimpan bersama cadangan SESUDAH; **lihat semua N baris** (bawaan: yang sama disembunyikan).
- **Berita acara** membawa `pembukaRingkas` (`tutup-buku-logika.js ringkasPembuka(dokumen, tahun)`, versi 2; ±11 KB di cadangan 6 Okt — berita acara
  'berjalan' ±168 KB, 'terkunci' ±111 KB): `beras` / `kemasan` = baris saldo pembuka yang DITULIS (merek, satuan, berat, kg, tanda); `sebelum` = **pembanding
  yang berdiri sendiri**, dihitung dari CATATAN HIDUP 31 Des sebelum apa pun ditulis (`hitungStokKarungPerMerk`, `hitungStokKemasan`, `hitungPiutang`,
  `hitungKasbon`, `hitungUtangPemasok` per `cutoff`) — bukan dari dokumen pembuka, jadi ritual yang memindah isi antar-merek / antar-orang dengan total
  rupiah sama ketahuan. Berita acara tanpa `sebelum` (atau tanpa ringkasan) → baris itu "?", tidak dibandingkan dengan dirinya sendiri. Rules tidak
  membatasi kolom berita acara.
- **Catatan yang masuk SESUDAH kunci tidak ikut periksa ulang** (`tutup-buku-logika.js bkSesudahKunci`, dipakai `periksaUlangBuku` — jadi juga hasil beku,
  pita & "selesai"): (1) catatan susulan bertanggal ≤ 31 Des yang masih di buku hidup sesudah arsip (karcis HP penjaga yang tertahan; pita susulan yang
  mengurusnya — prosedur §2 "bukan alasan membatalkan"); (2) catatan bertanggal 1 Jan … hari patokan yang BELUM ada saat patokan diambil (`hariIni.ada`,
  kunci `koleksi|id`, disimpan saat kunci & Lanjutkan) dan jamnya SEBELUM jam patokan (`hariIni.jam`). Dulu keduanya membuat "Stok beras TIDAK SAMA" beku
  dan kartu menyuruh membatalkan ritual yang benar. Jumlahnya dibawa hasil beku (`susulan`, `sesudahKunci`) dan disebut kartu. Nota yang ditulis SESUDAH jam
  kunci di hari ritual tetap terhitung (berjualan selama arsip berjalan = dilarang daftar periksa).
- **Pembetulan sah sesudah kunci**: bon lama pemasok pembuka yang dibetulkan owner (Harga & Pemasok › Betulkan bon lama — alasan + riwayat `bonLama`)
  dibandingkan dengan nilai SAAT KUNCI (`pstSaatKunci`, riwayat pertama) dan disebut di keterangan baris saldo pembuka — bukan ✗.
- **Kalimat layar tanpa orang luar**: potret gagal disusun (latihan & kunci) tidak lagi "kirim tangkapan layar / sampai dibetulkan" → `bkKalimatTanpaPotret`
  (buka lagi aplikasinya & ulangi; kalau tetap gagal jangan dipaksakan — toko tetap berjualan dengan buku tahun itu terbuka, cadangan + PDF pegangan SPT
  `bkPdfSpt`: Laporan › Pajak › Rekap pajak untuk konsultan · Laporan › Dokumen › Laporan berkop › Laba-Rugi › bulan akhir Desember › 12 bulan · Laporan ›
  Neraca (31 Des), masing-masing "simpan PDF" — layar Laporan › Tahunan TIDAK punya tombol simpan PDF; kunci bulan tahun baru menunggu).
- **MM7 (sisa audit 39b)**: kalimat daftar Retur untuk nota ber-bonus sudah menunjuk "Tidak ada notanya? Retur ketik tangan" di `/baru/` sejak 2 Okt
  (9686b61; ketik tangan menerima kemasan per unit). Komentar kepala `retur-logika.js` yang masih menyebut sistem lama dibetulkan. Tidak ada kalimat layar
  `/baru/` lain yang menyuruh membuka sistem lama / `kasir.html`.
- **Hemat baca (#111, disambungkan 7 Okt)**: koleksi yang BELUM LENGKAP di perangkat ini (SATU sumber `hemat-baca.js hbBelumLengkap`, lihat bagian
  "Kelengkapan" di bab Hemat baca) diteruskan `firebase.js hematKeadaan().belumLengkap` → `app.js lokalPerangkat` → `uang.js muatData` (`M.hemat`, hanya saat
  nyala) → `pstKurang`: baris yang membutuhkannya = "?" dengan sebab toko ("data modal owner belum dibaca penuh sejak kuota baca direset pukul 15.00 WIB — ketuk
  "baca penuh sekarang" (Menu › Toko ini › Perangkat & antrean › Hemat baca)"), bukan ✓. Saklar mati: `M` tanpa `hemat` — kartu sama persis (`uji_periksa_sesudah.py --banding=<ref>`).
- Dijaga `alat-uji/uji_periksa_sesudah.py` (kotak pasir potret + buku khusus + kasbon dua orang; ritual = simulator `uji_potret_tahun.py` + hasil beku +
  selesai): semua sama (cache kembali utuh; tetap sama 20 Jan sesudah kegiatan Januari sungguhan), kapan tampil, kontrol kotak per baris (modal pembuka,
  merek pembuka dihapus, tanda 25 kg lepas, karung hilang dari rak, potret bulan hilang / omzetnya berubah, stok minus, piutang pembuka sesudah & sebelum
  dibekukan, penanda hilang, setoran dipotret hilang; SANGGAHAN: merek tertukar saat ritual, bon / kasbon / utang pindah orang, bon pemasok diubah tanpa
  jejak, NTPN diganti), BUKAN kerusakan (setoran Desember sesudahnya, catatan susulan nota & modal, karcis hari ritual yang telat, bon lama dibetulkan
  owner; batasnya: nota sesudah jam kunci = beda), belum bisa diperiksa (belum dimuat, ditolak — juga bon pelanggan / bon pemasok → saldo pembuka "?" bukan
  "hilang", tanpa internet, salinan perangkat, menunggu server, hasil beku menunggu server, titik kas sudah maju, tanpa patokan / potret / ringkasan /
  pembanding 31 Des), `uang.js` ASLI digambar di jsc (Mac/tablet/HP, ✓/✗/?, baris teks tanpa panah, tanpa internet, galat tanpa pesan mentah, kalimat tanpa
  bahasa mesin) + statis; `--kontrol` (logika, tutup-buku-logika, toko.js, uang.js); `--cadangan=<lokal>` (dilewati di CI): 27 dari 27 sama pada 5 Jan &
  20 Feb 2027. `uji_kinerja_gerak`: jumlah `_versiCache += 1` di toko.js 5 → 7 (jalan baru `denganCacheSaring`). `uji_tutup_buku_bertahap`: jangkar kontrol
  ikut bentuk patokan baru; N5 memakai jam mulai yang sebenarnya (07.00).

## Audit kesiapan 2027 · P2 — kalimat layar & penjaga kecil (8 Okt 2026, cabang `perbaikan/kalimat-layar-audit`)

- **Jalur Menu (K5)**: kalimat layar menunjuk "Menu › Toko ini › Perangkat & antrean [› Antrean kirim / Hemat baca]", "› Peran & persetujuan [› Atur]",
  "› Cadangan & simpanan" — jalur "Menu › Sistem …" tidak ada di layar (laci itu bernama Toko ini; N1 dikunci, namanya tidak diganti). Tempat panel Hemat baca
  = SATU konstanta `hemat-baca.js HB_TEMPAT` (juga dibuang `sistem-logika.js ssHemat` dari sebab yang digambar di panel itu sendiri). Kata "sistem" ada di
  keterangan laci Toko ini & cari Menu. Dijaga `uji_menu_baru.py jalur_menu`: tiap "Menu › …" di kode = laci / baris / tab yang ada (menu-logika.js, menu.js
  `JUDUL_SISTEM` & `TAB_SISTEM`).
- **Perangkat hilang atau rusak (sanggahan #121)**: tombol "<nama> sudah tidak dipakai" (butir ⛔ "Semua perangkat berdenyut dalam 24 jam terakhir", kartu
  Kunci bulan) HANYA untuk perangkat yang diam > 24 jam DAN laporan terakhirnya antrean 0 & ditolak 0. Perangkat diam yang masih melaporkan antrean / ditolak
  kini disebut namanya di ket butir itu ("tidak bisa dinyatakan tidak dipakai dari sini"; tawaran "nyatakan sudah tidak dipakai" hilang bila tidak ada
  perangkat yang bisa), dan ket butir itu + butir "Tidak ada perangkat yang masih menyimpan antrean" menunjuk catatan "Prosedur pulih darurat", butir
  **"Perangkat hilang atau rusak"** (`kunci-periode-logika.js KP_BUTIR_HILANG` / `KP_KALIMAT_HILANG`; tolakan `susunLupakanPerangkat` memakai kalimat yang
  sama). Dulu rujukannya hanya di tolakan `susunLupakanPerangkat`, yang tidak tercapai dari layar. Butir prosedur itu lahir di PR #119 — gabungkan #119
  dulu; `uji_kunci_periode.py` mencocokkan nama butirnya dengan `docs/prosedur-pulih-darurat.md` begitu butirnya ada (sebelum itu dicetak MENUNGGU). Petunjuk
  daftar siap-nyala Hemat baca (`hemat-baca.js HB_TANDAI_TIDAK_DIPAKAI`): butir itu SELALU ada di daftar periksa kunci bulan (selama ada bulan yang bisa
  dikunci); yang bersyarat TOMBOLNYA — teks butir, label tombol & nama butir prosedur dicocokkan dengan daftar periksa oleh `uji_denyut_per_akun.py`.
- **Perkiraan kuota (C1)**: kalimat pertama menyuruh MENUTUP aplikasi di iPhone/iPad/HP lain sampai pita "Tahun … terkunci dan arsipnya habis" (tiap perangkat
  yang terbuka membaca ±sekali muat lagi) dan menyebut sisa baca hari itu (`sisaBaca` = batas Spark − baca ritual). MEPET menyebut perangkat lain, muat ulang,
  dan tulisan toko. TIDAK MUAT (keputusan owner 8 Okt, K11): tetap mulai hari itu; besoknya toko TUTUP sampai sesudah reset kuota, "Lanjutkan" dari perangkat
  yang sama, tunggu arsip habis. Sanggahan #121: jumlah hari kuota = batas terberat (tulis / hapus / baca) dibulatkan ke atas (`perkiraanKuota().hariKuota`).
  Lebih dari satu hari tambahan (setahun penuh — tutup buku 2027, proyeksi `docs/uji-rules-v7.md`: BEBERAPA hari) → "butuh ±N hari kuota berturut-turut
  (sampai ±tanggal): toko TUTUP tiap hari mulai besok sampai pita "Tahun … terkunci dan arsipnya habis" muncul — tiap hari sesudah reset ketuk Lanjutkan dari
  perangkat yang sama" (bunyi K11 2028 "toko tutup sesudahnya sampai Lanjutkan & arsip habis"; bagian 2028-nya masih ditanyakan ulang ke owner, PR #118).
- **PDF pegangan SPT (K2)**: `tutup-buku-logika.js bkPdfSpt` — dipakai kalimat potret gagal & jalan baris pajak kartu pemeriksaan.
- **Tutup buku tahun lalu selesai? (C3)**: `bkTahunSelesai` — berita acara yang ADA dan belum selesai (berjalan / terkunci / membatalkan) = belum, SEBELUM
  cabang yang membaca catatan hidup (dulu terkunci + arsip habis lolos sebagai "tanpa catatan" → Beranda menyuruh mengunci Januari). `bkPerhatian` selalu
  menyebut tutup buku / pembatalan yang belum tuntas (dulu diam sepanjang fase terkunci, juga selama angka DOBEL). Data tidak berubah; kunci tetap ditolak.
- **Unduhan tutup buku (C2)**: kabar cadangan SEBELUM / SESUDAH & arsip menyebut ukuran persis berkas (1 KB = 1.000 byte seperti Finder/Files, + byte) dan
  "buka Unduhan/Files, pastikan berkasnya ada dan ukurannya sama, lalu salin ke luar perangkat ini" — `a.click()` tidak memberi tahu apa pun. Unduhan
  SUNGGUHAN dari web app layar penuh ditolak ("buka lewat tab peramban di Mac"); latihan tidak. Pemeriksa layar penuh SATU fungsi `jual-logika.js webAppMandiri`
  (Jual & Uang).
- **Minta didaftarkan (T6)**: permission-denied (permintaan kedua; rules tanpa allow update) = "Kalau sudah pernah menekan Minta didaftarkan, permintaannya
  sudah sampai — tunggu owner menyetujui (Menu › Toko ini › Peran & persetujuan). Kalau belum pernah, hubungi owner." (`akses.js kalimatPermintaanGagal`, tanpa
  nomor versi rules); kode lain = "gagal terkirim (kode) — cek internet, coba lagi". Sesudah terkirim, tombol & kolom nama tidak ditawarkan lagi (ingatan per
  sesi: akun bukan-owner tidak bisa membaca permintaanAkses, jadi permintaan yang DITOLAK owner tidak terlihat — kalimatnya menyuruh muat ulang lalu minta lagi).
  `firestore.rules*` tidak disentuh.
- **Modal awal 8 Agu (keputusan owner 8 Okt, K9 — dibiarkan, tidak dicatat)**: berita acara tutup buku (tepat sesudah "Laba tinggal") dan Neraca berkop (bila
  catatannya menyebut beda "belum terjelaskan buku"; juga kertas Neraca tanggal pilihan) memuat SATU kalimat tetap `laporan-logika.js LP_KALIMAT_MODAL_AWAL`;
  angka pastinya urusan konsultan. Objek `neracaPada` tidak berubah (layar Neraca & ASAP GLOBAL). Bunyinya SEJALAN dengan catatan mesin
  `neracaPada` (titik kas yang pernah disetel ulang, stok awal sebelum sistem): posisi awal disebut bersama titik kas & catatan tidak lengkap, bukan
  satu-satunya asal (8 Okt: bunyi "itulah asal" dilunakkan — asal per sumber belum dihitung, jadi kalimat tidak boleh mengaku tahu). Di berita acara
  kalimat K9 berdiri sendiri (berita acara tidak memuat baris beda "belum terjelaskan buku").
- Label tanggal di kode & uji (termasuk `laporan.js` dan komentar `uji_safari_webkit.py`): pekerjaan Paket C & sanggahan #111 = 7 Okt (bukan keputusan owner
  8 Okt). Label di bab Paket C & Hemat baca BACA-DULU ini, juga nama langkah Paket C di `pages.yml`, dibetulkan PR #118 (P6) — tidak disentuh di sini supaya
  tidak bentrok.
- Dijaga (semua dengan kontrol): `uji_tutup_buku_bertahap.py` (S-A8 termasuk beberapa hari kuota, K9, S-P2), `uji_kunci_periode.py` (A2 arsip habis & fase
  DOBEL; perangkat hilang berantrean & nama butir prosedur), `uji_denyut_per_akun.py` (baris diam berantrean, petunjuk siap-nyala = daftar periksa), `uji_periksa_sesudah.py`
  (S8: layar Uang asli — unduhan, layar penuh; S3 jalan pajak), `uji_laporan_baru.py` (K9 Neraca berkop), `uji_menu_baru.py` (jalur Menu, cari "sistem"),
  `uji_akses_baru.py` (minta didaftarkan), `uji_keranjang_tahan.py` (pemeriksa layar penuh). Tidak ada `kasir*.html` yang berubah (`sw-kasir.js` tetap).

## Hemat baca tahap 1–2 (owner 7 Okt 2026, siap 2027; cabang `perbaikan/hemat-baca`) — saklar bawaan MATI

> **9 Okt 2026: hemat baca MATI SELAMANYA** (owner, sesudah Blaze aktif — bab "Blaze aktif" di akhir berkas). Kode & rules v7 tetap di tempatnya; saklar
> tidak pernah dinyalakan. Langkah "nyalakan ≤ 20 Nov", daftar siap-nyala, dan perbandingan Usage harian di bawah GUGUR.

Keputusan owner K1 (7 Okt): tetap Spark + hemat baca, menyala ≤ 20 Nov. Rancangan & batasnya: `docs/rancangan-hemat-baca.md`; uji rules:
`docs/uji-rules-v7.md`; jalan darurat: `docs/prosedur-pulih-darurat.md` bagian "Hemat baca". Tahap 1–2 = rules v7 + kode yang MENGECAP tulisannya dan
lapisan dengar baru di balik saklar per perangkat yang bawaannya MATI.

- **Saklar MATI = pendengar persis sebelum 7 Okt** (dicek jsc: satu pendengar server penuh per koleksi + katalog). Yang tetap berubah: `capServer`
  (jam server) di tulisan 48 koleksi hemat lewat `tulisBerkas` / `perbaruiBerkas` / `pulihkanBerkas`; capServer DIKUPAS dari tiap snapshot sebelum memori
  (mesin beku, cadangan, katalog tidak melihatnya); batu nisan `batuNisan/<koleksi>|<id>` di batch hapus koleksi hemat — HANYA sesudah perangkat itu
  terbukti bisa membaca `batuNisan` (aturan v7; 1 baca sekali, `miqbal_hemat_nisan_sah_v1`); denyut `versi: 'baru-c1'` + `capServer` di denyut owner.
- **Saklar NYALA** (owner; Menu › Toko ini › Perangkat & antrean › Hemat baca, dua ketukan, aplikasi dimuat ulang; mati darurat `/baru/?hemat=mati`): koleksi hemat
  lewat `hbSesi` (`baru/js/data/hemat-baca.js`, murni) — simpanan perangkat (V) + delta `capServer > B` (S) + batu nisan (N) + baca penuh kueri sendiri (F);
  baca penuh harian per toko (dokumen `aturanToko/hematHarian`); pendeteksi tanpa cap di tiap baca penuh; penulis tanpa cap dari denyut; hitungan server;
  rem kuota; satu tab per peramban (kunci tab di app.js sebelum Firestore dimulai); pendengar simpanan hidup; uang-kritis & katalog kasir dijaga.
- Kasir darurat **kasir-v33** ("versi 7 Okt"): nota lewat REST `:commit` + `updateTransforms capServer REQUEST_TIME` (tanpa updateMask); denyut tetap PATCH.
  `:commit` yang DITOLAK → sekali lagi CARA LAMA (PATCH tanpa cap, `updateMask` = kolom karcis; cap yang sudah ada di server dibiarkan) sebelum karcis
  dinyatakan ditolak — kirim ulang sesudah jawaban hilang lolos `tulisUlangSama` di v6 / v3 juga (tinjauan 7 Okt).
  Rantai versi: `sw-kasir.js`, `VERSI_APLIKASI`/`LABEL_VERSI`, `KK_VERSI_KASIR_TERBARU`, `HB_VERSI_KASIR_CAP`, literal `uji_antrean_kasir.py` &
  `uji_katalog_kasir.py`; hash CSP kasir darurat ditulis ulang (`uji_csp.py --pasang`).
- **Rules v7** = v6 + `ulangKasirBercap()` (update penjualan kasir@: hanya `capServer` yang beda — jam server, atau DIBUANG kiriman ulang HP kasir-v32)
  + blok `batuNisan`; `firestore.rules.v6` disimpan utuh. `periksa_rules.py` menuntut
  isi lain SAMA dengan v6 (+ 10 kontrol v7; kontrol lama tetap wajib tertangkap pemeriksa khususnya).
- Uji: `alat-uji/uji_hemat_baca.py` (+ `--kontrol`, 35 kerusakan) — murni, server mainan (jam perangkat mundur/maju, absen > 14 hari, hapus dalam/luar
  jendela delta, Console tanpa cap, HP kasir lama, jadwal 14.00/15.00 WIB per toko, tab mati, rem), firebase.js dengan SDK palsu (saklar mati/nyala),
  statis tiap jalan tulis. `uji_layar_kunci.py` & `uji_denyut_per_akun.py`: SDK palsu ikut mengekspor permukaan baru. `uji_antrean_kasir.py`: server palsu
  memahami `:commit` + kontrol "nota kembali PATCH".

**Tinjauan 7 Okt (penyanggah, sebelum PR)** — dibetulkan: kirim ulang HP < kasir-v33 saat nyala tidak lagi ditolak (rules + pendeteksi tidak menyentuh
catatan lahir tanpa cap di koleksi yang dengar penuh karena gerbang); `capServer` masa depan tidak menggeser jam server perangkat (jam hanya dari gema
denyut); catatan LAHIR ULANG tanpa cap sesudah batu nisannya tampil lagi (bukti baca penuh server di rekam + sentuh lewat isi mentah); temuan pendeteksi
yang gagal dikirim diulang (rekam, ≤ 5 kali); kasir-v33 jatuh ke cara lama bila `:commit` ditolak; baris "statis" siap-nyala benar saat nyala; Bn = jam
baca penuh terakhir; catatan arsip tutup buku bukan "hilang tanpa kabar"; umur denyut = jam server saat terlihat berubah; kontrol (c) semantik. Rincian &
uji: `docs/rancangan-hemat-baca.md` bagian "Tinjauan 7 Okt". Saklar MATI dibuktikan lagi: firebase.js cabang vs `main` di jsc — pendengar, memori,
tulisan (selain cap jam server yang disengaja), simpanan, pendengar staf SAMA.

**Kelengkapan — SATU sumber (7 Okt, #111 × Paket C)**. `hemat-baca.js hbBelumLengkap` menjawab, per koleksi hemat di perangkat ini, apakah datanya LENGKAP
untuk keputusan final dan sebabnya (kalimat toko). Dua jenis: **"periksa"** = belum terperiksa dengan server (arti `terperiksa` sejak 7 Okt + tab yang
berhenti — dibuktikan di 16384 kombinasi keadaan; tab berhenti / kalah kunci tab, simpanan belum terbaca, batu nisan belum dicocokkan, dengar penuh / baca penuh
masih berjalan, baca penuh wajib tapi ditunda rem kuota / gagal, ubahan bercap belum dicocokkan, hitungan server belum cocok) · **"harian"** = hitungan cocok
tapi BELUM ADA BACA PENUH sejak kuota baca terakhir direset (hari KUOTA: 14.00 WIB s/d 31 Okt, 15.00 WIB sesudahnya — kalimatnya menyebut jam itu, bukan "hari
ini") — oleh perangkat ini maupun baca penuh harian toko yang selesai TANPA temuan tertunda untuk jenis catatan itu (ubahan tanpa cap jam server sejak baca
penuh terakhir bisa belum terlihat; dengar penuh = lengkap). `terperiksaK` (gerbang katalog kasir, uang-kritis, pil kepala, tanda salinan perangkat toko.js)
kini DITURUNKAN dari sumber ini.
`hbSesi.belumLengkap()` / `keadaan().belumLengkap` → `firebase.js hematKeadaan()` (mati / staf: tanpa kolom) → `app.js` (lokalPerangkat Uang, opsi `hemat`
Laporan). Yang memakai: kartu Pemeriksaan sesudah tutup buku (`pstKurang` "?"), daftar periksa **kunci bulan** (⛔ butir `hemat` — potret angka bulan dibekukan
di riwayat), **Lanjutkan / Batalkan tutup buku** (`bkSambungan`), gerbang **g7** (dibaca penuh sesi ini DAN lengkap — di layar langkah 1 DAN di pintu
`susunKunci`), **perkiraan kuota** tutup buku ("?" — tidak dihitung dari data setengah), **Laporan › Pajak** (pita "?", rekap konsultan / catat setoran /
omzet tahun lalu dari sistem DITAHAN, draf tetap), **dokumen Laporan untuk bank / kartu kredit** (Rekap Omzet Bulanan & Bukti Omzet = `pjOmzetSistem`,
penjualan & retur; Neraca, laporan berkop laba-rugi / arus kas & paket bank = seluruh buku — DITAHAN "<judul> ditahan — angkanya belum bisa dipastikan: …",
nomor cetakan tidak terpakai), panel Hemat baca (berapa jenis catatan belum lengkap PER SEBAB, tombolnya di sana). **Tutup hari & titik kas** tetap dijaga
`pastikanSegar` (hitungan server ≤ 2 menit, jenis "periksa" — rancangan K1; "belum dibaca penuh sejak reset" tidak menahan tutup hari: memaksa ±9 rb baca saat
rem kuota menahan baca penuh harian bisa menghabiskan kuota — HP kasir 429). **Tidak disambungkan** (sengaja, keputusan berikut): Stok › Cocokkan (opname
menulis selisih dari buku perangkat) — belum dijaga hemat; tanpa internet dulu pun sama (simpanan perangkat). Rekap harian (satu hari, bukan dokumen untuk
bank) dan dokumen kecil (nota, kuitansi — satu catatan) juga tidak ditahan. Saklar mati: semua di atas sama persis (`uji_periksa_sesudah.py --banding=<ref>` —
kartu, gerbang, kunci bulan dari LAYAR, pintu susunKunci, Lanjutkan, HTML Uang, Pajak & dokumen Laporan + hasil ketukan keluar). Uji: `uji_hemat_baca.py` bagian K
(+ kontrol K1–K15), `uji_periksa_sesudah.py` S7/S7b/S7c/S7d (+ kontrol hemat, asap cadangan lokal: nyala & lengkap = mati; nyala & belum dibaca penuh = 13 "?" 0 ✗).

**Sanggahan 7 Okt (adversarial atas adc85b3)** — dibetulkan: (1) baca penuh harian TOKO menulis `selesai` hanya sesudah antrean temuan pendeteksi habis
(sentuhan / batu nisan terkirim); yang gagal permanen (5×) atau DILEWATI karena bulannya terkunci (`sentuhCap` kini melaporkan `lewat`, dulu dibuang diam-diam)
dihitung per jenis catatan → `temuanTunda` di `aturanToko/hematHarian` → perangkat lain "harian" untuk jenis itu ("punya ubahan yang ditemukan baca penuh
harian toko tapi belum sampai ke perangkat ini — ketuk …"); dulu perangkat lain melapor LENGKAP padahal ubahan Console tidak pernah sampai. (2) Tab yang kalah
kunci tab (`firebase.js berhenti`, `_hemat` tidak di-null-kan) melapor semua jenis catatan "periksa — tidak diperbarui lagi di tab ini, muat ulang aplikasi";
uang-kritis & katalog menolak. (3) Dokumen Laporan untuk bank ditahan (di atas). (4) Pintu `susunKunci` memeriksa g7 dengan `lokal()` layar. (5) Kalimat: jam
reset kuota disebut ("sejak kuota baca direset pukul 14.00 WIB"), 429 = "kuota baca hari ini habis — ketuk … sesudah pukul HH.MM WIB", sebab satu jenis catatan
tidak dipinjamkan ke yang lain ("…; 2 jenis catatan lainnya <sebabnya>"), "(n jenis catatan)" sebelum petunjuk (bukan "(n bagian data)" di belakang kurung menu),
"di perangkat ini … perangkat ini" tidak berulang. (6) Uji: `cekSatuSumber` membandingkan dengan rumus 7 Okt yang DITULIS ULANG atas keadaan sesi nyata (dulu
tautologis), kasus K4 (baca penuh sesi ini + putus internet; kontrol K4 kini berbunyi di sana, bukan di B9), K5 (tab berhenti), K6/K6b/K6c (klaim + sentuhan gagal
sekali / permanen / bulan terkunci), pembanding mati menggambar kartu kunci bulan dari layar & menolak pembanding kosong.

**Audit P5 (8 Okt) — hemat baca × arsip tutup buku.** Arsip tutup buku menghapus tanpa batu nisan; perangkat owner yang hemat bacanya NYALA dan tertutup
selama ritual dulu membuka dengan catatan tahun lalu dari simpanannya SEKALIGUS saldo pembuka yang dibawa S (stok, bon, utang DOBEL di Jual, Gudang,
Pelanggan, bon), tirai "memuat" sudah lepas, dan baca penuhnya bisa ditahan rem kuota sampai reset. Kini (`hemat-baca.js` + `firebase.js`): baca penuh karena
tutup buku berubah = **WAJIB** (seperti tombol: menembus rem, tidak turun ke delta; gagal → jeda 10 menit); koleksi **DITAHAN** selama baca penuh sesi itu
belum selesai DAN berita acara belum dijawab SERVER (`acaraServer` dari `fromCache` pendengar `tutupBukuAcara` — berita acara dari simpanan bisa basi) /
tutup buku berubah / simpanan bisa bercampur (rekam `bkCampur`, baca penuh sesudah tutup buku terputus di sesi lalu → memori mulai kosong). Ditahan =
tirai memuat, tanpa S, memori BEKU (isi simpanan saat ditahan + tulisan perangkat ini sendiri lewat `catatTulis`) — tidak pernah catatan arsip + saldo
pembuka sekaligus, juga selama limbo baca penuh. Perangkat yang menjalankan / terbuka selama ritual (dengar penuh) tidak ditahan. Buka biasa: memori tetap
seketika dari simpanan, tirai menunggu satu jawaban server berita acara. Tanpa internet: tirai tidak menggantung. Uji `uji_hemat_baca.py` B1, B2, T6b–T6g,
C14, C15 (+ 17 kontrol P5a–P5f); rincian: `docs/rancangan-hemat-baca.md` bagian "Hemat baca × arsip tutup buku". Butir "Perangkat lain sesudah ritual" di
prosedur tetap: tunggu "memuat…" / "memeriksa data" hilang sebelum berjualan (perangkat hemat baca MATI tetap bisa dobel sementara).

**Sanggahan P5 (8 Okt).** (1) Mac yang menjalankan ritual, ditutup di tengah ritual (K11 TIDAK MUAT) lalu dibuka lagi: dulu memori KOSONG sampai server
menjawab berita acara (sisa arsip di Uang › Tutup buku terbaca habis) — kini memori kosong hanya bila simpanan bisa bercampur DAN berita acara yang terbaca
(simpanan atau server) tidak menyebut tutup buku berjalan; berganti → ditentukan ulang. (2) Tersambung tapi server diam (kuota baca habis sampai reset, sinyal
lemah): dulu tirai "memuat" menunggu tanpa batas — kini siap sesudah 30 detik dari simpanan (memori tetap beku, belum terperiksa), kabar, kelengkapan &
penolakan uang-kritis menyebut "server belum menjawab sejak aplikasi dibuka", bukan "tunggu sebentar". (3) Koleksi yang dengar penuh karena penulis tanpa
cap (bukan karena tutup buku berjalan) juga ditahan; tahan berakhir saat dengar penuh TERKINI (memori tidak tertinggal beku selagi uang-kritis menganggapnya
segar). (4) Server mainan: pendengar simpanan berbunyi hanya bila isinya berubah — baris pelepas memori beku kini dijaga. Uji T6e2, T6e3, T6h, T6i, T6j
(+ 14 kontrol); kalimat prosedur "Perangkat lain sesudah ritual" kini membedakan hemat baca NYALA (tidak dobel, angka lama/kosong) dan MATI (dobel sementara).

**Sanggahan kedua P5 (8 Okt).** "Tirai memuat" di dua paragraf di atas = pil kepala "memuat…" saja: `/baru/` tidak punya tirai yang menutup layar (siap hanya
melepas penjarangan gambar), jadi MEMORI satu-satunya pelindung. (1) PENGHALANG BERSAMA: selama ada jenis catatan yang menunggu baca penuh karena tutup buku,
SEMUA koleksi hemat beku dan dilepas serentak (dulu per koleksi → batchMasuk sesudah ritual + penjualan 2026 = stok terpotong dua kali). (2) Berita acara tidak
lagi "sekali dijawab server, tetap dijawab": putus / SDK menandai "dari simpanan" → memori dibekukan saat itu; tersambung → ditahan sampai dijawab lagi. Tahan
yang mulai di tengah sesi dibekukan seketika; bila berita acara berganti selagi S menempel (tidur tanpa kabar) → disembunyikan. (3) Memori kosong hanya bila
tidak ada keadaan utuh (bercampur, beda zaman, tengah sesi tidak aman) dan DISEBUT: kabar "Angka disembunyikan (tampil kosong — bukan nol) …" & kelengkapan
"disembunyikan sampai dibaca penuh …", didahulukan dari server diam / F gagal. Simpanan setengah ritual dipakai hanya oleh PEMEGANG ritual atau bila server
menjawab ritual berjalan (dulu semua perangkat → iPad dobel saat server diam). Bercampur ditandai bila simpanan benar-benar berubah selama ditahan, bukan saat
F dipasang. (4) Kabar dihitung dari keadaan (tidak basi); server diam + simpanan tidak dipercaya tetap memuat; tanda server diam dihitung dari saat tersambung;
uang-kritis menolak selama memori beku apa pun. Uji T6k–T6v + C14 (M31), kontrol P5g–P5l, M14, M20, M31; rincian: `docs/rancangan-hemat-baca.md` bagian
"Hemat baca × arsip tutup buku".

**Lensa hari biasa (audit PR #122, 8 Okt).** Putus = memori beku juga di hari biasa; catatan yang dihapus perangkat ini lalu ditulis lagi dengan id sama
(katalog harga id = merek, kartu pelanggan id = nama, MDR tutup hari diulang) dan hapus yang ditolak server dulu hilang dari memori selama beku. Kini catatan
yang disentuh perangkat ini (tulis ATAU hapus) mengikuti simpanan perangkat (`hemat-baca.js pasokK`); hapus tetap hilang seketika. Uji T6w, T6x + kontrol
P5m. Temuan sedang/rendah lensa yang sama, kini dibetulkan juga: (1) jawaban SERVER baru dari pendengar berita acara sendiri = bukti tersambung (kabar `online`
peramban yang hilang tidak lagi membuat memori beku macet sampai muat ulang); (2) pendengar berita acara yang MATI dipasang ulang otomatis (1, 2, 5 menit, lalu
tiap 5 menit) dan selama itu kabar, kelengkapan & uang-kritis berbunyi "pemeriksaan tutup buku terputus — dicoba lagi otomatis; bila tetap begini, muat ulang
aplikasi …" (bukan "tidak perlu muat ulang"); (3) server diam di tengah sesi disebut "sejak tersambung lagi" / "sejak pukul HH.MM WIB". Uji T6y–T6aa, C16, C17
+ kontrol P5n–P5p; sisa yang masih diakui: `docs/rancangan-hemat-baca.md` bagian "Sisa yang diakui — lensa hari biasa".

### Langkah sesudah tahap ini (tahap 3+, BUKAN di cabang ini)

Status sesudah PR #111 digabung: langkah 1–2 SELESAI; langkah 3–7 = tugas owner (sesudah 13 Okt tidak ada lagi yang mengerjakannya untuk owner).

1. **SELESAI 7 Okt 2026 — Rules v7 FINAL TERBIT 18.25 WIB** (Playground, dokumen uji dihapus, Publish; sidik isi editor = versi aktif = `firestore.rules`
   repo, SHA-256 `e0ed6a975dd5…`, 49.960 byte). Nota kasir darurat dari HP penjaga yang masih versi lama masuk 18.27. Rincian & batas Playground:
   `docs/uji-rules-v7.md` bagian "Hasil Playground". (Dulu langkah ini berbunyi "terbit DULU — JANGAN merge sebelum itu".)
2. **SELESAI 7 Okt 2026 21.25 WIB — cabang digabung** (PR #111, `9491bf7`; saklar MATI — baca belum berubah). Job Pages di `main` hijau (run
   37636513613); run PR sebelumnya hijau termasuk Uji rules di emulator, Gladi tutup buku & Uji beban peramban.
3. **HP penjaga** dibuka sekali sampai bilah atas "versi 7 Okt" (kasir-v33). **Semua tab `/baru/`** di tiap perangkat dimuat ulang (denyut `baru-c1`).
   **Belum ditandai**: baru ditandai sesudah owner melihat denyut kasir-v33 di Menu › Toko ini › Perangkat & antrean. Muat ulang semua tab tetap tugas
   owner.
4. **Daftar siap-nyala hijau 3 hari berturut-turut** (Menu › Toko ini › Perangkat & antrean › Hemat baca): aturan v7 terbukti · tanpa tab `/baru/`
   lama / sistem lama 7 hari · semua HP kasir ≥ kasir-v33 dalam 14 hari · tiap perangkat owner `baru-c1` antrean 0 · tanpa catatan baru tak bercap.
5. **Owner menyalakan** di tiap perangkat owner (tiap perangkat membaca penuh sekali, ±9 rb baca; nyalakan berselang, bukan sekaligus).
6. **Owner membandingkan tagihan baca** (Console › Firestore › Usage; langkahnya juga di `docs/prosedur-pulih-darurat.md` bab "Hemat baca"):
   (a) sehari SEBELUM perangkat pertama dinyalakan, catat jumlah baca harian di Usage sebagai patokan — panel Hemat baca hanya menampilkan "Perkiraan
   baca hari ini" saat NYALA, jadi patokan "sebelum" hanya ada di Usage; (b) hari nyala jangan dipakai pembanding (tiap perangkat membaca penuh sekali,
   ±9 rb baca); (c) pada hari kuota sesudahnya, sesaat sebelum reset, tulis angka "Perkiraan baca hari ini … toko ±N" (Menu › Toko ini › Perangkat &
   antrean › Hemat baca) lalu cocokkan dengan Usage hari yang sama; (d) kalau Usage tidak turun, jauh di atas perkiraan, mendekati 50 rb, atau HP kasir kena
   kuota habis (429) → matikan hemat baca per perangkat. Batas angkanya owner yang menentukan.
7. Sesudah nyala: ubah data lewat Console → tekan "Saya baru mengubah data lewat Console"; tutup buku 2026 (sesudah 1 Jan 2027 15.00 WIB) dimulai
   sesudah "Baca penuh sekarang" di perangkat pemegang (butir g7 daftar periksa tutup buku — g6 = stok minus & kelebihan bayar, paket A).

## Rules v7 FINAL & tutup buku tahun berbulan terkunci lewat PINTU (owner 7 Okt 2026; cabang `perbaikan/hemat-baca`, PR #111)

Owner menerbitkan rules **SEKALI** lewat Console, jadi semua yang butuh rules dikumpulkan di cabang ini. `firestore.rules` = v6 + lima ubahan (kepala berkas;
Playground `docs/uji-rules-v7.md`): (1) hemat baca (kirim ulang kasir@ bercap, batu nisan) · (2) permintaan nego staf (`persetujuan`: create
`stafMintaNego`, baca ben/karyawan) · (3) `fotoBon` (owner, bentuk & ukuran dibatasi, tanpa ubah — paket E-2) · (4) kasir@ dipangkas jadi kasir darurat
saja (nota `penjualan` + kirim ulangnya, denyut `perangkatStatus`, katalog `ringkasanKasir`; dicabut: `piutangMutasi`, `stokBahanLiteran`, `logAktivitas`,
`pengaturan/aksesKasir` — diperiksa dari kode `kasir-darurat-nominal.html`) · (5) **pintu tutup buku**.

**Kenapa pintu (K8 "pengecualian sempit")**: kunci bulan berbentuk awalan; mulai 2027 tahun yang ditutup SELALU punya bulan terkunci, dan arsip memindah
SEMUA catatan ≤ 31 Des (juga saldo pembuka tahun lalu yang bertanggal Januari / utang tertua). Tanpa pintu: tutup buku 2027 mustahil, dan butir A2 menahan
kunci 2028 → buntu Januari 2028.

**Bentuknya** — server (`firestore.rules`: `pintuTahun`, `pintuTulis`, `pulihArsip`, `pintuHapus`, `pintuTitik`, `pintuSah`, `salinanArsip`, `kolPembuka`,
`titikSebelum`, `arsipSah`, `acaraBaru`, `acaraTutupPintu`) dan perangkat (`baru/js/data/kunci-periode.js`: `KP_ID_PINTU`, `KP_KOLEKSI_PEMBUKA`, `kpPintu`,
`kpLewatPintu`, `kpTitikSebelum`, `kpNilaiKiriman(…, pintu)`, `kpPecahBiaya`; `toko.js` `pintuDari`) memakai aturan yang SAMA:
- dokumen `pengaturan/pintuBuku = { tahun: Y, status: 'berjalan' | 'tutup', sampai }`; dibuka OWNER hanya untuk **tahun lalu**, `sampai` ≤ jam server +
  72 jam (aplikasi menulis 48 jam menurut jam perangkat), dan hanya di atas berita acara `tutupBukuAcara/Y` yang **sudah ada SEBELUM kirimannya** (rules
  `get`, sanggahan rules 7 Okt) berjalan / terkunci / membatalkan, dimulai sesudah 31 Des Y. Karena itu ritual berbulan terkunci mengirim berita acara
  'berjalan' SENDIRIAN dulu (`rencana.acaraDulu`; pintu di kiriman 2), dan pembatalan lanjutan dari 'dibatalkan' menulis 'membatalkan' sendirian dulu.
  Pintu tinggal < 12 jam dibuka lagi: sebelum arsip (`uang.js` `bukaPintu`), di kiriman lanjutan pertama (`lanjutBuku`), di kiriman pembatalan pertama
  (`susunBatal`). Ditutup (status `tutup`) bersama berita acara `selesai` / `dibatalkan` — rules MENOLAK selesai / dibatalkan selagi pintu tahun itu
  terbuka (`acaraTutupPintu`), berita acara baru wajib berbentuk tutup buku sungguhan berjam mulai = tanggal server ± 1 hari (`acaraBaru`), dan hanya
  berita acara 'dibatalkan' yang bisa dihapus — pintu tidak pernah terbuka untuk tahun yang sudah selesai.
- selama terbuka, untuk catatan bertanggal ≤ Des Y di bulan terkunci, hanya: buat / hapus saldo pembuka Y (`tutupBuku` + `tahunDari: Y`) di 10 koleksi
  pembuka (`kolPembuka` = `KP_KOLEKSI_PEMBUKA` = `CACHE_PEMBUKA`) · hapus catatan yang salinannya di `arsipTahun/'Y|koleksi|id'` sesudah batch SAMA PERSIS
  dengan catatannya (`salinanArsip`; hanya `capServer` boleh beda) · kembalikan dari arsip dengan isi sama · titik kas 31 Des Y atau persis `titikSebelum`
  berita acara Y. Salinan arsip sendiri terikat (`arsipSah`): bentuk `'Y|koleksi|id'` untuk koleksi yang diarsip, dan salinan catatan bulan terkunci =
  catatan aslinya sebelum batch. **Tidak ada pintu untuk ubah**, untuk catatan bulan terkunci lainnya (nota / uang keluar bertanda `tutupBuku` tetap
  ditolak), untuk `pindahUang` / `slipUpah` (tidak diarsip), untuk kasir@ / staf.
- access call: saldo pembuka / titik 31 Des 2, titik kembali 3, arsip 3 + salinan 1–2, pengembalian 3, buka pintu 1, berita acara selesai / dibatalkan 1;
  arsip & pengembalian di `firebase.js` dipecah `kpPecahBiaya` (≤ 18 catatan DAN ≤ 18 access call; arsip bulan terkunci = 3 catatan per potongan, bulan
  lampau terbuka 9). `perkiraanKuota` & pita "n kiriman lagi" ikut menghitungnya (tiap access call = 1 baca di tagihan Firestore).
- `tahunBuku`: tahun berbulan terkunci kini `bolehSungguhan` (dulu ditolak) dengan `perluPintu`; tanpa bulan terkunci (tutup buku 2026) = tanpa pintu, jalur
  dan kirimannya sama dengan sebelum v7.

**Uji**: `alat-uji/rules_mini.py` = penafsir mini bahasa rules (bagian yang dipakai berkas ini; sepakat dengan model v6 di semua kasus berita acara).
`periksa_rules.py`: v7 = v6 + PERSIS ubahan di atas, bentuk pintu persis, dan SEMUA kasus Playground ★ dinilai penafsir (id kasus = `docs/uji-rules-v7.md`).
`uji_tutup_buku_2027.py`: kotak pasir — tutup buku 2026 (tanpa pintu) lalu 2027 dengan Jan–Nov terkunci lewat `jalankanBuku` / `jalankanBatal` /
`bukaPintu` uang.js APA ADANYA; server tiruan mencatat tiap batch dan TIAP batch dinilai teks `firestore.rules` (≤ 18, perkiraan layar = hitungan server);
periksa ulang sama persis; Batalkan mengembalikan SEMUA catatan persis; Desember ikut terkunci (titik kas & modal 31 Des); arsip putus + pintu kedaluwarsa →
Lanjutkan; 30 nama berutang (kiriman dipecah, lanjutan membuka pintu lagi); percobaan mengubah catatan terkunci lain ditolak rules DAN penjaga klien.
Sanggahan rules 7 Okt (rules): salinan arsip sampah / berisi lain / karangan, "saldo pembuka" di nota & uang keluar, titik kas mundur, berita acara + pintu
dalam satu kiriman, pintu tahun lain, berita acara selesai tanpa menutup pintu, hapus berita acara selesai — DITOLAK; pembatalan lanjutan dari 'dibatalkan'
diterima. Papan persetujuan & Buku Nego owner menghitung ulang angka permintaan nego (`ngPeriksaMinta`: barang, harga minta, jumlah + katalog sekarang);
permintaan nego tidak ikut "setujui semua yang kecil".

**Langkah owner** (urutan lengkap di isi PR #111 & `docs/uji-rules-v7.md`): Playground + Publish v7 ✓ (7 Okt 18.25 WIB) → satu nota kasir darurat masuk ✓
(18.27) → merge PR #111 ✓ (7 Okt 21.25 WIB, `9491bf7`) → HP penjaga dibuka sekali (kasir-v33; ditandai sesudah owner melihat denyutnya di Perangkat &
antrean) → ~~hemat baca dinyalakan menurut daftar siap-nyala (≤ 20 Nov)~~ GUGUR 9 Okt (Blaze, hemat baca mati selamanya). Tutup buku 2027 (Januari 2028)
tidak perlu langkah rules apa pun lagi.

## Keputusan owner 8 Okt 2026 — K9–K12 (siap 2027)

- **K9** modal awal 8 Agu DIBIARKAN, tidak dicatat: berita acara tutup buku & Neraca berkop memuat SATU kalimat tetap bahwa selisih "belum terjelaskan"
  berasal dari posisi toko sebelum sistem mulai mencatat 8 Agu 2026 (modal awal tidak pernah dicatat), angka pastinya urusan konsultan. Kalimat itu
  dipasang di aplikasi oleh PR #121 (paket P2: `laporan-logika.js LP_KALIMAT_MODAL_AWAL`, dipakai berita acara tutup buku & Neraca berkop). Kalau kalimat
  itu TIDAK tercetak di kertas Neraca berkop / berita acara (PR itu belum digabung), owner menyampaikannya sendiri ke konsultan bersama PDF Neraca 31 Des
  (`docs/prosedur-pulih-darurat.md`, daftar periksa ritual tutup buku).
- **K10** karcis kasir darurat yang isinya ≠ nominal DITERIMA APA ADANYA per kelompok (Agustus kurang; September lebih karena dirinci dua kali oleh sistem
  lama), alasannya tertulis, angkanya diserahkan ke konsultan — JANGAN dirinci ulang (stok terpotong dua kali).
- **K11** — **DICABUT 9 Okt 2026 (Blaze).** Dulu: kartu kuota 1 Jan berbunyi TIDAK MUAT → ritual tetap dimulai sesudah reset, toko TUTUP Sabtu 2 Jan 2027
  (dan beberapa hari sesudah ritual 1 Jan 2028) sampai Lanjutkan & arsip habis. Sejak proyek di paket Blaze kuota bukan batas (kelebihannya ditagih):
  arsip tidak berhenti karena kuota, toko tidak perlu tutup sesudah hari ritual, ritual 1 Jan dini hari (K3: langsung sesudah tutup hari 31 Des, owner 9 Okt); MEPET / TIDAK MUAT di kartu boleh diabaikan
  (bab "Blaze aktif" di bawah).
- **K12** tugas "isi cara bayar dua kedatangan Agustus lewat Console" DITUTUP: tidak dikerjakan — angka sama (`docs/peta-kunci-periode.md` §10).
- Dijaga `alat-uji/uji_dokumen_owner.py` (+ kontrol): proyeksi kuota 2028 dihitung ulang dari rumus kartu, bunyi K11 2028, jalan sementara K9.

## Paket F — bon lama bergulir, dibayar sesudah hapus buku, kartu Biaya (owner 8 Okt 2026, cabang `perbaikan/bon-bergulir-bayar-sesudah-hapus`)

Keputusan owner 8 Okt (sesudah cadangan 8 Okt diperiksa — asap tutup buku LULUS): utang lama ke satu pemasok **dikonfirmasi pemasok** dan BERGULIR (tanggalnya
selalu tanggal pembelian terakhir); piutang yang tidak pernah dibayar/dicicil DIHAPUS BUKU tapi catatannya tidak boleh hilang; bon pemasok kertas sudah cocok,
yang salah jumlah pembayaran (owner membetulkannya sendiri di Bon pemasok › Betulkan).
- **F1 bon lama bergulir** — kartu pemasok `pemasokCatatan.bonLamaBergulir` (pilihan "bon lama ikut kedatangan terakhir"). SATU aturan di
  `bon-pemasok-logika.js` `petaGulir()` / `gulirBon()`: bon lama (saldoAwal) pemasok itu memakai tanggal kedatangan terakhir untuk umur, jatuh tempo &
  status — dipakai Bon pemasok (`susunBon`, juga dasbor), Menu (`mnUtang`), Pengingat (`ssSumberPengingat`); Beranda (`susunPerhatian`, sejak LL-9 3 Des 2026)
  juga — umur bon bergulir di "bon tertua" dihitung dari kedatangan terakhir (dulu bonnya dibuang dari "bon tertua"). Tanggal bon di dokumen, nilai, sisa, total TIDAK berubah (pembayaran tetap menulis `bonTanggal` asli). Tanpa rules baru.
- **F2 dibayar sesudah hapus buku** — `bon-logika.js susunBayarSesudahHapus`: catatan `hapusBuku` BERNILAI MINUS (`balikHapus: true`) + `bayar`, satu kiriman;
  bila bayarnya sudah tercatat (status `lebih`) cukup hapus buku minus. Mesin beku tidak disentuh (menjumlah nominal apa adanya). Laporan `lpJalanBon`
  membuka lagi bon yang ditutup hapus buku (margin ditarik dari `dihapus`, lalu dilepas pembayaran) — diterima tunai naik sebesar uangnya, tanpa dobel.
  Layar Pelanggan › Bon: daftar "Dihapus dari buku" (jejak + pintu ke lembar), tombol hanya untuk owner. Batas: hapus buku tahun yang sudah ditutup buku.
- **F3 kartu Biaya dasbor** — baris negatif (susut & selisih stok minus) ikut kartu, jadi baris menjumlah ke "Semua biaya" (asap cadangan 8 Okt menemukannya).
- Dijaga: `uji_harga_baru` (+F1, asap: bon lama tiap pemasok seandainya bergulir), `uji_menu_baru` (+F1 Menu & Pengingat), `uji_ringkasan_baru` (+F1 Beranda,
  +F3), `uji_pelanggan_baru` (+F2, asap: hapus buku lalu dibayar kembali satu nama nyata), `uji_laporan_baru` (+F2 margin bon), `peta_akses` (penulis baru) —
  semua dengan kontrol yang wajib berbunyi.

## Blaze aktif — 9 Okt 2026 (keputusan owner; dokumen saja, cabang `dokumen/blaze-aktif`)

Owner berhasil memindah proyek Firebase ke paket **Blaze** (bayar sesuai pakai), dicek 9 Okt di Console › Usage and billing: "Blaze · Pay as you go",
akun penagihan "Firebase Payment" (IDR), **anggaran peringatan Rp50.000/bulan** (email 50 / 90 / 100%) — anggaran = alarm, bukan rem; Firestore tidak punya
batas belanja. Jatah gratis harian tetap (50 rb baca, 20 rb tulis, 20 rb hapus); lewat itu ditagih, tidak ditolak (perkiraan: hari terboros tercatat
78–103 rb baca ≈ Rp16.000/bulan bila tiap hari begitu; hari biasa Rp0; ritual tutup buku < Rp1.000 untuk 2026, < Rp5.000 untuk setahun penuh 2027 —
tarif termahal resmi, kurs ±Rp16.500).

Keputusan owner 9 Okt (menggantikan K1 7 Okt "tetap Spark + hemat baca" dan K11 8 Okt):
- **Hemat baca MATI SELAMANYA** — saklar tidak pernah dinyalakan; tugas "nyala ≤ 20 Nov", daftar siap-nyala hijau 3 hari, patokan & perbandingan Usage
  GUGUR. Dengan saklar mati semua perangkat mendengarkan semua catatan langsung (ubahan Console sampai sendiri; tombol "saya baru mengubah data lewat
  Console" & "minta semua perangkat baca penuh" tidak dipakai). Batu nisan tetap ditulis selama rules v7 (catatan aturan darurat v3 di prosedur berlaku).
- **K11 DICABUT** — tidak ada hari toko tutup sesudah ritual karena kuota; ritual 1 Jan dini hari, langsung sesudah tutup hari 31 Des (K3, owner 9 Okt 2026; alasan "sesudah 15.00 WIB" dulu = reset kuota Spark).
- **Kartu "Perkiraan kuota Firestore" TIDAK diubah kodenya** (owner: dokumen saja): ia masih menghitung batas Spark dan kalimat TIDAK MUAT-nya masih
  menyuruh toko tutup besoknya (`tutup-buku-logika.js perkiraanKuota`, lihat bab Paket A "Perkiraan kuota (C1)") — **MEPET / TIDAK MUAT boleh diabaikan**;
  angkanya tetap berguna sebagai ukuran ritual.
- Yang TIDAK berubah: jangan berjualan / menagih selama arsip berjalan (angka DOBEL); perangkat lain tetap DITUTUP selama ritual (alasannya kini angka
  DOBEL, bukan kuota); satu perangkat (Mac) pemegang ritual; Lanjutkan dari perangkat yang sama kalau terhenti karena sebab lain.

Dokumen yang diperbarui: `docs/prosedur-pulih-darurat.md` (kotak Blaze di kepala, daftar periksa ritual 1 Jan, perangkat sesudah ritual, Jalan mundur,
Buntu 2028, bab Hemat baca), `docs/uji-rules-v7.md` & `docs/gladi-tutup-buku.md` (paragraf K11 & proyeksi setahun penuh), `docs/rancangan-hemat-baca.md`
(kepala: tidak dipakai). `alat-uji/uji_dokumen_owner.py` kini menjaga bunyi K11 yang DICABUT (Blaze, ritual dini hari, TIDAK MUAT boleh diabaikan) — bukan lagi
"toko tutup sesudahnya".

## Paket G — modal FIFO dengan saklar owner (owner 9 Okt 2026, cabang `paket/brief-awal`)

Owner 9 Okt: *"Jangan lupa pakai metode FIFO bukan average. Karena disini barang yang di jual duluan itu barang yang lama dulu."* lalu
*"Terkecuali wadah kotak literan yang di campur memakai average."* Sebelumnya modal per nota & nilai stok = rata-rata SELURUH kedatangan sejak
awal (`hitungStokKarungPerMerk.hppTerakhirPerKg`); keputusan 13 Sep "harga beli terbaru" tidak pernah dipasang. Owner memilih **"Bangun, saklar di lu"**.

- **Saklar** = `aturanToko/catatStok.modalFifoMulai` ('YYYY-MM-DD'). Dokumen catatStok dipilih karena HP karyawan sudah boleh membacanya (rules v7,
  aturanToko read per dokumen) — kasir di HP karyawan menghitung modal nota dengan cara yang sama. Ditulis lewat Stok › HPP (`susunSaklarFifo`):
  hari mulai hanya **besok** atau **1 Jan tahun depan** (bulan lalu tidak berubah, perangkat lain sempat menerima setelan), dua ketukan, dokumen ditulis
  UTUH + `riwayatModalFifo`. Sudah berjalan → hanya bisa dimatikan; nota yang sudah tercatat tidak berubah.
- **Mesin** (`baru/js/mesin/modal-fifo.js`, dipanggil di ujung `hitungStokKarungPerMerk`, MEMBEKUKAN ULANG atas izin owner): berlaku untuk buku yang
  dihitung sampai hari ≥ hari mulai (`mfMasaBerlaku`: masa berjalan ATAU masa yang sudah ditutup di `modalFifoMasa`). Merek karung dijejer jadi lapisan: sisa sehari sebelum mulai bernilai rata-rata saat itu (nilai rak
  TIDAK melompat) + kedatangan & adukan sesudahnya, urut tanggal lalu id. Sisa = lapisan terbaru → `hppTerakhirPerKg` = NILAI sisa per kg (neraca,
  nilai rak, tutup buku tetap `sisa × hppTerakhirPerKg`); `hppKeluarPerKg` / `hppKeluar(st, kg, sudah)` = modal barang yang keluar berikutnya.
  `hppRataPerKg` = angka lama (pembanding). Kunci `Wadah …` ikut FIFO sejak SBW-3 (owner 8 Des 2026: "Literan FIFO jangan pakai average"): lapisannya =
  isi ulang wadah (takar / tuang balik, berurutan) — dulu rata-rata seumur buku.
- **Titik keluar** yang memakai `hppKeluar` / `nilaiSelisihKg`: nota Jual & rinci karcis (`pecahItemsWadah`, dua baris merek sama berurutan, kantong
  literan & wadah repack tetap ditambah), adukan, takar ke wadah (`wbDokPindah`), cocokkan tumpukan & wadah, karung habis di deretan, karantina kembali,
  untung tipis di Menu, kartu modal (margin = harga jual − modal keluar berikutnya; koreksi harga dihitung ulang lewat mesin di cache sementara).
  Literan dari wadah (buku `Wadah …` maupun pecahan model lama ke merek asal) = isi yang paling lama masuk dulu, berurutan dengan baris lain di nota /
  keranjang (SBW-3; dulu `modalRataPerKg` = rata-rata, kini dibuang); modal wadah di rak & Harga (`wbModalPerKg`) dan bongkar wadah membaca depan antrean yang sama.
- **Saklar mati = angka lama persis** (semua uji lama lulus; asap data toko: mesin sama persis dengan tanpa setelan).
- Uji: `alat-uji/uji_modal_fifo_baru.py` (+ `--kontrol`). Asap cadangan 9 Okt: saklar dijadwalkan besok → 56 merek karung, nilai rak Rp81.701.784 →
  Rp81.701.784 (tidak bergeser); pembanding seandainya FIFO sejak 15 Sep: Rp81.684.858. Ritual tutup buku dengan FIFO menyala
  (`uji_tutup_buku_bertahap.py --asap` atas salinan cadangan bersaklar 15 Sep): LULUS, 14 baris sama persis.
- **Tinjauan adversarial 9 Okt (workflow, 24 temuan lolos sanggah) — FIFO yang ditambal:** (1) retur karung utuh saat FIFO menyimpan `hppKembali`
  (irisan depan antrean SAAT retur, `capModalKembali` di retur-logika) dan `hppTaksiranRetur` (pembantu, MEMBEKUKAN ULANG) membacanya — laba bulan retur
  tidak bergeser oleh penjualan sesudahnya; retur tanpa kolom itu = modal rata-rata (`hppRataPerKg`) menurut buku SAMPAI hari retur (SBW-7, owner 8 Des 2026: dulu buku hari ini — laba bulan
  retur bergeser tiap adukan / kedatangan baru; retur kemasan utuh kini juga menyimpan `hppKembali`), saklar mati = rumus lama persis. (2) mematikan
  saklar yang sudah berjalan MENUTUP masanya (`catatStok.modalFifoMasa [{mulai, selesai}]`, selesai = hari mematikan) — mesin (`mfMasaBerlaku`) tetap
  FIFO untuk buku sampai hari di dalam masa itu, jadi neraca bulan lalu / terkunci tidak dihitung ulang; mulai besok rata-rata. (3) katalog HP kasir
  darurat, timbang cepat tutup hari, beberapa pindah buku merek sama dalam satu kiriman (aktivasi / pindahan awal wadah, pindah nama), modal baris
  keranjang (pagar nego) & untung karung utuh di katalog kini memakai irisan FIFO. (4) teks layar modal mengikuti saklar.
- Tutup buku dengan saklar menyala: saldo pembuka per merek = SATU baris bernilai sisa FIFO 31 Des (lapisan dilebur jadi satu harga per merek) —
  1 Jan = titik mulai ulang antrean; nilai neraca sama persis, hanya urutan harga di dalam sisa 31 Des yang hilang (beras berputar dalam hitungan minggu).

## Paket brief awal — 8 butir dashboard & cost control (owner 9 Okt 2026, cabang `paket/brief-awal`)

Owner: *"Gua mau dibangun semuanya."* Asal: dua dokumen riset owner (Dashboard Owner ERP/KPI UMKM, Cost Controlling Toko Beras). Keputusan owner 9 Okt:
isian timbang & mutu OPSIONAL; HET Zona I; angka ambang = bawaan dokumen bertanda perkiraan, bisa diubah di Atur; dasbor tidak dibuat rumus sendiri
(fungsi sumber di layar sumber). Dibangun paralel oleh 5 agen (tanpa Chrome), digabung satu cabang, commit per butir.

| Butir | Layar | Fungsi sumber (untuk dasbor kelak) | Setelan owner | Uji |
|---|---|---|---|---|
| 1 umur piutang + rata-rata hari bon tertagih | Pelanggan › Bon › Garis umur; lembar orang | `bon-logika.js` `tertagihBon`, `sebaranUmurBon`, `kelompokUmur`, `jalanTutupBon` | `aturanToko/pelanggan.umurBatas` [7,30,90], `tertagihHari` 90 | `uji_pelanggan_baru.py` |
| 2 umur stok FIFO, lambat laku, hari stok, perputaran | Stok › Umur & putaran (tab ke-5) | `stok-logika.js` `umBarang`, `umRingkas`, `umFifo`, `umRataCampuran` | `aturanToko/stokUmur` (umur 30, hari stok 30, periode 30) | `uji_stok_baru.py` |
| 3 barang teratas · 4 margin kotor terwujud per merek · 5 susut % per merek | Laporan › Laba › kartu Per merek | `laporan-logika.js` `merekBulan`, `merekTeratas`, `aturMerek` | `aturanToko/merekLaporan` (susut tinggi 1 %, teratas 10) | `uji_laporan_baru.py` |
| 6 selisih timbang · 7 cek mutu saat terima | Stok › Barang masuk (+ kartu Timbang & mutu per pemasok) | `stok-catat-logika.js` `rekapTimbangMutu` | `aturanToko/catatStok.kadarAirMaks` 14, `patahMaks` 25 | `uji_barang_masuk_baru.py` |
| 8 HET per kelas & zona | Harga & Pemasok › Katalog (kartu HET, tanda per sel, periksa sebelum terbit) | `het-logika.js` `hetKatalog`, `hetHargaKasir` | `aturanToko/het` (zona, medium 13.500, premium 14.900, peta kelas) | `uji_harga_baru.py` |

Prinsip yang dijaga semua butir: hitungan yang tergambar menutup (per merek + di luar merek = laba kotor Laporan sampai rupiah; bagian umur = sisa;
tertagih + bagian terpisah = semua bon lunas; kartu HET lima bagian = semua baris katalog); tiga keadaan kosong (belum ditimbang / tidak dicek / belum
dipetakan / belum ada laju / belum bisa dihitung ≠ 0); isian timbang & mutu tidak mengubah totalKg, stok, modal, HPP, bon. Laporan uang membaca modal
TERSIMPAN di nota (`hppTotalSaatJual`) — mengikuti saklar FIFO (Paket G) tanpa rumus sendiri.

Angka toko (cadangan 9 Okt): rata-rata hari bon tertagih 5 hari (55 bon Rp22.270.000; terpisah: dibayar di meja saat beli Rp2.981.500, saldo awal
Rp5.133.000, hapus buku Rp4.231.000); laba kotor Sep Rp12.972.180 menutup per merek, susut & selisih stok −Rp8.164.894 (Ascent −996,79 kg keliling gudang
12 Sep); umur stok tertua Ketan Hitam Sosoh 48 hari, 11 barang lambat laku; 15 kedatangan belum ditimbang; HET belum dipetakan (23 kelas/merek).

Pilihan agen yang menunggu owner (default terpasang): uang dibayar di meja saat beli tidak dihitung tertagih; perputaran memakai kg KELUAR (terjual +
diaduk + ditakar ke wadah), terjual dirinci; umur wadah sejak dituang; susut % se-toko hanya atas merek yang punya selisih tercatat; penjaga HET premium ≥
medium. `stokUmur` belum dibaca staf (perlu DOK_STAF + rules bila mau). Sesudah tutup buku 2026, stok yang dibawa saldo pembuka tampil "tanpa tanggal masuk" di Umur & putaran (modal FIFO tetap memperlakukannya sebagai lapisan bertanggal 31 Des).

## Paket 11 Okt 2026 — nominal karcis bisa dibetulkan · buku kantong kemasan per merek (cabang `paket/karcis-nominal-kantong-merek`)

Owner 11 Okt: *"Pencatatan rinci kasir darurat bisa merubah nominal jumlah. Contoh Rp130.000 bisa diganti Rp135.000. Stok buku kantong kemasan jadi
masing-masing per merek. Jadi terpisah tidak ada kembang/BMW dkk."* Keputusan owner (ditanya di depan): nominal boleh **naik dan turun**, **alasan
wajib**; stok gabungan dipecah lewat **hitung fisik per merek**; modal per lembar tiap merek = **salin modal gabungan**.

**1. Nominal karcis (Jual › Karcis kasir › Simpan rincian).** Tombol "ubah nominal karcis" (dan pil "ubah nominal jadi RpX" saat KELEBIHAN) membuka
kolom nominal + alasan. Drafnya menempel di karcis yang diikat (`karcis.nominalBaru`, `karcis.alasanNominal`) — lepas/simpan = hilang. Hanya karcis
nominal; nota yang dirapikan tetap menutup jumlahnya persis. `karcis-logika.js`: `nominalKarcis`, `teksDampakNominal`, `bukaNominalKarcis`,
`ketikNominalKarcis`, `tutupNominalKarcis`; `hitungKarcis` & `susunRinciDokumen` memakai nominal yang berlaku. Dokumen: baris rincian (+ karcis sisa)
menjumlah nominal BARU; karcis asli TIDAK diubah angkanya — ditandai `dikoreksiOleh` + `nominalDibetulkan` + `alasanNominal` (+ kalimat di
`alasanKoreksi`). Tarik balik rincian mencabut kedua kolom itu, karcis kembali ke nominal aslinya. "Hanya perbaiki cara bayar / nama / nominal"
(barangnya belum diingat) menulis karcis pengganti bernominal baru (`nominalSebelum`, `alasanNominal`). Dampak uang disebut sebelum & sesudah simpan:
omzet hari karcis naik/turun, uang laci (Tunai) / QRIS / bon pembeli ikut. KELEBIHAN tanpa mengubah nominal tetap ditolak (aturan 9 Agu).

**2. Buku kantong per merek.** MESIN DIBUKA (izin owner 11 Okt, `beku2.py --catat`): `JENIS_BAHAN_KEMASAN` = 13 jenis per merek (5 kg Kembang · BMW ·
Putri Agri; 10 kg Kembang · BMW · Putri Agri · Lele; 20 kg Kembang · BMW · Putri Agri · Lele · Persik; 25 kg Kembang), `LABEL_BAHAN_KEMASAN` + lima
label gabungan lama bertanda "(gabungan lama)". Tubuh `hitungStokBahanKemasan` tidak berubah. Lima gabungan lama (`wadah-jual-logika.js`
`KANTONG_GABUNGAN_LAMA`, `kantongLama`) tidak bisa dibeli lagi; selama sisanya belum dipecah ia tetap tampil di rak Kantong, pilihan kantong adukan,
wadah repack, dan rak Wadah Jual (toko tidak berhenti menunggu hitungan). Stok › Kantong punya kartu **Pecah per merek**: owner mengisi hitungan fisik
tiap merek (kosong ≠ 0), lalu `stok-kantong-logika.js` `susunPecahKantong` menulis satu kiriman tanpa uang: selisih vs buku → `opname` di gabungan
(bentuk Cocokkan, laba lewat "Susut & selisih stok", ketukan kedua); seluruh hitungan keluar dari gabungan → `pakai` {pindahMerek}; tiap merek →
`saldoAwal` {pindahMerek, dariJenis} bernilai lembar × modal gabungan; harga jual kantong gabungan (hargaWadah) disalin ke merek yang belum punya harga.
Pengingat "kantong cukup N hari" melewati pindahan (`pindahMerek`) dan gabungan yang sudah 0.

Angka toko (cadangan 9 Okt, hitungan buku per jenis — yang dihitung fisik owner): 5 kg Kembang/BMW ±114 lembar (modal ±Rp1.122), 10 kg Kembang/BMW ±85
(±Rp2.124), 10 kg Putri Agri/Lele ±80 (±Rp3.000), 20 kg Kembang/BMW ±74 (±Rp2.200), 20 kg Putri Agri/Lele/Persik ±92 (±Rp3.791). Tak satu pun
gabungan punya harga jual kantong kosong (yang dijual: 25 kg Kembang Rp3.000, karung bekas Rp1.500).

Uji: `uji_jual_baru.py` (+18 "NK:", 7 kontrol nominal), `uji_stok_baru.py` (+16 "PK:", 11 kontrol pecah), contoh kantong di uji Jual/Stok/gladi
memakai jenis per merek.

## Putaran T1 · langkah 1 — uji cetak USB di Sunmi CPad (16 Nov 2026)

Owner 16 Nov: tablet kasir = **Sunmi CPad 11** + printer **80 mm linerless** di USB **Multi-Function Stand/Base**; **satu akun tablet + PIN per orang**;
kasir darurat pensiun **sesudah tablet terbukti**. Rencana lengkap (T1, T2, B1–B5 B2B) ada di catatan rencana sesi; langkah ini hanya spike cetak.

- `js/inti/escpos.js` — penyusun byte ESC/POS tanpa DOM & tanpa impor. Masukan = `garis` dari `susunStruk()` (struk-logika.js), jadi struk tetap
  hanya menyusun nota tersimpan. 80 mm = 48 kolom, 58 mm = 32; teks dijadikan ASCII (PC437); potong sebagian (bawaan, linerless) / penuh / tanpa potong;
  QR opsional; pulsa laci opsional.
- `js/inti/usb-cetak.js` — kirim byte lewat **WebUSB** (Chrome Android): antarmuka kelas printer didahulukan, lalu kelas vendor; galat menyebut
  langkah yang gagal (gagal klaim antarmuka = layanan printer bawaan Sunmi memegangnya → jalan APK).
- `uji-cetak.html` + `js/layar/uji-cetak.js` — halaman uji yang dibuka owner di CPad (`/baru/uji-cetak.html`): tanpa akun, tanpa Firestore,
  CSP sendiri (`connect-src 'none'`). Cetak struk CONTOH (angka contoh hitung), menampilkan VID/PID & antarmuka printer untuk disalin.
- Belum: struk asli dari layar Jual ke printer USB, mode tablet & PIN — menunggu hasil uji fisik owner (PWA atau APK).
- Uji: `alat-uji/uji_escpos.py` (+ `--kontrol`, 7 mutasi) di CI.

## Putaran T1 · langkah 2 — aplikasi tablet kasir (APK) + struk gaya gambar (16 Nov 2026)

Hasil uji owner langkah 1 di CPad: WebUSB **gagal mengklaim antarmuka 0** printer Sunmi NT320 (VID 0x324f, PID 0x5501); struk lewat RawBT
keluar rapi. Owner: *"maunya tanpa pihak ketiga … jauh lebih bagus, jauh lebih rapi dan jauh lebih profesional"*, logo usaha belum ada.

- **APK** (`apk/`, dibangun `.github/workflows/apk.yml` di runner — Mac owner tetap tanpa Node): Capacitor 7 memuat `server.url` =
  `/baru/` di GitHub Pages (pembaruan sistem tetap lewat terbit biasa; kunci API ber-referrer tetap cocok), `www/galat.html` bila tablet belum
  tersambung saat dibuka. Plugin Java **CetakUsb** (`apk/tambahan/CetakUsbPlugin.java`): `daftar()` & `cetak({data base64})`, klaim antarmuka
  dengan force (yang tidak bisa dilakukan Chrome), antre satu per satu, izin USB lewat dialog Android + penyaring perangkat (printer dicolok →
  "selalu buka" = izin tersimpan). Layar tidak padam selama aplikasi terbuka. Ikon & layar pembuka: logo "M" (owner 23 Nov 2026) — `icon-sistem-512.png` + latar depan ikon adaptif `apk/ikon-depan-432.png` di atas latar hitam malam polos; semua gambar dibuat `apk/ikon_m.py` (ubah geometrinya di sana, jalankan ulang).
  Kunci tanda tangan: rahasia repo `APK_KEYSTORE_B64/PASSWORD`, `APK_KEY_ALIAS/PASSWORD`; tanpa itu APK DEBUG (versi baru = hapus aplikasi lama dulu).
- **Struk gaya gambar** (`js/inti/struk-kanvas.js` + raster di `escpos.js`): garis `susunStruk()` digambar di kanvas 576 titik — kop besar,
  rincian menjorok, TOTAL di pita hitam, garis titik-titik, logo (dithering) — lalu GS v 0 per pita 240 baris. Isi & angka = struk teks.
- **Satu pintu cetak** `js/inti/printer.js`: jalur aplikasi → WebUSB (printer pernah diizinkan) → dialog. Setelan PER PERANGKAT di localStorage
  `printerPerangkat` (gaya, kertas, potong, QR, logo, aktif) — diatur di `uji-cetak.html` (kini "Printer tablet ini", pratinjau persis hasil cetak).
- **Jual › Struk › Cetak**: printer USB bila ada; gagal → kabar + dialog cetak lama (RawBT tetap bisa jadi cadangan). `strukKeluar.ket` menyebut
  jalur & gaya. Tombol "Printer tablet ini" di lembar Struk.
- Uji: `uji_escpos.py` 33 (+ kontrol 11). Belum: mode tablet & PIN, offline saat aplikasi dibuka tanpa internet (belum ada service worker /baru/).

## Putaran T1 · langkah 2b — poles struk gaya gambar (16 Nov 2026)

Uji owner di CPad: APK 1.4 mencetak lewat plugin sendiri (tanpa RawBT) — kop, bungkus nama panjang, pita TOTAL, QR, potong: keluar rapi.
Tiga cacat kecil di foto struk, dirapikan atas persetujuan owner:

- **Emoji jadi bintik acak** (🙏 di baris contoh): `epTanpaEmoji()` (escpos.js) membuang emoji beserta ZWJ, pemilih varian, warna kulit, bendera —
  dipakai gaya gambar (struk-kanvas.js) dan gaya teks (`epAscii`). Spasi tidak diubah (baris teks rata & data QR utuh); ©®™, panah, aksen tetap.
- **Pita TOTAL bergaris putih tipis**: percobaan pertama (pita 48 titik, titik hitam dijarangkan 3/4) dicetak owner sesudah merge #131 —
  pita jadi abu-abu, tulisan putih kurang kontras, garis putih TETAP ada (bukan soal panas; printer Sunmi tidak bisa mencetak blok hitam lebar
  dengan rata). Owner memilih **tanpa pita**: TOTAL huruf besar tebal (label 34, angka 40 titik) di antara dua garis tebal 4 titik; garis
  titik-titik tepat sebelum TOTAL dilewati. Penjarang (`epRenggang`) dibuang lagi.
- **Huruf rincian tipis**: isi 400 → 500, angka kanan 500 → 600, tebal 600 → 700, ambang hitam-putih 150 → 160.
- **Logo tidak bisa dipasang** (ditemukan saat poles): di `siapkanLogo()` deklarasi `lebar/tinggi` tertelan komentar → ReferenceError.
- Tampilan struk ikut terbit lewat GitHub Pages — **tidak perlu pasang ulang APK**.
- Uji: `uji_escpos.py` 42 (+ kontrol 14).

## Putaran T1 · langkah 3 — satu akun tablet + PIN per orang (16 Nov 2026)

Keputusan owner 16 Nov (ditanya di awal langkah ini): **salah PIN 5 kali → nama itu terkunci 5 menit** (orang lain tetap bisa masuk) ·
**tidak disentuh 5 menit → kembali ke "Siapa yang jaga?"** · **modal boleh tersimpan di tablet asal tidak tampil di layar staf** · **owner di tablet
jualan saja pakai PIN** (urusan owner — uang, harga, laporan — tetap di HP/Mac owner).

- **Bentuk**: SATU akun staf (Firebase, `aksesAkun` peran **Ben** supaya hak kisi Ben bisa dipakai) masuk di tablet. Begitu daftar orang di
  `aturanToko/peran.operator` berisi, akun itu tertutup panel **"Siapa yang jaga?"** di gerbang masuk sampai seseorang mengetuk namanya dan
  memasukkan PIN. Dokumen itu SUDAH dibaca akun staf & hanya ditulis owner (rules v7) — **tanpa ubahan rules**. `susunAturSistem('peran')` kini
  membawa peta orang utuh tiap setelan peran disimpan (memutar hak / jatah nego tidak menghapusnya); bentuknya dijaga `ssBersihkanOrangTablet`.
- **PIN**: 4–6 angka, bukan kembar semua / urutan; disimpan sebagai **PBKDF2-SHA256 100.000 putaran, garam acak per orang** — PIN-nya sendiri tidak
  pernah ditulis. PIN = siapa yang mencatat, bukan pengaman data (sandi akun tablet yang menjaga data). Hitungan salah per orang di localStorage
  tablet (`miqbal_tablet_pin_salah_v1`, tahan muat ulang).
- **Orang yang jaga** (`js/layar/tablet-logika.js` tbEfektif, `app.js` efektifDari): NAMA orang menggantikan nama akun tablet di setiap catatan baru
  (`oleh`, `diubahOleh`, + `operatorId`), di baris jejak, di pemegang denyut, dan di pil kepala; PERAN LAYAR = kisi peran orang itu, **tidak pernah
  melebihi peran akun tablet**; uid tetap uid akun tablet (rules `jujur()`). Penulis pusat (`firebase.js akunPenulis`) memakai orang itu hanya bila
  uid-nya sama dengan akun yang masuk. Hanya di memori: muat ulang = PIN lagi.
- **Ganti orang**: pil kepala › **Ganti orang**, atau tidak disentuh 5 menit (juga saat kembali dari layar mati). Isian yang belum disimpan TIDAK
  dibuang; orang LAIN yang masuk ditanya "Lanjutkan sebagai <nama>" (isian diteruskan atas namanya) atau "Kosongkan". "Keluar dari akun tablet"
  ditanya dulu (masuk lagi butuh email & sandi akun tablet).
- **Owner**: Menu › Toko ini › Peran & persetujuan › **Orang di tablet** — tambah (nama, peran Ben/Karyawan, PIN dua kali), ganti PIN, liburkan,
  ubah peran, hapus (dua ketukan). Semua orang diliburkan TETAP wajib PIN (tablet tidak terbuka tanpa PIN); daftar kosong = akun staf biasa.
  Owner yang masuk dengan akun owner di aplikasi tablet diingatkan sekali.
- **Gerbang tablet (`docs/peta-hak-akses.md` §8)** — keadaan sesudah keputusan 16 Nov: modal di tablet DIPUTUSKAN boleh (tersembunyi); cache owner
  di tablet tidak muncul selama owner tidak masuk sebagai owner di tablet (keputusan "jualan saja pakai PIN"); **masih terbuka**: `produkArsip`
  belum terbaca staf (barang yang diarsipkan tampil sebagai chip habis di rak Jual tablet — perlu rules v8), denyut kasir@ belum dipersempit
  (rules v8, urusan kasir darurat), kiriman terbesar belum diuji di server (proyek Firebase kedua). Kiriman yang ditolak server tetap tersimpan di
  Menu › Toko ini › Perangkat & antrean › Antrean kirim, tidak hilang.
- Uji: `alat-uji/uji_tablet_pin.py` 44 (+ kontrol 16) di CI; `uji_operator_pin.py` kini membolehkan kolom PIN HANYA di tab Orang di tablet.
  Belum diuji di peramban sungguhan (Chrome tidak bisa jalan di kotak pasir sesi ini) — uji peramban CI (`uji_layar_kunci.py`) menjaga alur akun
  staf tanpa daftar orang.

## Putaran T1 · langkah 4 — tablet dibuka tanpa internet (16 Nov 2026)

Owner 16 Nov sesudah langkah 3 lancar di CPad: lanjut ke buka tanpa internet. Sebelumnya aplikasi tablet selalu mengambil `/baru/` dari GitHub Pages —
internet mati saat aplikasi dibuka = layar "belum tersambung" (`apk/www/galat.html`). Catatan yang dibuat SAAT internet mati sudah aman sejak lama
(cache tetap Firestore + antrean kirim); yang belum bisa: MEMBUKA aplikasinya.

- **Salinan aplikasi** `baru/sw-baru.js` (service worker, cakupan `/baru/`): semua berkas halaman (`*.html`, `css/**`, `js/**`, ikon `../`) + tiga modul
  Firebase CDN + huruf latin Google Fonts disimpan di perangkat. Selama salinan dipakai, halaman & modul SELALU dari salinan (satu versi utuh), ada
  internet maupun tidak. Data toko (Firestore, Auth) tidak lewat salinan.
- **Siapa yang memasang** (`js/inti/salinan.js`): hanya aplikasi tablet (`asliAda()` = jembatan Capacitor ada). HP & Mac owner TIDAK berubah. Perangkat
  yang sudah memakai salinan terus memperbaruinya. `?salinan=pasang` (uji peramban) · `?salinan=lepas` (hapus salinan, muat ulang dari internet).
- **Versi = terbitan.** `sw-baru.js` di repo TIDAK dicap; job `terbitkan` (pages.yml) menjalankan `alat-uji/cap_sw_baru.py --tulis` tepat sebelum membungkus:
  VERSI = commit, TERBIT = waktu commit, daftar berkas + sidik SHA-256. Tidak ada VERSI yang harus dinaikkan tangan (pelajaran `sw-kasir.js`).
- **Tidak pernah campur versi.** Pasang = semua berkas versi itu diunduh (`cache: 'reload'`) lalu dicocokkan sidiknya; satu saja beda (mis. CDN Pages masih
  menyajikan berkas lama sesaat sesudah terbit) = versi itu DITOLAK, yang lama tetap dipakai, dicoba lagi nanti. Berkas yang sidiknya sama disalin dari
  salinan lama (tidak diunduh ulang), kecuali HTML.
- **Jembatan Capacitor (cetak USB).** Capacitor menyuntikkan script jembatan ke HTML yang diambilnya — juga yang diambil service worker
  (`resolveServiceWorkerRequests`, bawaan aktif). Salinan menyimpan HTML BERSUNTIKAN itu (cetak tetap jalan saat dibuka tanpa internet); sidiknya dicocokkan
  sesudah suntikan dibuang (`slBuangSuntikan`). HTML selalu diunduh ulang tiap versi: jembatannya milik APK yang sedang terpasang. Script itu muncul sebelum
  `<meta>` CSP, jadi tidak terkena CSP (sama seperti sekarang); `charset=utf-8` ditulis tegas di salinan HTML.
- **Kapan versi baru dipakai.** Diunduh di belakang layar (tiap aplikasi dibuka, tiap 15 menit, saat internet kembali) lalu MENUNGGU. Dipasang (muat ulang)
  hanya saat AMAN: layar tertutup gerbang (belum masuk / "Siapa yang jaga?" / belum disetujui) + tanpa isian belum disimpan + tanpa ketikan di gerbang. Orang
  yang sedang jualan tidak pernah dimuat ulang; 5 menit tak disentuh → "Siapa yang jaga?" → versi baru dipasang di situ (lalu PIN seperti biasa). Atau
  pil kepala › **Pasang versi baru sekarang** (ditolak kalau ada isian). Sesudah merge, versi baru sampai ke tablet dalam hitungan menit — tidak perlu
  pasang ulang APK.
- **Kalimat status (jujur)** di panel "Siapa yang jaga?" dan lembar akun: "Bisa dibuka tanpa internet · versi 16 Nov 18.35" HANYA bila salinan LENGKAP
  sedang dipakai; selain itu "Menyimpan aplikasi…", "Belum bisa dibuka tanpa internet…", atau sebab gagalnya.
- **Darurat**: terbitkan `sw-baru.js` dengan VERSI `'lepas'` → salinan menghapus semua simpanannya & mencabut dirinya; tablet kembali memuat dari internet.
- Uji: `alat-uji/uji_salinan_aplikasi.py` (jsc: cache/jaringan/crypto tiruan; statis: cap mencakup semua modul, pages.yml, app.js) 59 + kontrol 17;
  `alat-uji/uji_salinan_peramban.py` (Chrome sungguhan lewat DevTools di runner, Firebase palsu di asal lain, tanpa internet): pasang → kedua server mati →
  aplikasi tetap terbuka → versi baru dipasang sendiri di layar masuk → berkas basi ditolak; + kontrol 3.
- **Belum terbukti di CPad**: suntikan jembatan pada HTML yang diambil service worker (perilaku Capacitor 7 `resolveServiceWorkerRequests`) hanya bisa dibuktikan di
  tablet: buka sekali saat ada internet → tunggu kalimat "Bisa dibuka tanpa internet" → mode pesawat → tutup penuh & buka lagi → masuk PIN, jual, cetak.

## Putaran B1 — harga pelanggan usaha (16 Nov 2026, cabang `paket/karcis-nominal-kantong-merek`)
Keputusan owner 16 Nov 2026 (memori `b1-harga-tingkat-keputusan`): tingkat bawaan **Warung · Catering · Instansi** (daftarnya diatur owner dari layar);
harga tingkat = **eceran − potongan Rp per kg** (satu angka per tingkat, ikut otomatis kalau eceran berubah) + **harga sendiri** per barang per tingkat;
**harga khusus** per pelanggan per barang bertanggal; **Ben mengusulkan, owner menyetujui**; saran harga grosir per JUMLAH (keputusan 9 Okt) **ditunda**.
- **Logika**: `baru/js/layar/harga-tingkat-logika.js` (tanpa DOM, awalan `ht`). Urutan harga: khusus yang berlaku hari itu → harga sendiri barang di
  tingkatnya → eceran − potongan × kg satuannya (karung = beratnya, kemasan = ukurannya, literan = kg per liter, repack = 1; dibulatkan ke Rp50
  terdekat) → eceran. Wadah & kantong tidak pernah ikut. Potongan yang menghabiskan harga tidak dipakai (papan menandainya).
- **Tempat**: SATU dokumen `aturanToko/hargaTingkat` { tingkat, barang, orang, khusus } — ditulis owner saja, dibaca staf (rules v8). Alamat antar &
  NPWP (15/16 angka, opsional) di kartu pelanggan (`pelangganCatatan.alamat`, `.npwp`).
- **Jual**: pembeli bertingkat → chip menyebut harga tingkat & namanya (harga eceran chip TETAP — baris dibangun ulang dari chip), baris nota memakai
  harga pelanggan sebagai harga dasar (`hargaAsli` → dokumen `hargaAsliSatuan`), eceran ikut tercatat (`hargaEceranSatuan`, `tingkatHarga`, `tingkatId`,
  `hargaSumber`, `hargaKhususId`). Ganti / lepas pembeli (juga lewat benang & pesanan) menghitung ulang keranjang dan menyebut perubahannya; uang yang
  sudah diterima dikosongkan bila total berubah. Nego tetap di atas harga tingkat (jatah dihitung dari harga pelanggan; papan owner menghitung permintaan
  nego dari harga pelanggan itu, bukan eceran). **Mesin uang tidak disentuh** — laba & HPP dari nota seperti biasa (`beku2.py --sidik` 91/91).
- **Layar Pelanggan › Usaha** (owner & Ben; karyawan melihat saja): Tingkat (potongan, contoh per satuan, siapa di tingkat itu, + pelanggan), Harga
  barang (per tingkat: eceran → harga tingkat, harga sendiri; modal/untung & tanda rugi/HET HANYA owner), Harga khusus (berlaku / belum / lewat). Kartu
  pelanggan: tingkat (ketuk = pasang; Ben = usul) + harga khususnya + alamat & NPWP.
- **Usul Ben**: `persetujuan` tindakan `hargaPelanggan` (menunggu, `usulUid`, tanpa kolom keputusan) — kisi SS2 `hargaPelanggan` (bawaan Ben "minta
  owner", karyawan "tidak boleh"). Papan Persetujuan owner menghitung ULANG kalimat usul dari setelan sekarang (bukan teks kiriman), usul tidak ikut
  "setujui sekaligus"; menyetujui = status + setelan dipasang di kiriman yang sama; usul yang sudah tidak sah lagi tidak bisa dipasang (owner menolaknya).
- **Rules v8** (`firestore.rules`, pembanding `firestore.rules.v7`, uji `docs/uji-rules-v8.md`): (1) `aturanToko/hargaTingkat` & (2) `produkArsip`
  terbaca staf, (3) `stafUsulHarga`. **Owner menerbitkan v8 di Console SEBELUM merge** — kalau terbalik, tablet menyebut "ditolak" untuk dua dokumen itu
  sampai v8 terbit (data lain jalan).
- Uji: `alat-uji/uji_harga_tingkat.py` 66 + statis 8 (+ kontrol 23); `periksa_rules.py` (v8 = v7 + tiga ubahan persis, model 15 kasus ★H, beda v7 tepat
  ★H1–★H3; kontrol 128); `uji_rules_emulator.py` bagian V8 (kasus ★H di emulator atas v8 & v7 + 6 kontrol — workflow *Uji rules di emulator*).
- **Belum**: laporan per pelanggan / per tipe (B5), faktur bertempo & batas kredit (B2), saran grosir per jumlah (ditunda owner).

## Paket perbaikan owner 17 Nov 2026 — 7 butir (cabang `paket/perbaikan-owner-17-nov`)
Catatan owner "Sistem yang perlu diperbaiki" (butir susut-vs-laba dicabut owner). Keputusan ditanya di depan: berat **1 liter** yang diatur (takar 1,8 kg
sudah bisa diatur), logo **dibuatkan contoh lalu dipilih owner**, batal **semua nota dari Riwayat**, Dilayani **dipilih saat jual + bisa diubah**.
Mesin beku tidak disentuh (`beku2.py --sidik` 91/91), rules tidak berubah, kasir darurat HP staf tidak disentuh.
- **1 & 6 · Dilayani** — kolom baru `dilayaniOleh` di tiap baris nota (`oleh` tetap = yang mencatat, jejak). Mode owner: pilihan "Dilayani" di lembar Bayar
  (karyawan aktif Uang › Orang & upah + orang di tablet; pilihan terakhir diingat per perangkat `miqbal_baru_dilayani_v1`); ubah sesudahnya dari lembar Struk
  (`susunUbahDilayani`: semua baris nota, bulan terkunci ditolak). Struk & Riwayat memakai `dilayaniOleh || oleh` (`stPelayan`).
- **2 · Batal nota dari Riwayat** (`layar/batal-nota-logika.js`, owner): tautan disusun ulang DARI DATA (pelunasan saat beli, pesanan, retur tukar yang lahir
  bersama) lalu `susunPembatalan` yang sama dengan "batalkan nota barusan". Karcis darurat → `susunBatalKarcis`; rincian → tarik balik. Ditolak: bulan terkunci,
  barang sudah diretur, bon yang sudah dibayar (sisa akan minus), retur bon. **Hari yang sudah ditutup**: selisih laci penutupan PERTAMA yang jamnya ≥ jam nota
  (riwayat tutup ulang ikut dicari) naik sebesar uang tunai nota, laci seharusnya turun (`koreksiBatalNota` = jejak) — tanpa ini laba kena dua kali. Titik kas
  tidak berubah. QRIS: rekening hitungan sistem disebut, tidak dihitung ulang.
- **3 · Struk** — kepala: kop · `Nota No.` (6 angka terakhir kunci nota, bisa dicari di Riwayat) · hari-tanggal-jam · `Pembeli:` · `Dilayani:`; `Subtotal` sebelum
  potongan. Lembar Struk menampilkan pratinjau GAMBAR persis hasil printer tablet (teks sampai gambarnya siap). WA & dialog cetak tetap teks yang sama isinya.
  **Gaya Sertifikat + logo F mahkota padi (huruf M)** — pilihan owner dari halaman contoh. `susunStruk` menandai tiap baris dengan `jenis` (kop, nota, tanggal,
  pembeli, pelayan, barang, rinci, ringkas, total, bayar, bon, catatan, kaki); `inti/struk-model.js` (murni, teruji jsc) mengelompokkannya TANPA mengubah isi
  (`stModelSertifikat`: semua angka di garis = angka di model); `inti/struk-kanvas.js` `gambarSertifikat` menggambar: pita guilloché atas-bawah, logo (lingkar
  dua tangkai padi + berlian + M Bodoni, digambar kode — `gambarLogoToko`), nama toko Cinzel, "NOTA PEMBELIAN · Nº", isian bertitik, tabel URAIAN/JUMLAH,
  TOTAL bergaris ganda, bayar/bon/catatan, tanda tangan yang melayani (Cormorant miring) + cap padi kecil. Huruf Bodoni Moda, Cinzel, Cormorant Garamond
  miring, Jost — tautan huruf `index.html` = `uji-cetak.html` (ikut salinan luring). Logo gambar milik perangkat (`printer.js`) tetap menang atas logo F;
  saklar `sertakan.logo` mati = tanpa logo. Garis tanpa `jenis` (contoh lama) tetap gaya polos. Tidak ada berkas logo terpisah.
  **Uji cetak CPad 17 Nov:** garis rambut Bodoni hilang di printer panas (Rp44.000 tercetak seperti "Rp 11.000", M logo seperti "VI", cap padi menggumpal)
  padahal pratinjau Mac utuh (perender Mac lebih tebal). Obat: semua teks Sertifikat lewat `isiHuruf` = isi + gores tepi selebar `stTebalHuruf` (struk-model,
  Bodoni ≥ 2 titik, Cormorant ≥ 1,6, Cinzel ≥ 1, Jost 0); M logo digores ≥ 3 titik; cap padi berbulir lebih besar & renggang. Dijaga `uji_jual_baru.py`
  (uji SF + periksa statis kanvas + kontrol). Simulasi "printer tipis" (ambang 160 lalu kikis 1 titik) meniru foto cetak — dipakai untuk bukti sebelum/sesudah.
  **Cetak ulang 18 Nov:** semua angka uang, Nº, M logo dan cap utuh. Sisa satu: baris rincian `jumlah × harga` bercetak Cormorant miring berangka gaya lama
  ("2 L × 20.000" terbaca "a L × ao.ooo") → diganti Jost tegak 500 (setebal baris Uang diterima/alamat yang terbukti tercetak jelas). Simulasi kikis 1 titik
  terlalu keras untuk Jost (nama barang Jost juga tampak putus, padahal di cetakan nyata utuh) — untuk Jost pakai foto cetak sebagai bukti, bukan simulasi.
  **Kepekatan cetak: dicoba lalu DICABUT (18 Nov).** Kertas Blueprint (agak kekuningan, berlapis tahan minyak) tercetak lebih pudar dari kertas Sunmi.
  #144 menambah perintah standar ESC/POS GS ( K fn 49 (`1D 28 4B 02 00 31 m`) + tombol Uji kepekatan. Di NT320: huruf **"1"** tercetak di atas struk
  (byte 0x31 tidak dimakan printer) dan keempat pita uji sama hitamnya → printer tidak memahami perintah itu. Fiturnya dicabut; setelan `pekat` yang
  telanjur tersimpan di tablet diabaikan. Dijaga `uji_escpos.py`: struk tidak boleh berisi `1D 28 4B` (+ kontrol). Pudar = kertas → obatnya ganti kertas.
  Jangan mencoba perintah kepekatan lain (DC2 #, ESC 7, GS ( E) tanpa izin owner: tiap percobaan berisiko huruf nyasar di struk pembeli.
- **4 · Amplop laba** — Pindah uang: amplop tempat keempat (dari & ke), ditulis `amplopLaba` `ambil {ke}` / `setor {dari}` (mesin `saldoAmplop` & blok Amplop
  Laba tetap benar), tanpa biaya admin, bisa diurungkan. Uang keluar (termasuk ambil pribadi), kasbon owner, kasbon karyawan bisa bersumber amplop: catatan
  aslinya dari laci + `amplopLaba` ambil amplop → laci (`untuk` = id catatannya) satu kiriman (`lewatAmplop`). Kertas laci tutup hari hanya memuat gerakan amplop
  yang lawannya laci (`ugAmplopLawan`).
- **5 · Berat 1 liter** — modul daun `layar/kg-liter-logika.js` (`kgPerLiter`): angka owner per merek → angka bawaan mesin per merek → bawaan owner → 0,82.
  Setelan `kgPerLiter {bawaan, merek}` di dokumen atur wadah (Stok › Wadah literan › Atur › Berat 1 liter). Batas 0,5–1,2 kg; ≥ 1,5 ditolak "itu satu takar".
  Hanya jualan sesudah diubah. `bundel_baru.lengkapi` menambah modul ini otomatis untuk alat uji.
- **7 · Rinci karcis: kekurangan jadi bon** — karcis Tunai/QRIS dengan barang > nominal: pil "sisa RpX jadi bon" (nama wajib) → baris Kredit + satu
  `piutangMutasi bayar` sebesar nominal karcis (cara, tanggal & jam karcis, `notaTrxId` = grupNota). Laci/QRIS hari itu tetap; omzet = total barang; bon naik
  selisihnya. Tarik balik mencabut pelunasannya; struk menemukannya lewat grupNota.
- Uji: `uji_jual_baru.py` 440 (+ KB/DL/BN/KL/ST/SF, kontrol 231), `uji_escpos.py` 42, `uji_uang_baru.py` 177 (+ AM, kontrol 76), `peta_akses.py --kiriman`, `uji_akses_baru.py`,
  `uji_isian_lokal.py`; laporan semua bulan data toko BYTE-SAMA dengan `origin/main` (`asap_global`). Dilihat di Browser pane `?cadangan=` (simulasi).

## Putaran B2 — faktur bertempo & batas kredit (17 Nov 2026, cabang `paket/b2-faktur`)
Keputusan owner 17 Nov 2026 (memori `b2-faktur-keputusan`): tempo bawaan **diatur owner sendiri dari layar**; batas kredit terlewati → **minta persetujuan
owner**; faktur pajak **disiapkan walau belum terpakai**; faktur = **nota BON pelanggan usaha, otomatis** (nota lain dijadikan faktur bila pembeli minta);
pelunasan **tertua dulu + bisa pilih faktur**; batas kosong = **rumus lama KR1**; **bayar kurang ikut batas**. Mesin beku tidak disentuh (`beku2.py --sidik`).
- **Logika**: `baru/js/layar/faktur-logika.js` (tanpa DOM, awalan `fk`). Faktur hanyalah KOLOM: baris penjualan `noFaktur`, `jatuhTempo`, `tempoHari`
  (`fakturDibuatPada` bila dijadikan kemudian), pembayaran `untukFaktur` (daftar nomor). Sisa bon tetap mesin `hitungPiutang`; faktur cuma membagi sisa itu.
- **Nomor** aman tanpa internet: `F<yy>-<kode perangkat>-<urut 4>` — kode 3 tanda dari id perangkat (`fkPasangPerangkat` di app.js), urut = terbesar yang
  sudah tertulis di awalan itu (termasuk nota batal) + 1. Dua perangkat tidak berbagi awalan.
- **Tempo**: kartu pelanggan `tempoHari` → `aturanToko/pelanggan.tempoBawaan` (Pelanggan › Atur; bawaan 14) — jatuh tempo = tanggal nota + tempo.
- **Batas kredit (KR1)**: kartu `batasKredit` (owner; dianggap terdaftar) → kosong = rumus lama (2× rata belanja bulanan 90 hari, lintas tahun). Berlaku
  untuk nota Bon DAN bayar kurang (sisa jadi bon — dulu lolos). Pintu: owner "buka kredit sekali" (seperti dulu), atau **persetujuan** — Ben mengirim
  `persetujuan` tindakan `kredit` (status menunggu, `mintaUid`), owner memutus di papan Persetujuan (kalimat dihitung ULANG dari buku bon, tidak ikut
  setujui sekaligus). Persetujuan dipakai SEKALI, hanya hari diputus, nominal ≥ bon nota; nota membawa `kreditSetujuId`.
- **Pelunasan**: pembayaran ber-`untukFaktur` (atau bayar saat beli sebuah faktur, `notaTrxId`) menutup faktur itu dulu; sisanya tertua dulu. Tanpa
  pembayaran beralamat, rincian bon = loop lama huruf demi huruf (`bnRincianLama` sebagai pembanding uji). Umur bon dari bon terbuka tertua bila ada
  pembayaran beralamat. **Catatan**: Laporan (margin bon yang ditahan, `lpJalanBon`) tetap memakai urutan tertua-dulu — total sama, pembagian margin ke nota
  bisa beda bila ada pembayaran beralamat.
- **Layar**: Jual › Bayar (pita "jadi FAKTUR · jatuh tempo …", "Minta persetujuan owner · bon Rp…", status menunggu / ditolak), Struk (baris Faktur No.,
  Alamat, Jatuh tempo; Sertifikat bertajuk FAKTUR; owner: "Jadikan faktur"), Pelanggan › Usaha › **Faktur** (terbuka / lewat / semua; rekap faktur pajak
  per bulan → unduh CSV, owner), kartu pelanggan (tempo & batas — owner), Bon › bayar (pilih faktur), Atur (tempo bawaan), Menu › Pengingat (jenis
  `faktur`, H-3), Dasbor › Piutang (faktur lewat / segera jatuh tempo).
- **Faktur pajak**: berlaku bila profil pajak = PKP (`aturanToko/rekapOmzet.statusPkp`). Faktur pajaknya dibuat di Coretax DJP; sistem hanya merekap data
  (nomor, tanggal, pembeli, NPWP dari kartu, alamat, nilai) — PPN tidak dihitung, berlabel bukan nasihat pajak.
- **Rules v9** (`firestore.rules`, pembanding `firestore.rules.v8`, uji `docs/uji-rules-v9.md`): SATU ubahan — `stafMintaKredit(['ben'])` di create
  persetujuan. **Owner menerbitkan v9 di Console SEBELUM merge**; kalau terbalik, hanya tombol minta persetujuan di tablet Ben yang ditolak sampai v9 terbit.
- Uji: `alat-uji/uji_faktur.py` (jsc + statis + kontrol), `periksa_rules.py` (v9 = v8 + satu ubahan, model 11 kasus ★J), `uji_rules_emulator.py` bagian V9;
  `uji_jual_baru.py` (bayar kurang kini kena KR1). Laporan semua bulan data toko BYTE-SAMA dengan `origin/main`.

## Putaran B3 — surat jalan & antar (18 Nov 2026, cabang `paket/b3-surat-jalan`)
Keputusan owner 18 Nov 2026 (memori `b3-surat-jalan-keputusan`): ongkir = **baris terpisah** di nota (bukan jualan beras, boleh Rp0), tarif bawaan **diatur
owner** (Pelanggan › Atur); bayar di tempat = **nota dulu** (stok keluar saat berangkat) sebagai bon sementara, **bebas batas kredit hari itu**, lunas saat
uang dibawa pulang; **owner + Ben** membuat surat jalan, **pengantar** (Ben / karyawan) menandai diterima; bukti = **tanda tangan di layar** (wajib) + **foto**
(boleh dilewati) — DIGANTI susulan 18 Nov: tanda tangan di kertas + foto lembar wajib, lihat di bawah. Mesin beku tidak disentuh (`beku2.py --sidik` 26/26, 91/91).
- **Logika**: `baru/js/layar/antar-logika.js` (tanpa DOM, awalan `aj`); layar: `baru/js/layar/antar-panel.js` (dipasang Jual: Bayar › Antar, daftar Antar,
  lembar Tanda terima).
- **Ongkir MENEMPEL di satu baris nota** (kolom `ongkirAntar`, ikut `hargaTotal` — pola `upahRepack`): sesudah potongan, sebelum pembulatan Rp500; baris
  pembawa = baris bermodal tercatat bernilai terbesar. Baris jenis baru ber-HPP 0 akan masuk "tanpa HPP" di mesin laba beku (`hppTercatat`) dan hilang dari
  laba — menempel = kas, bon, laba, pajak dibaca mesin apa adanya. Yang memisahkannya (lapisan tak beku): Laporan per merek (baris luar `ongkir`, `nOngkir`
  bukan baris nota — identitas tetap menutup), nilai retur (`ajDasarRetur` membungkus `rtDasarNota` beku: ongkir tidak ikut dikembalikan), struk (baris
  "Ongkir antar"; `kotorBaris` mengurangkannya), kendali biaya (Bensin & angkut menyebut ongkir yang ditagih).
- **Surat jalan** (koleksi `suratJalan`, kelas `tetap`): lahir dalam batch yang SAMA dengan notanya; nomor `SJ<yy>-<kode perangkat>-<urut 4>` (kode = faktur
  B2), urut membaca surat jalan & baris nota (`noSJ` di semua baris). Isi tanpa harga; `bayarDiTempat`, `tagihRp`, `noFaktur`; status `berangkat` →
  `diterima` / `gagal` / `batal`. Pembatalan nota (barusan & Riwayat) ikut membatalkan surat jalannya.
- **Bayar di tempat**: cara Kredit + `bayarDiTempat` di baris; `bonKeranjang` = 0 (KR1 tidak menahan); uang pulang = `piutangMutasi` bayar ber-`untukSJ`
  (+ `untukFaktur` bila faktur, `dibawaOleh` pengantar), lewat tanda terima atau "uang disetor" menyusul. Belum disetor → pita merah tutup hari
  (`hitungTutup().cod`, baris rekap) & Dasbor (sampai hari ini, yang lewat hari = bon biasa).
- **Tanda terima**: tanda tangan (kanvas, ≥ 12 titik) wajib, foto boleh dilewati (pengecil foto bon). Gambar disimpan di koleksi `buktiTerima`
  (TIDAK di koleksi.js — dibaca `bacaBuktiTerima` saat dibuka, ditulis `simpanBuktiTerima` dengan jejak), tanda terima (`suratJalan` update + pelunasan)
  dikirim sesudahnya. Mode cadangan = simulasi di memori panel.
- **Susulan owner 18 Nov — tanda tangan di KERTAS (cabang `perbaikan/b3-tanda-terima-kertas`)**: perangkat kasir cuma satu (tablet CPad tetap di toko),
  jadi cara UTAMA = kertas. Cetak surat jalan = **2 lembar** (`ajLembarCetak`: LEMBAR PEMBELI ditinggal · LEMBAR TOKO ditandatangani penerima & dibawa
  pulang; WhatsApp tetap satu teks). Lembar Tanda terima bawaan "di kertas": **foto lembar toko WAJIB** (kertas termal memudar), kotak tanda tangan layar
  tetap ada lewat pilihan "di layar ini". Data: `buktiTtd: []` + `buktiFoto: [foto lembar]`, `riwayatStatus[...].bukti = 'kertas' | 'layar'`
  (`ajCaraTerima`), dokumen bukti `isiBukti: 'kertas' | 'layar' | 'barang'`. Kolom yang berubah tetap di daftar `stafTandaiSJ` → **rules v10 tidak berubah**.
- **Susulan owner 18 Nov — yang mengantar bukan pegawai tetap**: Bayar › Antar › Yang mengantar = daftar Pelanggan › Atur + nama yang pernah mengantar
  `AJ_PENGANTAR_INGAT_HARI` (60) hari terakhir (`ajPilihanPengantar`, dari surat jalan, tanpa kembar) + **"+ orang lain"** (ketik nama, ≤ 30 huruf;
  draf `pengantarKetik`, tidak ikut ke dokumen). Kurir lepas tidak perlu akun: tanda terimanya ditandai di toko (lembar toko difoto); uang bayar di tempat
  tercatat `dibawaOleh` namanya, peringatan merah tutup hari atas namanya.
- **Susulan owner 18 Nov — Pesanan "DIBAYAR" menyesatkan**: begitu notanya dicatat pesanan langsung berstatus `dibayar` walau notanya bon / bayar di
  tempat. Data TETAP `dibayar` (rules `pesanan`, `pesananBelumTuntas` beku, pembatalan nota); LAYAR menyebutnya **JADI NOTA** (`STATUS_PESANAN`) + keadaan
  uang notanya (`uangNotaPesanan`: tunai/QRIS = LUNAS; bayar di tempat = sisa surat jalan; bon = sisa rincian bon baris nota itu, `fkRincian`). Lembar
  Pesanan memajang "Sudah jadi nota" (`daftarPesananJadiNota`: yang belum lunas + lunas 30 hari terakhir); ringkasan nota: "pesanan X JADI NOTA · LUNAS /
  bon — lunas setelah dibayar / bayar di tempat — lunas setelah uangnya pulang".
- **Akses**: kisi peran + `antar` (Ben sendiri, karyawan tidak) & `terimaAntar` (Ben & karyawan sendiri); `akses.js` BUAT_STAF `suratJalan: ['ben']`,
  UBAH_STAF kolom tandai (`KOLOM_TANDAI_SJ` = `AJ_KOLOM_TANDAI` = rules), surat jalan baru tanpa kolom penerimaan (`KOLOM_BUKAN_SJ_BARU`).
- **Pelanggan › Atur**: `tarifOngkir`, `pengantarAntar` (minimal satu), `kendaraanAntar` di `aturanToko/pelanggan` (dibaca tablet Ben).
- **Rules v10** (`firestore.rules`, pembanding `firestore.rules.v9`, uji `docs/uji-rules-v10.md`): blok `suratJalan` (stafBuatSJ ben, stafTandaiSJ ben &
  karyawan) + blok `buktiTerima` (buktiSah). **Owner menerbitkan v10 di Console SEBELUM merge**; kalau terbalik, nota yang diantar & tanda terima ditolak
  server sampai v10 terbit (nota biasa tetap jalan).
- Uji: `alat-uji/uji_antar.py` (jsc dua bundel — Jual & Laporan — + statis + 23 kontrol), `periksa_rules.py` (v10 = v9 + dua blok, model 24 kasus ★L),
  `uji_rules_emulator.py` bagian V10. Koleksi `suratJalan` tidak ikut arsip tutup buku mesin beku (seperti koleksi baru lain sesudah putaran 19).

## Putaran B4 — pesanan, PO & order rutin (18 Nov 2026, cabang `paket/b4-order-rutin`)
Keputusan owner 18 Nov 2026 (memori `b4-order-rutin-keputusan`, semua "Recommended"): **owner + Ben** membuat & mengubah pesanan, PO, jadwal rutin —
juga dari tablet (dulu pesanan create = owner saja, tablet ditolak); **uang muka** = uang pelanggan dipegang toko (bukan omzet) yang memotong nota
pesanannya, pesanan ber-DP **batal → pilih per kasus** (jadi saldo / dikembalikan tunai); **jadwal rutin = pengingat** (hari diatur owner), diketuk jadi
pesanan; **isi pesanan dari katalog**. Mesin beku tidak disentuh (`beku2.py --sidik` 26/26, 91/91).
- **Logika**: `baru/js/layar/pesanan-logika.js` (tanpa DOM, awalan `po`); layar: `baru/js/layar/pesanan-panel.js` (dipasang Jual: lembar Pesanan —
  pengingat jadwal, cek stok, pesanan aktif, sudah jadi nota, form katalog, daftar jadwal).
- **Baris pesanan** `{ jalur karung | kemasan | literan, kunci, berat / ukuranKg / rasio, nama, jumlah, satuan, kg }` (`poBarisDariChip`, chip rak Jual);
  kolom `isi` tetap ditulis (teks, `poIsiTeks`) supaya daftar & dokumen lama terbaca. Pesanan lama tanpa `baris` = teks bebas apa adanya. "Catat jualnya"
  mengisi keranjang KOSONG sendiri (`ikatPesanan` → `masukkan` per baris, harga pembeli itu, stok diperiksa; yang gagal disebut).
- **Nomor PO** pelanggan (`noPO`, ≤ 30) → semua baris nota (`noPO`), struk ("No. PO pelanggan", baris catatan — semua gaya struk), surat jalan.
- **Uang muka**: `piutangMutasi` bayar ber-`untukPesanan`, TANPA `notaTrxId`, sebelum notanya (`poSusunUangMuka`; Tunai / QRIS). Mesin beku: kas naik, sisa
  bon orang itu turun / jadi kelebihan bayar. Nota pesanan ber-DP (`uangMukaKeranjang`, `hitungTagihan` → `muka`, `perlu` = total − DP, `dpSisa`): nota
  dicatat **Kredit** sebesar total + satu pelunasan saat beli sebesar yang dibayar sekarang (ber-`notaTrxId` + `untukPesanan`, `uangDiterima`, `kembalian`);
  baris pertama `uangMukaPesanan`. DP > nota → sisanya tetap saldo. Faktur & "jadi nota": `fkTujuanBayar` membaca `untukPesanan` → baris nota pesanan
  itu ('trx:' + kunci nota, `fkPeta().trx/ps`); sebelum notanya ada = tertua dulu (= mesin). KR1: bagian yang tertutup DP bukan utang baru (`bonKeranjang`
  = kenaikan utang akhir sesungguhnya). Bayar di tempat: `tagihRp` = total − DP (`ajDokumenSJ` c.uangMuka), surat jalan mencetak "Uang muka sudah masuk".
  Nama pembeli wajib = pemesan ber-DP; tukar tidak bisa memakai DP.
- **Batal** (`poSusunBatal`): ada DP → pilihan wajib: `saldo` (Ben boleh — tanpa catatan uang baru) atau `kembali` (owner: pembayaran −DP ber-`untukPesanan`
  + `kembaliUangMuka`, Tunai; mesin menjumlah nominal apa adanya — kas turun, kelebihan hilang, laba tidak tersentuh). Penjaga kiriman menolak pembayaran
  ≤ 0 dari bukan-owner. Tanpa DP seperti dulu.
- **Jadwal rutin** (koleksi `orderRutin`, kelas `tetap`): `{ namaPelanggan, baris, isi, alamat, noPO, catatan, ulang mingguan | duaMinggu | bulanan, hari 0–6 /
  tanggalBulan 1–28, mulai, aktif, lewati[] }`. `poKejadian` → `poPengingat(hari, N)`: kejadian aktif (hari − 7) … (hari + N) yang belum punya pesanan
  (`jadwalId` + `jadwalTanggal`, status apa pun) & tidak dilewati. N = `aturanToko/pelanggan.hariIngatRutin` (Pelanggan › Atur, bawaan 2, 0–14). Form
  pesanan baru bisa sekaligus membuat jadwal (pesanan mengikat kejadian pertamanya). "Lewati sekali" & hentikan / jalankan lagi; tidak ada pesanan yang
  lahir sendiri. Dasbor (kartu tagihan): order rutin perlu dibuat, pesanan dikirim ≤ 2 hari, stok kurang.
- **Cek stok** (`poCekStok(hari, daftarBarang())`): pesanan aktif ber-katalog + kejadian jadwal 14 hari; per barang per tanggal kirim: sisa − laju × hari −
  pesanan s/d hari itu → kurang terendah. Literan wadah tidak dicek (diisi dari karung).
- **Akses**: kisi peran + `pesanan` (Ben sendiri, karyawan tidak); `akses.js` BUAT_STAF `pesanan` & `orderRutin` ['ben'], UBAH_STAF pesanan = kolom jadi nota
  (ben & karyawan) ∪ `KOLOM_ATUR_PESANAN` (ben: status dipesan / diantar / batal), `orderRutin` = `KOLOM_UBAH_RUTIN`; pesanan baru tanpa kolom batal
  (`KOLOM_BUKAN_PESANAN_BARU`). Kolom = `PO_KOLOM_ATUR` / `PO_KOLOM_RUTIN` = rules (dijaga `uji_pesanan.py` & `periksa_rules.py`).
- **Rules v11** (`firestore.rules`, pembanding `firestore.rules.v10`, uji `docs/uji-rules-v11.md`): pesanan create + `stafBuatPesanan(ben)`, update +
  `stafAturPesanan(ben)`, blok `orderRutin` (`stafBuat(ben)`, `stafUbahRutin(ben)`). **Owner menerbitkan v11 di Console SEBELUM merge**; kalau terbalik,
  pesanan / jadwal dari tablet ditolak server sampai v11 terbit (jual, antar, uang muka tetap jalan).
- Uji: `alat-uji/uji_pesanan.py` (jsc + statis + kontrol), `periksa_rules.py` (v11 = v10 + tiga ubahan, model 25 kasus ★M), `uji_rules_emulator.py` bagian V11.

## Putaran B5 — laporan per pelanggan & cost controlling B2B (18 Nov 2026, cabang `paket/b5-laporan-b2b`)
Keputusan owner 18 Nov 2026 (memori `b5-laporan-b2b-keputusan`, semua "Recommended"): kelompok **per tingkat harga + Eceran**, pelanggan **usaha** dirinci
per orang (pembeli eceran — bernama atau tidak — digabung); **tempo dalam HARI saja** (tanpa rupiah taksiran / bunga); **ongkir yang ditagih saja** (bensin
& angkut tetap di Biaya toko, tidak dibagi per pelanggan); kartu **Laporan › Laba › Per pelanggan** (1 / 3 / 12 bulan) + kartu **Dasbor › Pelanggan usaha**.
BACA SAJA — tidak ada dokumen baru, rules tetap v11. Mesin beku tidak disentuh (`beku2.py --sidik`).
- **Logika**: `baru/js/layar/laba-pelanggan-logika.js` (tanpa DOM, awalan `pg`): `pelangganBulan(key, n, kini)` (diingat per versi data), `pgRentang`,
  `pgDilepas`, `pgTempo`, `pgKet` / `pgKetTempo` / `pgDilepasTeks` (kalimat layar). Layar: `kartuPelanggan` di `laporan.js` (keadaan `pgN`, `pgSemua`),
  `kartuB2b` di `dasbor.js` ← `dbB2b` di `dasbor-logika.js` (kelompok `b2b` di `susunDasbor`, ikut `lama` saat ganti rentang).
- **Tidak ada rumus laba baru**: baris = baris mesin laba Laporan (`ambilPenjualan` + tanggal; modal = `hppTotalSaatJual` tersimpan); retur periode itu memotong
  omzet (`uangKembaliRetur`), modal retur UTUH dibatalkan (`hppTaksiranRetur`) — pola `merekBulan`, cuma dipilah per pelanggan (`kunciPelanggan` nama di nota;
  retur ikut nama di **nota asalnya**). Ongkir (`ongkirAntar`) masuk laba kotor pelanggan itu (HPP 0), ditulis terpisah. **Penjaga**: Σ kelompok = laba kotor,
  omzet tanpa modal, jumlah baris nota & kg di nota Laporan periode itu, persis sampai rupiah → `menutup: false` + kalimat "jangan dipakai memutuskan".
- **Pelanggan usaha** = punya tingkat sekarang (`aturanToko/hargaTingkat.orang`); yang tingkatnya **dicabut** tapi notanya di periode itu bertingkat tetap
  terbaca di tingkat notanya (`tingkatDulu`, cip "tingkatnya sudah dicabut"). Pelanggan usaha yang tidak belanja periode itu tapi masih punya bon / faktur lewat
  tempo tetap tampil ("tidak belanja periode ini").
- **Dibanding eceran** (keterangan, bukan pengurang kedua): potongan tingkat (`hargaEceranSatuan − hargaAsliSatuan`) × jumlah, nego (`negoSelisih` × jumlah —
  turun / naik), potongan nota (`potonganTransaksi`); jumlah satuan = harga barang baris ÷ harga satuan akhir.
- **Tempo** dari buku piutang mesin (`hitungPiutang`) disusun menurut waktu: bayar yang DITUJU (faktur / pesanan, `fkTujuanBayar` + peta `fkPeta`, kini
  diekspor) menutup barisnya dulu, retur menutup nota asalnya, sisanya bon TERTUA dulu (= mesin); uang muka sebelum nota menutup saat nota lahir. Rata-rata hari
  dibayar = nota bon periode itu yang lunas, ditimbang rupiah; hapus buku bukan "dibayar". Sisa bon & umur tertua = sekarang; faktur lewat tempo dari `fkSemua`.
- **Rentang**: 1 / 3 / 12 bulan yang berakhir di bulan yang dilihat; bulan di tahun yang sudah ditutup buku ikut arsip — disebut, tidak dirinci.
- **Uji**: `alat-uji/uji_laba_pelanggan.py` (kotak pasir 29 + statis 9; kontrol 12 berbunyi; jalan di CI `pages.yml`). Bundel uji: `PG_MODUL` ikut otomatis
  bila `dasbor-logika.js` dibundel (`bundel_baru.lengkapi`).

## Mulus di Android — paket 1 (19 Nov 2026, cabang `perbaikan/mulus-android`)

Owner 19 Nov: "masih belum mulus dan lag apalagi di Android, terutama ketika buka riwayat" — tablet Sunmi CPad 11 paling berat. Yang dikerjakan = yang **terukur**
(cadangan toko 16 Nov: 9.864 baris penjualan, 8.527 nota; `jsc` di Mac — tablet beberapa kali lebih lambat dari angka ini):

| | sebelum | sesudah |
|---|---|---|
| Jual › Riwayat disusun (tiap gambar: tiap huruf cari, tiap ketuk nota, tiap kabar data) | 2.332 ms | 27–38 ms sekali sesudah data berubah; 0 ms gambar berikutnya; ±1 ms per huruf cari |
| di peramban (Mac, dengan menggambar): ketik cari / buka nota | ≥ 2,3 dtk | 8–14 ms / 10–15 ms |

- **Sebab Riwayat**: `rwSusun` mengelompokkan SEMUA nota tiap gambar dan menghitung dasar retur tiap baris karung/kemasan (1.707 baris); hitungan itu
  (`rtDasarRetur` → ongkir antar B3 `ajDasarRetur` + `rtDasarNota` mesin) menyaring seluruh penjualan dua kali. Hasilnya cuma tampil di nota yang DIBUKA.
- **Obat** (`riwayat-logika.js`, mesin beku tidak disentuh, angka tidak berubah): `rwDasar` = nota + teks cari, sekali per versi data (`ingatPerVersi`);
  `rwNotaLengkap(kunci)` = dasar retur untuk nota yang dibuka saja; `rwSusun` diingat per saringan + banyak tampil + tanggal hari ini. Nota dari `rwSusun`
  TIDAK membawa `bisaRetur` / `sebabRetur` (bukan "false pura-pura") — `rwSemuaNota()` tetap lengkap (alat uji).
- **Yang diukur lalu SENGAJA tidak diubah**: hitungan Jual selain rak tiap ketukan = 1–3 ms (tidak perlu ingatan). "Kabar server tanpa perubahan isi tidak
  menaikkan versi" DITOLAK: hitungan yang diingat ikut membaca tanda "masih menunggu server / dari simpanan perangkat" yang segar justru karena versi naik di
  kabar itu — melewatinya bisa membuat tutup buku menilai basi. Layar lain: tidak ada pemborosan sejenis; termahal = Dasbor ±170 ms (Mac) tiap data berubah,
  tersebar di tujuh kartu (umur stok ±60 ms = puluhan potret buku stok harian) — ongkos wajar, bukan pindaian berulang.
- **Ingatan per versi tidak menyeberang tengah malam** (`toko.js ingatanGantiHari`): mesin stok membaca tanggal hari ini (saklar modal FIFO berlaku mulai
  tanggal tertentu), jadi buku stok & neraca bisa berbeda dari kemarin tanpa catatan baru. Ketahuan dari `uji_layar_mulus.py --cadangan` atas cadangan 16 Nov
  (13 lulus · 2 gagal → 15 lulus · 0 gagal). Ganti hari kini dua lapis (kunci HARI fungsi + lapis dasar); kontrol merusak keduanya.
- **Kelancaran perangkat** (`inti/ukur-mulus.js`, kartu di Menu › Sistem › Perangkat): perangkat mencatat sendiri tiap layar tersendat — reaksi ketukan
  ≥ 0,15 detik (event timing, ikut waktu menggambar) dan layar macet ≥ 0,1 detik (long task): berapa lama, di layar & tab mana, sesudah ketukan apa. Tanpa isi
  nota / nama / rupiah, tidak dikirim ke server (localStorage `miqbal_baru_ukur_mulus_v1`, mulai dari nol tiap hari). Tombol: lihat / salin rincian, mulai dari
  nol. **Paket 2 (cat & gulir di Android) dikerjakan dari isi kartu ini di CPad & HP — bukan tebakan**; kandidatnya: sisa kaca buram, `content-visibility`
  daftar panjang, layar yang HTML-nya sama tidak dipasang ulang, kabar data beruntun digabung, animasi `infinite` hanya saat terlihat.
- **Uji**: `uji_riwayat_penjualan.py` (36 lulus; hasil baru = hitungan lama yang disalin utuh, 27 saringan × awal / nota baru / retur / batal / ganti hari &
  bulan / cache sementara; data toko 6 saringan + daftar penuh; ongkos per panggilan; 24 kontrol berbunyi), `uji_ukur_mulus.py` (26 lulus; 16 kontrol),
  `uji_layar_mulus.py` (kontrol 30/30). Ukur ulang: `python3 alat-uji/ukur_kinerja_baru.py`, `python3 alat-uji/uji_layar_mulus.py --cadangan <berkas> --terberat 12`.
- **Catatan lokal (bukan dari paket ini, sama persis di `main` def8fe0)**: atas cadangan 16 Nov, asap data-toko `uji_ringkasan_baru`, `uji_stok_baru`,
  `uji_varian_merek`, `uji_identitas_baru` keluar ≠ 0 (CI tidak punya cadangan, jadi tidak tampak di sana) — perlu ditelusuri sendiri.

## Mulus di Android — paket 2 (19 Nov 2026, cabang `perbaikan/mulus-android-2`)

Owner mengirim isi kartu **Kelancaran** dari tablet (Sunmi CPad, Android 14, WebView Chrome 157, layar 1097×602): **250 kali tersendat** dalam satu sesi — 72
reaksi ketukan telat, 178 layar macet, terlama 2,3 dtk — "masih kurang mulus, tidak semulus Apple maupun Mac". Terberat menurut jumlah waktu: Jual › Sering,
Ringkasan › Dasbor, Jual › Riwayat, Menu › Laci, Ringkasan › Cincin. Hampir tiap "ketuk N ms" berpasangan dengan "macet N ms" → waktunya habis di **hitungan
JavaScript**, bukan di cat / GPU; tablet ±10× lebih lambat dari Mac (pindah jalur Jual 13 ms di Mac ≈ 150–500 ms di kartu).

**Cara mengukur**: profil sampel JS (JS Self-Profiling API; server lokal mengirim `Document-Policy: js-profiling`) di layar sungguhan atas cadangan toko 16 Nov,
ketukan diulang puluhan kali. Polanya sama di semua layar: tiap gambar ulang (= tiap ketukan) menghitung lagi hal yang hanya bergantung pada data.

| ms JavaScript per ketukan (Mac) | sebelum | sesudah |
|---|---|---|
| Jual: pindah jalur (Sering / Literan / Kemasan / Karung …) | 13 | 3 |
| Jual: lembar Jumlah (buka, tuts, tutup) | 20 | 3 |
| Jual › Retur: daftar nota (dulu disusun tiap gambar, dasar retur per nota) | ±70 tiap gambar | sekali per versi data |
| Menu › Laci: tiap huruf cari / ketuk baris | 33 | 9 |
| Ringkasan › Cincin: ketuk skala | 30 | 10 |
| Laporan: ganti keluarga | 41 | 24 di putaran pertama, sesudahnya dari ingatan |
| Stok: ganti tab | 17 | 8 |

**Obat** — semuanya `ingatPerVersi` (hasil diingat sampai data berubah / hari berganti); mesin beku tidak disentuh, angka tidak berubah:
- **Jual, tiap ketukan**: `daftarKarcis`, `karcisDaruratHari`, `hariIni`, `notaTembusBelumCocok` (masing-masing menyisir seluruh penjualan); `aturWadah`,
  `karungBelakang` (kunci = nama + tempat; tempat TAK DIBERIKAN ≠ tempat kosong), `semuaKarungTerbuka`; batas bebas liter / kg / liter wadah membaca
  `ingatStokKarung` (dulu mesin menghitung seluruh buku stok tiap tuts di lembar Jumlah); `daftarNotaRetur` (kunci = tanggal + teks cari).
- **Laba**: `ugLabaBersih(dari, sampai)`; `ugBayaran()` = daftar bayaran biaya bulanan BAWAAN sebagai satu benda per versi, supaya "bayaran = bawaan" dikenali
  (bayaran khusus tetap dihitung langsung); `labaBulan`, `rekapTahun` (kunci + `kunciLuarCache`); `eraBuku`, `catatanPertama`.
- **Menu**: laci, pita jam, tanya, dan daftar orang untuk cari diingat per **kunci gambar** (aturan yang sama dengan "dibuka lagi tanpa data baru tidak
  digambar": hari, hari tutup, titik kas perangkat, pita jam, menit selagi Perangkat terbuka) + isi perangkat (antrean, simpanan).
- **Ringkasan**: daftar perhatian (bon / utang / stok, pajak, tutup buku), susunan satu skala cincin, kartu kas → per kunci luar + menit + peran. Katalog
  kasir: bentuk baku isi katalog toko diingat (`kkTertinggal`; dokumen server tetap dibaca segar). Denyut HP kasir tidak ikut ingatan.
- **Penjaga**: `uji_layar_mulus.py` — FUNGSI (tiap fungsi berbuku-ingatan = hitung ulang penuh: awal, nota baru, cache sementara, titik kas, ganti hari &
  bulan), kesetaraan tujuh layar dengan / tanpa ingatan, beku, + 10 kontrol baru. Uji yang membungkus mesin TANPA mengubah data wajib `setelIngatan({})`
  sebelum & sesudah (uji Laporan "MR penjaga"); pembanding ongkos `simpanNota` kini separuh (cara lama ikut turun karena batas bebas dari ingatan).
- **BELUM (ukuran sesudahnya)**: Dasbor dibuka sesudah data berubah = ±230 ms di Mac (±2 dtk di tablet) — ±30 potret buku stok harian (`umBarang`) dihitung
  ulang penuh; obat yang diusulkan = pemanasan bertahap di latar. Kabar data selagi Menu terbuka masih menghitung ulang seluruh laci. Cat & gulir (kaca
  buram, `content-visibility`) sengaja belum disentuh: kartu menunjukkan sumbatnya di hitungan, bukan di cat.

## Paket S1 — cangkang SUNMI: perangkat lewat SDK resmi (19 Nov 2026)

Owner 19 Nov: sistem harus optimal di ekosistem SUNMI dan kelak masuk **SUNMI App Store**. Keputusan: **bukan tulis ulang** — otak tetap web `/baru/`
(juga dipakai di HP owner); APK-nya dinaikkan jadi cangkang yang memegang tiap perangkat lewat pustaka resmi SUNMI. Kolam App Store = **Privat**.

**Yang dibuktikan ke dokumen resmi (docs.sunmi.com) sebelum menulis kode:**
- Printer NT32x punya SDK Android resmi `com.sunmi:external-printerlibrary2` (Maven Central; syarat firmware ≥ 4.1.19 & SUNMI APP ≥ 4.1.32): lewat **USB**
  bisa menanyakan keadaan printer (kertas habis / hampir habis, tutup terbuka, macet, panas), mengabari hasil cetak, membuka laci (`openCashBox`), dan
  menerima byte mentah (`appendRawData`) — struk tetap disusun `escpos.js`.
- Lampu CPad: SunmiCustomer API `com.sunmi:customerservice` (Maven sejak 1.3.82.0) → `TMSApi.getDeviceManager().openRgbLed(...)`. Modul **Kiosk** di SDK
  itu bertanda khusus seri keuangan (P) → mode kunci aplikasi di CPad TIDAK dijanjikan.
- Scanner: siaran `com.sunmi.scanner.ACTION_DATA_CODE_RECEIVED` (extra `data`); Android 11+ butuh `<queries>` paket `com.sunmi.scanner`.
- Sidik jari: hanya BiometricPrompt (cocok / tidak, bukan "siapa") → PIN per orang tetap. NFC CPad = NFC Android biasa.
- **SUNMI App Store**: pendaftar di luar Tiongkok hanya bisa bertipe **Company** (perlu legalitas usaha); ada **Private App Store** (hanya terlihat di
  channel sendiri, pemeriksaan otomatis saja); APK wajib bertanda tangan **V1 + V2**, `versionCode` naik, nama paket tetap.

**Yang dibangun:**
- `apk/tambahan/`: `PrinterSunmiPlugin` (status · cetak · bukaLaci · lepas), `PindaiPlugin` (kejadian `pindai`), `LampuPlugin` (dukung · nyala · mati — tidak
  pernah menolak), `PerangkatPlugin` (kartu nama perangkat), `KelolaRuangActivity` (penjaga "Hapus data"). `CetakUsbPlugin` tidak diubah.
- `apk/pasang.py`: menyalin SEMUA `tambahan/*.java`; menyisipkan dua pustaka SUNMI (versi dikunci), `<queries>`, `manageSpaceActivity`, `allowBackup` mati,
  `configChanges` anti layar kedip saat USB dicolok. Ubahan teksnya fungsi murni (`ubah_manifest`, `ubah_gradle`): pola Capacitor tak dikenal = bangun GAGAL.
- `baru/js/inti/perangkat.js` — SATU PINTU ke aplikasi (tanpa impor): `panggilAsli`, `adaPlugin`, `cetakAsli`, `printerStatus`, `padaPindai`, `lampu*`,
  `kemampuan`, dan penampung ketikan panel PIN. Di HP/Mac semuanya diam.
- **Dua jalur cetak di aplikasi** (`printer.js`, setelan per perangkat `jalur`): `usb` = CetakUsb (BAWAAN, terbukti sejak 16 Nov) · `sunmi` = SDK resmi.
  Jalur SUNMI **dipilih owner sesudah lulus "Cetak contoh"** di `uji-cetak.html` (sekarang layar *Perangkat tablet ini*) — pustakanya belum pernah
  dijalankan di CPad toko, jadi tidak dijadikan bawaan diam-diam.
- **Aturan tidak dobel**: SDK gagal SEBELUM ada byte terkirim (kode `BELUM_KIRIM`, atau plugin tak ada di APK lama) → jatuh ke CetakUsb, sebabnya dikabarkan.
  Printer MENJAWAB ada halangan (`PRINTER_xxx`, termasuk `PRINTER_DIAM` = diam sesudah data dikirim) → galat apa adanya, TIDAK dikirim ulang lewat USB.
- **Scan ≠ PIN** (`app.js`): ketikan papan fisik di panel "Siapa yang jaga?" ditampung ±80 ms; ≥ 3 ketukan beruntun < 35 ms, atau berbarengan siaran
  scanner, = dibuang tanpa memeriksa PIN (dulu satu scan bisa terhitung PIN salah; 5 kali = nama terkunci 5 menit). Tombol PIN di layar tidak lewat situ.
- Lampu: hijau sebentar saat nota tersimpan, merah berkedip saat cetak gagal. Padam sendiri (batas waktu wajib).
  Di `jual.js` lampu HANYA lewat pembungkus `lampu(nama)` yang menelan galat apa pun: panggilan lampu telanjang di alur simpan sempat membuat nota
  yang SUDAH tercatat dilaporkan "GAGAL mencatat" dan keranjangnya tidak dikosongkan (ditangkap `uji_keranjang_tahan.py` di CI, 19 Nov). Hiasan
  tidak boleh bisa menggagalkan uang.
- `apk.yml`: action diperbarui; tanda tangan V1 + V2 dinyalakan terang-terangan dan dibuktikan (`apksigner verify -v`).
- Penjaga: `uji_perangkat_sunmi.py` (aplikasi TIRUAN di jsc + `pasang.py` + statis + 21 kontrol).

**Batas bukti**: perangkat keras SUNMI tidak bisa diuji di Mac / runner. Yang terbukti di sini = logika halaman, pemasang, dan APK yang terbangun. Yang
HARUS dibuktikan di CPad: cetak lewat SDK SUNMI, keadaan printer (buka tutupnya), scan di panel PIN, lampu, APK baru menimpa yang lama.

**Uji owner di CPad, 19 Nov (APK 1.13)** — terbukti dari layar *Perangkat tablet ini*: tablet melapor "SUNMI OrderPAD 3 · Android 14"; printer
NT320_L (firmware 4.1.22, SUNMI APP 4.1.44 — di atas syarat pustaka) menjawab **Periksa printer** lewat SDK SUNMI 1.0.16 dengan "siap"; lampu tablet
"ada". Malamnya owner mengirim sisanya: lima struk nota tercatat "printer USB aplikasi tablet (SDK SUNMI)" (jalur SDK dipilih & disimpan), hasil scan
tampil di kartu Tablet, panel jaga menulis "Itu hasil scan, bukan PIN". Tombol lampu ("Lampu hijau: jalan", "Lampu merah berkedip: jalan") dan pesan
"Printer belum bisa mencetak: tutup printer terbuka" menyusul diperlihatkan owner 19 Nov malam — daftar bukti S1 habis. Koreksi owner: **scanner ada di tablet, bukan di printer**
(printer tidak punya scanner) — plugin `Pindai` memang mendengar scanner tablet, tetapi baris Scanner & Lampu dulu sekartu dengan "Periksa printer" dan
terbaca keliru. Sekarang dua kartu: **Printer struk** dan **Tablet ini** (dijaga `uji_perangkat_sunmi.py`). Tablet ini juga punya NFC dan slot SIM.

**Belum (paket S2/S3)**: kartu member QR (format & tautan pelanggan = keputusan owner); laci uang hanya untuk tunai (tegangan port RJ12 NT320 belum
dipastikan — pembanding SUNMI lain 24 V/1 A); sidik jari sebagai konfirmasi; NFC; label TSPL (`sendTSPLData` sudah ada di SDK); jalur App Store menunggu
legalitas usaha + SN perangkat masuk channel sendiri.

## Paket S2a — scanner & NFC tablet mulai dipakai (19 Nov 2026)

Keputusan owner 19 Nov (sesudah S1 lulus di CPad): scanner dipakai untuk **scan struk → notanya terbuka** dan **barcode kemasan → keranjang**; NFC
dipakai untuk **kartu pelanggan** (tempel → pembeli terpilih di Jual). Dipecah dua menurut risikonya:

- **S2a (paket ini — tanpa ubah aturan Firestore, tanpa bentuk data baru):**
  - **Struk ber-QR.** `cetak()` di `jual.js` menyertakan QR nomor nota (`tanda-kenal-logika.js` › `tkQrNota`: `MIQ:N:t:<trxId>` / `g:<grupNota>` /
    `i:<id>`, urutan pilih = `notaDari`) bila setelan printer perangkat itu mencentang "sertakan kode QR di bawah struk". Kunci yang tak bisa dicetak →
    struk tanpa QR, bukan QR yang salah. Struk WhatsApp & dialog cetak tidak ber-QR.
  - **Scan struk → lembar struk nota itu** (cetak ulang, WhatsApp, retur dari lembar yang sama). `app.js` meneruskan hasil scan ke layar Jual hanya
    bila panel jaga tertutup dan layar Jual di depan; `pindai()` di `jual.js` memeriksa dulu: QR tidak utuh, lembar berisi isian masih terbuka
    (bayar, jumlah, …), nota tidak ada di perangkat — masing-masing berkabar, tidak diam. Kode yang bukan struk toko didiamkan sampai S2b.
  - **Pembaca NFC di aplikasi** (`apk/tambahan/NfcPlugin.java`, plugin `Nfc`): selama aplikasi di depan, kartu yang ditempelkan = kejadian `tempel`
    berisi NOMOR SERI kartu (heksa). Tidak membaca isi, tidak menulis kartu. Nomor seri bisa ditiru → untuk mengenali, bukan membayar. Izin NFC
    dipasang `pasang.py`; pembaca NFC tidak diwajibkan (aplikasi tetap terpasang di perangkat tanpa NFC). Layar *Perangkat tablet ini* › kartu
    **Tablet ini** › baris **NFC tablet**: tempel kartu apa saja → nomornya muncul (bukti pembaca jalan SEBELUM kartu pelanggan dibeli).
  - Penjaga: `uji_tanda_kenal.py` (jsc + statis + kontrol), `uji_perangkat_sunmi.py` (NFC di aplikasi tiruan, izin di manifest, plugin terdaftar).
- **S2b (menyusul — koleksi baru + aturan Firestore v12):** pasangan kode → barang (barcode kemasan) dan nomor seri kartu → pembeli (kartu pelanggan).
  Scanner & NFC hanya ada di tablet, dan tablet berjalan sebagai akun tablet → pendaftarannya harus bisa dari akun itu, bukan owner saja.

**Batas bukti S2a**: NFC dan cetak QR tidak bisa diuji di Mac / runner. Yang HARUS dibuktikan di CPad dengan APK baru: baris NFC menulis nomor seri
saat kartu ditempel; struk baru keluar ber-QR; scan struk itu di layar Jual membuka notanya.

## Paket S2b — barcode kemasan & kartu pelanggan NFC (19 Nov 2026; rules v12)

Bagian kedua keputusan owner 19 Nov. Di atas pembaca S2a (scanner & NFC sudah sampai ke halaman); tidak butuh APK baru.

- **Koleksi baru `tandaKenal`** — pasangan kode → sasaran. `jenis: 'barcode'` → barang di rak Jual (`sasaran: { jalur, kunci, berat, nama }`, hanya jalur
  karung & kemasan); `jenis: 'nfc'` → pembeli (`sasaran: { nama }`). **Tambah-saja**: memasangkan ulang = dokumen baru, yang ber-id terbesar menang
  (`tkCari`); riwayat siapa memasangkan apa tetap ada. Bukan uang, bukan stok. Terpasang di `koleksi.js` (kelas tetap), `toko.js` (`ambilTandaKenal`),
  `akses.js` (BACA_STAF, BUAT_STAF ben & karyawan).
- **Rules v12** = v11 + satu blok `tandaKenal` (baca owner/ben/karyawan; buat owner atau staf atas nama sendiri; ubah & hapus owner), tanpa fungsi baru.
  Scanner & NFC hanya ada di tablet dan tablet berjalan sebagai akun tablet → pendaftaran harus bisa dari akun itu. Mesin penjaga: `firestore.rules.v11`
  (pembanding), `periksa_rules.py` (`ke_v11`, `periksa_v12`, 11 kasus ★S, kontrol `v12:`), `uji_rules_emulator.py` bagian V12, `docs/uji-rules-v12.md`,
  kutipan baris 2 & sidik di `docs/prosedur-pulih-darurat.md`. **v12 harus TERBIT dulu, baru cabang ini digabung** — kalau dibalik, tablet ditolak
  server saat mendengarkan `tandaKenal`.
- **Barcode di Jual** (`pindaiBarcode` di `jual.js`): dikenal → lembar jumlah barang itu terbuka lewat `L.ketukChip` — jalur yang sama dengan mengetuk
  chipnya, tidak ada logika harga baru; barangnya tidak sedang di rak → berkabar. Belum dikenal → **mode daftar** (`s.tk`): pita emas di atas rak,
  ketukan chip karung / kemasan BERIKUTNYA ikut dipasangkan lalu jalan seperti biasa; chip literan / repack ditolak dengan kalimat. Pita "Salah barang?
  Ganti" sesudah scan yang dikenal memasangkan ulang. Mode daftar gugur sendiri sesudah 60 detik (`TK_DAFTAR_GUGUR_MS`).
- **Kartu pelanggan** (`tempel` di `jual.js`, dipanggil `app.js` hanya bila panel jaga tertutup & layar Jual di depan): dikenal → `L.gantiPelanggan` —
  jalur yang sama dengan memilih namanya (harga tingkat & bon ikut; kabar perubahan harga tidak ditimpa). Belum dikenal → lembar pembeli terbuka dengan
  pita emas; nama yang dipilih / diketik jadi pemilik kartu. Lembar ditutup tanpa memilih → kartu yang menunggu dilupakan.
- **Aksi asli `chip`, `sering`, `pilihPelanggan`, `enterPelanggan`, `tutup` tidak diubah** — dibungkus sesudah daftar aksi dibuat, supaya jalur ketuk
  biasa persis seperti sebelumnya (dijaga `uji_tanda_kenal.py`: 76 pemeriksaan, 29 kontrol).
- **Batas**: nomor seri kartu bisa ditiru → kartu hanya MEMILIH nama pembeli; bon tetap keputusan kasir di layar. Melepas pasangan (tanpa mengganti)
  belum punya tombol — owner bisa mengubah / menghapus dokumennya; pasang ulang sudah cukup untuk salah pasang.

**Batas bukti S2b**: scanner & NFC tidak bisa diuji di Mac / runner. Yang HARUS dibuktikan di CPad sesudah v12 terbit & cabang digabung: scan barcode
baru → pita daftar → ketuk barang → scan lagi membuka lembar jumlahnya; tempel kartu baru → pilih pembeli → tempel lagi memilih pembeli itu.

**Uji owner di CPad, 19 Nov malam (APK 1.16)**: owner menyatakan S2a dan S2b lulus. Dari layar *Perangkat tablet ini*: NFC membaca dua jenis kartu
(nomor seri 4 byte dan 7 byte), scanner menerima kode, lampu jalan. Tombol melepas pasangan dibuat di paket S4.

## Paket S4 — daftar & lepas, label barang, printer Bluetooth, lampu berwarna, sidik jari (19 Nov 2026)

Permintaan owner 19 Nov malam, sesudah S2 lulus: layar daftar barcode & kartu terdaftar (lihat dan lepas); cara membuat barcode untuk kemasan; lampu
tablet bisa diatur, tidak hanya hijau dan merah; printer juga lewat Bluetooth; sidik jari dan label dulu, laci uang nanti. Jawaban pertanyaan pilihan:
label di **ketiga** jenis kertas; sidik jari **periksa sensornya dulu**. Tanpa ubah aturan Firestore (rules tetap v12), butuh **APK baru**.

- **Yang dibuktikan dari dokumen & isi pustaka SUNMI** (bukan tebakan): NT32x adalah *80 mm Label Printer* dengan tiga mode kertas —
  `setPrintMode(1 struk | 2 label | 3 tanpa alas)`, dijalankan seketika, tanpa antrean cetak; `getPrintMode` menjawab teks; perintah label = TSPL
  (`sendTSPLData`, dikirim seketika, printer label TIDAK mengabari hasil cetak). Bluetooth: pustaka menyambung lewat SPP ke perangkat yang SUDAH
  dipasangkan (`CloudPrinterBuilder.buildPrinter(nama, mac)`); pencarian Bluetooth butuh izin lokasi → tidak dipakai. Sidik jari: SUNMI mewajibkan
  AndroidX Biometric (FingerprintManager dimatikan di ROM baru).
- **Jual › Label & kartu** (`jual.js › gambarTandaKenal`, logika `tanda-kenal-logika.js`): tiga tab.
  - *Barcode* dan *Kartu*: hanya pasangan yang BERLAKU (`tkDaftarKini`: satu baris per kode = catatan terbarunya; yang sudah dilepas tidak ikut).
    **Lepas** bertanya dulu, lalu menulis SATU catatan baru bersasaran kosong (`tkSusunLepas`) — catatan lama tidak dihapus, yang terbaru menang, jadi
    kode itu kembali "belum dikenal" dan bisa dipasangkan lagi. Akun tablet (peran Ben) bisa melepas: rules v12 mengizinkan tambah catatan.
  - *Buat label*: karung & kemasan di rak. Barang tanpa barcode pabrik diberi kode toko `MIQ:B:` + 8 huruf (tanpa 0 O 1 I). Barang yang sudah berlabel
    memakai kode yang SAMA (cetak lagi = label yang sama); barcode pabrik bukan label toko. Urutan `tkLabelCetak`: jumlah sah (1–50, pilihan tetap) →
    printer ada (HP owner: ditolak sebelum kode dibuat) → kode DICATAT (`tulisDokumen`, ditolak = berhenti) → baru dicetak. Label = nama barang +
    QR kode utuh + kode pendek; **tidak memuat harga** (harga berubah, label tidak).
  - Kabar ditampilkan DI DALAM lembar (pola cacat "kabar tertutup lembar").
- **Label di tiga jenis kertas** (`escpos.js`, `printer.js › susunLabel / cetakLabel`; setelan per perangkat di layar Perangkat › Label barang):
  - *kertas bersambung* (mode struk, juga stiker tanpa alas) → `epSusunLabel`: ESC/POS — nama barang dua kali besar (`GS !`), QR bawaan printer
    (`GS ( k`, jalur yang sama dengan QR struk yang sudah terbukti), tiap lembar dipotong sendiri;
  - *stiker bercelah* (mode label) → `epTsplLabel`: `SIZE`/`GAP`/`DIRECTION`/`CLS`/`TEXT`/`QRCODE`/`PRINT`(/`CUT`); lewat jalur SDK dikirim dengan
    `kirimTspl` (pintu label), lewat jalur lain byte yang sama dikirim apa adanya.
  - **Mode kertas printer** dipindah dari layar Perangkat › Printer struk; sesudah perintah dikirim modenya DITANYAKAN LAGI ke printer — yang tampil
    jawaban printer, bukan mode yang diminta.
- **Printer Bluetooth**: jalur ketiga `'sunmi-bt'` di `PR_JALUR` (bawaan tetap USB langsung). Syarat: printer dipasangkan di Setelan tablet › Bluetooth,
  lalu **Periksa Bluetooth** (meminta izin Android "Perangkat di sekitar"). Gagal sebelum ada byte terkirim → jatuh ke USB langsung seperti jalur SDK
  kabel; printer menjawab ada halangan → tidak dicetak ulang lewat jalur lain. Struk bergambar lewat Bluetooth lebih lambat (batas tunggu 60 dtk).
- **Lampu** (`perangkat.js › LAMPU_KEJADIAN, lampuAtur, lampuKejadian`): lima kejadian — nota tersimpan (hijau), cetak gagal (merah berkedip),
  barcode/kartu/struk dikenali (biru), belum dikenal (kuning berkedip), kertas hampir habis (magenta berkedip). Warna (7 + "tidak menyala"), kedip,
  dan lama nyala diatur per perangkat di layar Perangkat › Tablet ini; disimpan di `localStorage` perangkat (`lampuPerangkat`), bukan data toko.
- **Sidik jari** (plugin `Biometrik`): hanya `info` (ada sensor / ada jari terdaftar) dan `minta` (satu kali uji tempel jari). Android hanya menjawab
  "jari ini terdaftar di tablet", BUKAN jari siapa — pemakaiannya di sistem belum diputuskan dan tidak dibangun.
- **Penjaga**: `uji_tanda_kenal.py` (daftar, lepas, label, urutan catat-lalu-cetak), `uji_escpos.py` (byte label ESC/POS & perintah TSPL),
  `uji_perangkat_sunmi.py` (Bluetooth, mode kertas, lampu, sidik jari, manifest & gradle, plugin Java ↔ halaman).

**Batas bukti S4** — tidak satu pun bagian perangkat keras ini bisa diuji di Mac / runner; semuanya baru terbukti di CPad dengan APK baru:
(1) cetak lewat Bluetooth; (2) baca & pindah mode kertas — termasuk apakah jawaban printer untuk mode *tanpa alas* dikenali (pustaka hanya memuat teks
"Receipt printer" dan "label printer"); (3) label stiker bercelah (TSPL): arah cetak (`DIRECTION 1`), tata letak, dan ukuran modul QR belum pernah keluar
dari printer toko; (4) label di mode tanpa alas (dianggap kertas bersambung = ESC/POS — belum terbukti); (5) baris Sidik jari (layar periksa-diri CPad
owner tidak mencantumkan sensor sidik jari); (6) kelima lampu. Yang tidak bergantung perangkat (daftar, lepas, kode label, byte yang dikirim) terbukti
di alat uji.

**Hasil uji owner di CPad, 20 Nov 2026 (APK 1.19)** — *terbukti jalan:* baris Sidik jari ("sensor ada · uji tempel jari LULUS"), kelima lampu
berikut warna pilihan (putih, sian, hijau, merah, biru, kuning, magenta) dan Simpan lampu, Periksa Bluetooth (printer terpasang ketemu).
*Gagal:* semua yang menyambung printer lewat Bluetooth (cetak, baca/pindah mode, label) berhenti di "Bluetooth permission is not granted".
Sebabnya dibuktikan dari isi pustaka: `BtHelper.getDevice` memeriksa izin **lokasi akurat** (Android 9+) sebelum memegang perangkat yang sudah
dipasangkan — sisa aturan Android lama. **Perbaikan (susulan S4):** aplikasi tetap TIDAK meminta izin lokasi; saat menyambung lewat Bluetooth
pustaka diberi `KonteksBt` (di `PrinterSunmiPlugin.java`) yang menjawab "boleh" hanya untuk pertanyaan izin lokasi dari pustaka itu sendiri. Yang
dijaga Android di jalur ini (memegang perangkat Bluetooth terpasang) tetap lewat izin BLUETOOTH_CONNECT. Sebab gagal sambung kini berkalimat toko
dengan teks asli pustaka di belakangnya. *Cacat kedua yang ketemu:* bila jalur pilihan (SDK) gagal DAN kirim langsung lewat kabel juga gagal,
layar hanya menyebut sebab kabel ("Printer Bluetooth gagal (Printer USB tidak ditemukan…)") — kini `cetakAsli` membawa kedua sebab, sebab jalur
pilihan di depan. **Masih belum terbukti** (butuh APK susulan ini): cetak & label lewat Bluetooth, baca/pindah mode kertas, label TSPL, label di
mode tanpa alas; label & mode lewat kabel juga belum dicoba (kabel sedang dicabut saat uji).

**Uji owner kedua di CPad, 20 Nov 2026 ±02.53–03.02 WIB (APK 1.22)** — *terbukti jalan lewat Bluetooth:* struk bergambar TERCETAK (83.791 byte,
±2 detik), baca mode, pindah mode struk ↔ label ↔ tanpa alas, label kertas bersambung terkirim. Jawaban printer saat ditanya modenya:
"Receipt printer", "label printer", **"Linerless printer"** (mode 3 — dulu tampil "tidak dikenali"), dan **kosong** selama ±½ menit sesudah satu
kali pindah dari label ke tanpa alas (printer juga tidak menjawab keadaannya selama itu). Kabar dua sebab (jalur pilihan + kabel) tampil benar.
*Yang ketemu dan ditambal (susulan kedua):* (1) `bacaModeKertas` mengenali "Linerless printer" → `'tanpa-alas'`; jawaban kosong disebut "printer
belum menjawab", bukan "tidak dikenali" (`kalimatModeKertas`). (2) **Penjaga label lawan mode** (`pastikanModeLabel`, dipanggil `cetakLabel` di
jalur SDK): label bahasa struk ke printer di mode label dulu dijawab "kertas habis", perintah label (TSPL) ke printer di mode struk berangkat
tanpa kabar — kini printer ditanya dulu dan dua pasangan yang pasti salah itu ditolak dengan kalimat yang menyebut jalan keluarnya (kode
`SALAH_MODE`, tidak ada yang dikirim). Mode tanpa alas dan mode yang tidak terbaca dibiarkan lewat. Printer tak bisa ditanya: label bahasa struk
tetap dicoba (masih bisa jatuh ke kabel), perintah label berhenti dengan sebab aslinya. (3) Uji sidik jari yang dibatalkan orangnya tampil
"uji dibatalkan" (bukan baris merah berbahasa Inggris); terkunci / belum ada jari / tanpa sensor diberi kalimat (`sidikJariTolak`).
**Masih belum terbukti:** apa yang SUNGGUH keluar di kertas untuk label (log hanya mencatat "dikirim"), label TSPL di stiker bercelah, label di
mode tanpa alas, label & mode lewat kabel.

**Uji owner ketiga di CPad, 20 Nov 2026 ±16.23–16.29 WIB (APK 1.22, halaman `9f0bfc2`)** — *terbukti di perangkat:* mode tanpa alas tampil "mode
STIKER TANPA ALAS" (tambalan susulan kedua); lima label contoh kertas bersambung terkirim dan sesudahnya scanner tablet membaca `UJI-LABEL-0001`
(= kode QR label contoh; dibaca dari catatan layar, owner belum menyebutnya sendiri); kartu NFC terbaca; sidik jari dikenali; kelima lampu dan
padam. Label contoh juga berangkat saat printer di mode tanpa alas (bahasa struk dan perintah label) — hasil di kertasnya belum diketahui.
*Yang ketemu:* cetak contoh pertama sesudah printer menganggur ±3 menit ditulis **"Cetak gagal: keadaan printer tidak diketahui"**; kertas TIDAK
keluar (kata owner); cetak berikutnya 5 detik kemudian keluar (2,1 detik). *Sebab kalimatnya (dibuktikan dari isi pustaka 1.0.16, `TransTask.run`):*
itu `onFailed(UNKNOWN)`, yang hanya datang SESUDAH seluruh data ditulis ke sambungan — pustaka menanyai printer nomor pekerjaannya
(`getPrintId`: 0,6 detik, lalu sampai sebelas kali menunggu jawaban 2 detik berselang 2 detik ≈ 40 detik) lalu menyerah; kalau tulisannya
sendiri ditolak sambungan, menyerahnya ±1 detik. Tanya-keadaan sebelum kirim dijawab benar (kalau tidak, cetak berhenti sebagai `BELUM_KIRIM`).
**Kenapa printer diam pada cetak pertama sesudah menganggur BELUM diketahui** — baru satu kejadian. *Tambalan (susulan ketiga, halaman saja —
APK tetap 1.22):* (1) printer diam sesudah data dikirim (`PRINTER_UNKNOWN` dari pustaka, `PRINTER_DIAM` dari batas waktu aplikasi) =
**hasil tidak diketahui**, bukan "gagal": `cetakAsli` melemparnya berkalimat `KALIMAT_TAK_DIKABARI` ("lihat kertasnya dulu; kalau tidak keluar,
cetak lagi"), kode tetap, kabar asli di `asli`. TIDAK ada kirim ulang otomatis — kalau datanya sampai dan hanya jawabannya yang hilang, kirim
ulang = struk dobel. (2) Jual: untuk keadaan itu kabarnya kalimat tadi, tanpa "Printer … gagal" dan tanpa membuka dialog cetak sendiri (tombol
Cetak tetap ada); label tidak disebut "tidak tercetak"; surat jalan (dua lembar) menyebut lembar ke berapa yang tidak dikabari, juga tanpa
dialog. (3) Layar Perangkat: baris cetak / label yang gagal memuat lama waktunya dan kabar
aslinya — ±1 detik = kiriman ditolak sambungan, ±40 detik = printer diam. (4) Kabar perintah label "tanpa kabar" tidak lagi menyebut "di mode
label" (dikirim juga saat printer di mode tanpa alas). **Masih belum terbukti di perangkat:** penjaga label lawan mode (belum ada percobaan
pasangan yang salah), batal uji sidik jari, label & mode lewat kabel, perintah label di stiker bercelah, hasil kertas di mode tanpa alas, dan
apakah cetak pertama sesudah menganggur SELALU diam (cara uji: diamkan printer ≥ 3 menit, lalu Cetak contoh — catatannya kini memuat lamanya).

**Uji owner keempat di CPad, 20 Nov 2026 ±18.03–18.23 WIB (APK 1.22, halaman `8e3e9ac` = susulan ketiga sudah tayang)** — *terbukti di
perangkat:* susulan ketiga sendiri (baris "Printer tidak mengabari hasil cetaknya …" dengan kabar asli dan lamanya: **43.211 ms** dan **43.369 ms**
— cocok dengan hitungan dari isi pustaka: printer DIAM, bukan kiriman yang ditolak); penjaga label lawan mode (label stiker bercelah ke printer di
mode struk ditolak berkalimat dalam 53 ms, tidak ada yang dikirim); batal uji sidik jari ("uji dibatalkan"). *Yang ketemu:*
(a) **Printer diam itu SERING, dan bukan soal "sesudah menganggur".** Di layar Perangkat 2 dari 4 cetak contoh diam, dua-duanya berturutan
(selang ±40 detik); dua berikutnya keluar (2,3 dan 2,4 detik) padahal didahului jeda 5 dan 3 menit. Tanya-keadaan sebelum kirim selalu dijawab.
**Sebabnya BELUM diketahui** — dari catatan itu tidak bisa dibedakan "printer menahan cetakan" dari "printer tidak menerima datanya".
(b) **Di Jual tiap gagal tercatat DUA baris "dialog cetak perangkat ini" dan kabarnya "Cetak gagal: printer tidak tersambung"** (18.18, 18.19,
18.23; yang berhasil — 18.22 — satu baris). *Sebabnya, dari isi aplikasi dan pustaka (bukan dari perangkat):* pustaka mengerjakan perintah satu
per satu di satu antrean (`PriorityExecutor` satu benang) dan satu sambungan. Tombol Cetak di Jual tidak berubah selama printer belum
mengabari, jadi diketuk lagi. Permintaan kedua menanya keadaan printer, antre di belakang cetakan pertama (yang sedang menunggu printer diam),
habis waktu 4 detik, lalu aplikasi **melepas sambungan** (`lepasDiam` → `release`: antrean dimatikan, soket ditutup) — sambungan yang sedang
dipakai cetakan pertama, yang lalu berakhir `onFailed(OFFLINE)`. Dua permintaan = dua kali jatuh ke dialog = dua baris. Layar Perangkat tidak
kena karena tombol Cetak contohnya memang mati selama mencetak. *Tambalan (susulan keempat, halaman saja — APK tetap 1.22):*
(1) **Satu cetakan pada satu waktu** di `inti/perangkat.js` (`satuCetakan`): selama satu cetakan belum dikabari, `cetakAsli` (jalur mana pun),
perintah label, tanya mode sebelum label, dan pindah mode ditolak berkode `SEDANG_CETAK` SEBELUM menyentuh aplikasi; kuncinya dibuka di ujung
mana pun (berhasil, gagal, tidak dikabari), dan dianggap lepas sendiri sesudah 90 detik bila aplikasi tidak pernah menjawab (batas terpanjang
aplikasi 76 detik) — toko tidak boleh terkunci dari printernya oleh penjaga ini. `masihMencetak(e)` bukan galat printer: layar tidak membuka dialog, tidak mengirim lewat kabel, tidak
menyalakan lampu gagal. (2) Jual: tombol Cetak bertulisan **"Mencetak…"** selama menunggu; ketukan berikutnya hanya dijawab "Cetakan sebelumnya
belum dikabari printer — tunggu kabarnya dulu…", dan kabar itu hilang begitu cetakannya dikabari. Label dan surat jalan ikut aturan yang sama.
(3) Layar Perangkat: cetak contoh lewat SDK menyimpan jawaban printer SEBELUM cetak dan, kalau printer diam, menanyainya lagi SESUDAHNYA
("Keadaan printer sebelum cetak itu: … · sesudahnya: …"), dan baris yang gagal menyebut gaya serta besar kirimannya — data untuk mencari
sebab (a). Yang terlihat sejauh ini: tiga kejadian printer diam yang tercatat di layar Perangkat (uji ketiga 1, keempat 2) semuanya cetak
contoh BERGAMBAR ±84 ribu byte lewat Bluetooth (gayanya dibaca dari cetak berikutnya dengan isian yang sama), dan tiga gagal di Jual juga struk
bergambar; label contoh (kiriman kecil) dan semua tanya keadaan / mode selalu dijawab. Belum dicoba: gaya teks lewat Bluetooth berkali-kali —
itu yang membedakan "kiriman besar lewat Bluetooth" dari sebab lain. **Belum dikerjakan (butuh APK baru):** aplikasi
sendiri masih melepas sambungan milik perintah lain bila dua perintah datang bersamaan (halaman kini tidak mengirimnya), dan menunggu printer
diam tetap ±43 detik (lamanya dari pustaka). **Belum terbukti di perangkat:** susulan keempat ini; apakah struk yang "tidak dikabari" keluar
belakangan; di aplikasi tablet "dialog cetak dibuka sebagai gantinya" sungguh membuka sesuatu atau tidak (aplikasinya tidak punya pencetak
sistem — kalau tidak, baris "dialog cetak perangkat ini" di Struk keluar tercatat untuk struk yang tidak pernah keluar).

**Jawaban owner sesudah uji keempat (20 Nov 2026 malam) dan lanjutannya di PR yang sama:** (1) struk yang "tidak dikabari" **tidak keluar sama
sekali**, juga tidak belakangan — kirimannya yang hilang, bukan cuma jawaban printernya; (2) cetak contoh **gaya teks** lewat Bluetooth keluar dan
lebih cepat (berapa kali dicoba tidak disebut); (3) "dialog cetak dibuka sebagai gantinya" di tablet **hanya berkelebat lalu hilang**.
*Dari (3):* di aplikasi tablet tidak ada dialog cetak yang bisa dipakai, tetapi tiap kali itu satu baris "dialog cetak perangkat ini" tercatat di
Struk keluar untuk struk yang tidak pernah keluar (20 Nov: enam baris, 18.18–18.23). Sekarang di aplikasi tablet (`asliAda()`): Jual dan surat
jalan tidak memanggil `window.print()` dan tidak mencatat baris; kabarnya "… struk TIDAK tercetak. Bereskan printernya, lalu tekan Cetak lagi"
dengan sebab printernya tetap terbaca. Di peramban (HP, Mac) dialog cetak tetap seperti dulu. Enam baris 20 Nov itu TIDAK disentuh. Pintu
dialog lain (Laporan › cetak dokumen, Uang › cetak) belum diperiksa di tablet.
*Dari (1) dan (2):* yang hilang selalu kiriman besar (struk bergambar ±84 ribu byte = 5 pita `GS v 0`; pita pertama pun tidak tercetak);
pustaka SUNMI menulis 1.024 byte beruntun tanpa jeda dan tidak punya pintu kirim berjeda. **Sebab pastinya tetap belum diketahui.**
*Percobaan (halaman saja, bawaan MATI):* layar Perangkat › "Bluetooth: kirim struk bergambar per potong" (`btPotong`). `epSusunGambar`
mengembalikan `batas` (ujung tiap pita kecuali yang terakhir), `epPotong` memecah kiriman di situ, `kirimCetak(byte, jalur, batas)` memotong
HANYA di jalur Bluetooth, dan `cetakAsli(data, jalur, potongan)` mengirim potong demi potong lewat `PrinterSunmi.cetak` — tiap potong ditanya
keadaannya, dikirim, dan ditunggu kabarnya — di bawah SATU kunci `satuCetakan`. Potong pertama gagal = belum ada yang di kertas → perlakuan
biasa (boleh jatuh ke kabel dengan kiriman utuh). Potong berikutnya gagal = sebagian sudah di kertas → `PRINTER_TERPOTONG` ("Struk TERPOTONG
di kertas: N dari M potong tercetak … sobek kertasnya, lalu cetak lagi"), tanpa kirim ulang lewat jalur mana pun. Harganya: ±1 detik per
potong (struk contoh 5 potong ≈ 6 detik, dari 2,3 detik). **Belum terbukti di printer toko:** apakah per potong sungguh menghilangkan
"printer diam", apakah sambungan antar potong terlihat di kertas, dan apakah printer mau melanjutkan potong berikutnya selagi kertas potong
sebelumnya masih menjulur. Kalau terbukti, langkah berikutnya memindahkan kirim per potong ke dalam aplikasi (APK baru) supaya tanya-keadaan
per potong tidak perlu dan waktunya turun.

**Jalur cetak lewat JARINGAN (paket jaringan, 20 Nov 2026 malam — butuh APK baru):** owner memperlihatkan halaman setelan bawaan printer
(dibuka lewat alamat printer di jaringan; QR "WLAN"/"LAN" di struk uji jaringan = tekan dua kali tombol pairing). Printer toko ternyata
tersambung ke router lewat kabel LAN dan Wi-Fi, dan di toko tablet berada di router yang sama (kata owner). *Uji sebelum membangun:* struk
contoh bergambar yang SAMA dengan layar Perangkat (83.848 byte — kiriman yang lewat Bluetooth hilang ±5 dari 8 kali) dikirim dari Mac lewat
pintu resmi SUNMI "Cloud Printer Over LAN HTTP": **6 dari 6 keluar utuh** (foto owner), tiap kiriman diterima 35–61 ms dan printer melaporkan
tiap pekerjaan `printed`. *Pintunya* (dokumen SUNMI + dicoba ke printer toko): `POST http://<alamat>/cgi-bin/print.cgi?copies=1`, badan =
heksa ESC/POS sebagai `text/plain` → `task_id: N`; `POST /cgi-bin/status.cgi[?task_id=N]` → baris `printing / no_paper / paper_jam /
paper_not_taken / platen_opened / thermal_head_overheated / step_motor_overheated: yes|no` + `task_status: printed | not printed`.
Nomor seri TIDAK wajib (tanpa nomor seri diterima; nomor seri yang salah ditolak) — jadi siapa pun di Wi-Fi yang sama bisa mencetak.
*Yang dibangun:* (1) `inti/perangkat.js`: `alamatPrinterSah` (hanya IPv4 pribadi — pintu ini tidak bisa dipakai mengirim ke luar jaringan
toko; tempelan `http://…/#/…` dari QR dirapikan), `bacaJawabJaringan`, `halanganJaringan` (kode & kalimat sama dengan jalur SDK),
`b64KeHeksa`, `printerJaringanStatus`, dan `cetakJaringan` di dalam `cetakAsli(data, 'jaringan', null, { alamat })`: tanya keadaan dulu
(halangan pasti / bukan printer = tidak ada yang dikirim) → kirim → tanya pekerjaannya tiap 0,4 detik sampai `printed` (paling lama 50 kali).
Sesudah kiriman berangkat, apa pun yang tidak jelas = `PRINTER_DIAM` ("lihat kertasnya"), tanpa kirim ulang; gagal SEBELUM kirim
(tidak terjangkau, aplikasi lama) = `BELUM_KIRIM` → kabel USB dicoba, kedua sebab terbaca. Satu kunci `satuCetakan` seperti jalur lain.
Permintaannya dititipkan ke plugin inti Capacitor **CapacitorHttp** (halaman https tidak boleh memanggil http:// sendiri) — semua logika di
halaman, bisa diubah tanpa APK baru. (2) `inti/printer.js`: jalur `'jaringan'` di `PR_JALUR`, setelan `alamatPrinter` (hanya di perangkat
ini, tidak masuk data toko; catatan Struk keluar hanya menulis "printer aplikasi tablet (jaringan Wi-Fi/LAN)", tanpa alamat),
`kirimCetak(byte, jalur, batas, { alamat })`, `sebutPrinter`. Label stiker bercelah (perintah label) BELUM bisa lewat jaringan — ditolak
berkalimat; label kertas bersambung bisa. (3) Layar Perangkat: kotak "Alamat printer di jaringan" (tampil hanya untuk jalur jaringan),
Periksa printer dan Cetak contoh memakai alamat di kotak itu. (4) `apk/pasang.py`: `android:usesCleartextTraffic="true"` di `<application>`
— satu-satunya perubahan aplikasi; isi campuran di WebView tetap ditolak (`allowMixedContent: false`), dan perakitan berhenti bila manifest
memakai `networkSecurityConfig`. *Terbukti:* kode halaman cabang ini, dijalankan di panel peramban Mac dengan CapacitorHttp diganti `fetch`,
menanya printer toko ("siap") dan mencetak satu struk contoh lewat jaringan (pekerjaan dilaporkan `printed`, 3,1 detik). **Belum terbukti:**
dari TABLET (butuh APK baru terpasang: apakah CapacitorHttp sungguh terpanggil dan HTTP polos sungguh diizinkan), surat jalan dan label lewat
jaringan, dan kelakuan saat Wi-Fi toko putus di tengah cetak. *Tugas owner:* pasang IP statis di halaman setelan printer (alamat DHCP bisa
berubah), pasang APK baru, isi alamat di layar Perangkat. Alamat, nomor seri, dan MAC printer tidak ditulis di repo.

**Uji owner kelima (APK 1.25, 20 Nov 2026 ±21.38–22.05 WIB) dan susulannya:** *Terbukti dari tablet:* jalur jaringan — Periksa printer "siap",
lima cetak contoh gaya gambar (83.848 byte) tercetak 5 dari 5 dalam ±3,3 detik, dan dua struk dari Jual; kata owner lancar, tidak seperti
Bluetooth. Kunci "satu cetakan" juga terbukti (tombol "Mencetak…", ketukan kedua hanya dijawab "tunggu kabarnya dulu"). Bluetooth sendiri
tetap tidak tetap: satu struk bergambar "tidak mengabari", lalu enam berturut-turut keluar. *Percobaan kirim per potong:* foto owner
memperlihatkan satu lembar berisi lima kali kepala struk (hiasan + logo) berturut-turut tanpa lanjutan dan tanpa potong, disusul satu struk
contoh gaya teks yang utuh — tafsiran Claude: tiap percobaan hanya potong pertama yang sampai ke kertas; catatan layar Perangkat untuk
percobaan itu tidak ada, jadi sebab potong kedua berhenti belum diketahui. **Dicabut atas keputusan owner malam itu juga ("Ya, cabut"):**
saklar di layar Perangkat, setelan `btPotong`, pemotong kiriman (`epPotong`, batas potong dari `epSusunGambar`), lingkar potong di
`cetakAsli`, dan kode `PRINTER_TERPOTONG` beserta cabangnya di Jual — satu struk kembali satu kiriman; `kirimCetak(byte, jalur, timpa)` dan
`cetakAsli(data, jalur, opsi)` kehilangan argumen potongnya. Setelan `btPotong` yang telanjur tersimpan di tablet diabaikan. *Cacat yang ketahuan:* di
jalur jaringan tombol Baca mode dan Pindah mode menjawab "Printer SUNMI tidak ditemukan di USB — pastikan … tercolok ke stand" (empat kali),
sebab mode kertas selalu dicari lewat kabel bila jalurnya bukan Bluetooth. Lewat jaringan mode kertas memang tidak bisa diurus (pintu
jaringan printer hanya menerima cetakan dan tanya keadaan), jadi sekarang `lewatSdk` (`inti/perangkat.js`) mencobanya lewat SDK SUNMI:
Bluetooth dulu (mati atau belum dipasangkan = ditolak seketika), lalu kabel (pencarian USB makan 6 detik); hanya gagal yang pasti belum
mengirim apa-apa yang boleh lanjut ke cara berikutnya, dan bila dua-duanya gagal kalimatnya menyebut kedua sebab. Layar menyebut jawaban
datang lewat mana. Jalur kabel dan jalur Bluetooth tidak berubah (tidak diam-diam pindah cara). Halaman saja, tanpa APK baru. *Setelan
halaman printer:* owner menaikkan Density ke 130 dan Quality ke 100 — hasil di kertas sama, hanya kertas keluar jauh lebih lambat. Sistem
toko tidak mengirim perintah kepekatan atau mutu apa pun (dicabut di #145), jadi tidak ada yang bertabrakan; Quality memang menukar
kecepatan dengan mutu. **Belum terbukti di perangkat:** tombol mode di jalur jaringan sesudah tambalan ini, label dan surat jalan lewat
jaringan, Wi-Fi putus di tengah cetak.

**Uji ukuran kiriman Bluetooth (owner 23 Nov 2026: "Uji ukuran, tanpa APK"):** fakta dari bytecode pustaka SUNMI 1.0.16 (bukan dari perangkat):
`TransTask.run` menulis kiriman 1024 byte beruntun tanpa jeda lewat `BtDevicePort.sendData` = `BluetoothSocket.getOutputStream().write()`; IOException
ditelan (−1) dan hasilnya diabaikan `TransTask`; sesudah itu tidur 600 ms lalu SEKALI menanya nomor pekerjaan (`getPrintId`, jawaban harus tepat 4 / 7
byte). Dugaan "printer kewalahan menerima kiriman besar lewat Bluetooth" BELUM terbukti. Layar Perangkat › Printer struk › **Uji ukuran Bluetooth (5
struk)**: struk uji ke-n = n pita gambar (`escpos.js epUjiUkuran`, ±17 ribu byte per pita di 80 mm), tiap pita berakhir 16 baris hitam penuh (jumlah garis
di kertas = pita yang sampai), baris SELESAI di ujung; dikirim SELALU lewat `sunmi-bt`, satu per satu menunggu kabar printer, jeda 5 detik; jatuh ke kabel
atau ditolak = berhenti, uji tidak sah. `perangkat.js kesimpulanUkuran` membaca kabar printer: pola ukuran (yang kecil keluar, mulai ukuran tertentu diam)
= dugaan menguat, BELUM bukti (ulangi); acak = melemah; semua diam = Bluetooth / ambang di bawah 17 ribu byte; selalu disuruh mencocokkan kertas. Halaman
saja. Obat (kirim berjeda di plugin = APK baru) baru dibangun sesudah pola yang sama terlihat dua kali.

**Gerbang "Siapa yang jaga?" tidak lagi bisa digeser di tablet (owner 21 Nov 2026: "benerin gerbang yang belum fix, itu masih bisa
digeser-geser"):** di CPad mendatar layar aplikasinya ±1067 × 585 titik CSS (dihitung dari tangkapan layar owner: 1 titik CSS = 1,2 titik
tangkapan). Panel jaga 560 px + jarak lajurnya lebih lebar dari separuh layar dan lebih tinggi dari layar → gerbang bisa digeser ke samping
dan ke bawah, logo toko tertutup, tombol "Keluar dari akun tablet" di luar layar. Sekarang (`css/gerbang.css`): wadah gerbang tidak bisa
digeser mendatar; di tablet mendatar panel jaga jadi DUA LAJUR (kiri nama + keterangan + keluar, kanan PIN), selebar lajurnya, duduk di
bawah logo; daftar nama yang panjang digulir di daftarnya, bukan gerbangnya; di tablet tegak cincin dikecilkan selama panel jaga tampil.
Aturan tata letak itu hanya untuk panel yang tampil (`:not([hidden])`) — panel tersembunyi tetap tersembunyi. *Bilah menu bawah:* akun
tablet hanya punya empat menu (Stok, Jual, Pelanggan, Menu), tetapi bilahnya dibagi lima lajur mati sehingga lajur kelima kosong di kanan;
sekarang lajurnya mengikuti jumlah menu yang tampil (`css/identitas.css`). *Terbukti di panel peramban:* 1067 × 585 mendatar dan 667 × 985
tegak — 1, 3, 4, 8, 12 orang; salah PIN; belum pilih nama; tanya lanjut — tanpa geser, panel di bawah logo, tombol Keluar terlihat; juga
1156 × 635, 1280 × 720, 1024 × 600, 1440 × 900 tanpa geser; bilah menu empat lajur rata 15–1052. **Belum terbukti di CPad.** Nama peran di
layar: "Penjaga laci" (dulu "Ben (penjaga laci)"; kunci perannya tetap `ben`).

**Tanda terima barang masuk untuk supir pemasok (owner 21 Nov 2026: "Ya mulai dari tanda terima barang masuk untuk supir pemasok"):**
bukti untuk pemilik pemasok, dibawa supir: barang apa yang diterima toko dan berapa yang sudah dibayar. Logika `baru/js/layar/terima-barang-logika.js`
(awalan `tbm`, tanpa DOM, hanya mengimpor format), layar `baru/js/layar/terima-barang-panel.js`. HANYA MEMBACA: mencetak tidak mengubah stok, modal,
bon, atau laci. Isi: kop toko, nomor `TT-<yymmdd>-<4 angka terakhir id kedatangan>` (dicetak ulang = nomor sama), tanggal datang, pemasok, baris
merek × karung × isi = kg (baris bal: "n bal = kg"), JUMLAH, nilai nota = jumlah subtotal baris TANPA upah bongkar, lalu pembayaran: tunai = LUNAS;
bon = "Sudah dibayar" + SISA BON menurut buku utang pemasok (`ckBayarBon().dibayarMesin`, angka yang sama dengan sisa bon di Harga & Pemasok;
tanggal tiap bayaran dicetak bila jumlahnya persis sama). Harga per kg dan subtotal per baris TIDAK dicetak. Lembar memuat "Keadaan per <tanggal jam>,
dicetak <nama>", karena bon bisa dicicil sesudahnya. Dua lembar gaya teks: LEMBAR PEMASOK (dibawa supir) lalu LEMBAR TOKO (ditandatangani supir,
tempat nama terang & jam, arsip). **Akun tablet tidak membaca pembayaran pemasok** (`utangPemasokMutasi` bukan BACA_STAF): untuk bon, baris Dibayar
dan Sisa dikosongkan jadi titik-titik untuk ditulis tangan dan diparaf — tidak pernah mencetak "sisa = nilai nota" seolah belum dibayar; tunai tetap
tercetak LUNAS (terbaca dari kedatangannya sendiri). Di layar akun bukan-owner rupiah tidak tampil (di kertas tetap ada). Letak: owner — lembar Stok ›
Barang masuk, kartu muncul sesudah SIMPAN dan saat kedatangan diketuk untuk koreksi; akun tablet — tombol Stok › "Tanda terima barang masuk" (daftar
12 kedatangan terakhir, pilih satu). Cetak: satu cetakan pada satu waktu, printer diam = "lihat kertasnya", di aplikasi tablet tidak membuka dialog,
WhatsApp hanya di peramban. Alat uji `alat-uji/uji_terima_barang.py` (jsc + kontrol, masuk CI).

**Titipan uang keluar & pesan dari tablet, notifikasi (owner 21 Nov 2026; rules v13):** orang yang jaga tablet mencatat uang keluar (belanja toko ·
untuk karyawan · kasbon karyawan) dan pesan untuk owner dari kartu paling atas Menu akun tablet. Keputusan owner: **menunggu owner** — titipan =
dokumen `persetujuan` "menunggu" (tindakan `uangKeluar` / `pesan`), BUKAN dokumen uang; laci di buku baru berkurang saat owner menyetujui. Logika
`baru/js/layar/titipan-logika.js` (awalan `tp`), panel tablet `titipan-panel.js`. Owner memutus di Uang › Uang keluar (Setujui · **Betulkan**
nominal / keterangan / jenis / nama · Tolak beralasan; pesan: Tandai dibaca + balasan) atau papan Persetujuan (Menu) — **satu pintu**
`tpSusunPutus`: persetujuan + uangnya dalam satu kiriman (belanja toko / untuk karyawan → `pengeluaranHarian` kategori toko, `untuk` toko/karyawan;
kasbon → `kasbonMutasi` ambil), **bertanggal & berjam titipannya** (saat uang keluar dari laci; titik kas per tanggal membuat kas tidak dobel
walau disetujui sesudah tutup hari), dari laci, `dariPersetujuan` = id titipan; betulan menyimpan angka asli (`koreksiOwner`, `nominalAsli`, …);
penjaga putus dua kali, uang dobel, bulan terkunci. Titipan lama tanpa `jenis` = belanja toko. **Cacat terpendam yang ikut dibetulkan:** papan
Persetujuan dulu hanya menandai titipan "disetujui" tanpa menulis uangnya, dan "setujui semua yang kecil" hanya mengirim dokumen PERTAMA tiap
putusan. Tutup hari menyebut titipan yang masih menunggu (rekap + pita merah). Kisi peran `uangKeluar` "tidak boleh" = tombol mati di tablet;
"boleh sendiri" / "minta owner" = titipan. **Notifikasi dalam aplikasi** (`kabar-baru-logika.js`, dipasang di `app.js`): owner diberi kabar
permintaan BARU dari tablet; akun tablet diberi kabar putusan permintaannya sendiri — pita di atas layar (ketuk = buka layarnya), getar, bunyi
pendek (sesudah layar pernah disentuh), lampu CPad kejadian `owner` (sian berkedip), lencana ikon owner; pembanding pertama sesudah data lengkap
tidak berbunyi. **Push HP saat aplikasi tertutup:** fungsi server `functions/index.js` (`kabarOwner`, pemicu `persetujuan` baru → FCM ke token
`notifOwner`, membuang token mati, tidak menulis data toko), service worker `baru/notif/sw-notif.js` (lingkup sendiri, tidak berebut dengan
`sw-baru.js`), penyala `baru/js/data/notif-hp.js` (izin diminta langsung dari ketukan; iPhone hanya dari Layar Utama), kartu di Menu › Toko ini ›
Perangkat & antrean. Kunci VAPID proyek di `aturanToko/notif`. Langkah owner (rules v13, kunci, pasang fungsi lewat Cloud Shell `functions/pasang.sh`,
nyalakan per perangkat): `docs/notifikasi-hp.md`. CSP /baru/ + `firebaseinstallations` & `fcmregistrations`. Alat uji `alat-uji/uji_titipan.py`
(jsc + kontrol, masuk CI) + rules v13 di `periksa_rules.py` / `uji_rules_emulator.py` (22 kasus ★U).

**Ringkas hari ini di tablet (owner 21 Nov 2026; rules v14):** kartu paling atas Menu akun tablet — omzet & nota, tunai / QRIS / bon baru, retur, bon
dibayar, **perkiraan isi laci** (= rumus laci Tutup hari `rumusLaci` − titipan tablet yang belum diputus) dengan rincian, **uang keluar hari ini**
(gerakan kas mesin, dikelompokkan kamus yang sama `tdNamaGerak`), per orang yang jaga, terlaris (kg), stok tipis (`daftarBarang`, ambang hari kritis),
pesanan jatuh hari ini / lewat, surat jalan di jalan, bayar di tempat belum disetor; tombol Cetak (printer tablet). Keputusan owner: **data uang dibuka**
untuk akun tablet yang ditandai owner, tampil hanya untuk **satu orang pilihan owner** (lewat PIN di "Siapa yang jaga?"). Logika
`baru/js/layar/ringkas-tablet-logika.js` (awalan `rt`, tanpa tulisan), panel `ringkas-tablet-panel.js`. Server: rules v14 `stafBacaUang()` — akun Penjaga
laci aktif dengan `aksesAkun.bacaUang == true` membaca 10 koleksi uang + `pengaturan/titikKas` (baca saja; `docs/uji-rules-v14.md`). Aplikasi:
`akses.js` `BACA_UANG` / `DOK_UANG` / `pendengarUang` (TIDAK masuk `pendengarPeran`, jadi `angkaBoleh` & layar staf lain tidak berubah);
`firebase.js` `setelDataUang` memasang pendengar uang hanya selama orang pilihan owner jaga dan mencabutnya + **mengosongkan memorinya** begitu orang lain
jaga / tirai menutup / tanda dicabut (`app.js` `segarkanUang` tiap ganti orang & tiap data/status). Data uang belum lengkap / ditolak server / akun belum
ditandai = laci & uang keluar TIDAK dihitung (kalimat sebabnya), bukan Rp0. Owner mengatur di Menu › Toko ini › Peran & persetujuan › Orang di tablet ›
kartu **Ringkas hari ini di tablet**: "Dibuka oleh" (satu orang atau mati — `aturanToko/peran.ringkasOrang`) dan "baca data uang" per akun Penjaga laci
(dua ketukan; peran turun dari Penjaga laci = tanda ikut mati). Alat uji `alat-uji/uji_ringkas_tablet.py` (jsc + kontrol, masuk CI; di Mac owner juga
asap di atas cadangan toko: kartu = Tutup hari) + rules v14 di `periksa_rules.py` / `uji_rules_emulator.py` (22 kasus ★W).
Susulan 22 Nov (#168): baris tanda akun berjudul **Akun tablet** + email; stok tipis = minus dulu lalu barang yang MASIH ADA (sisa + hari), barang yang sudah
habis tapi masih laku = satu kalimat (jumlah + 3 paling laku), bukan baris "±0 hari".

**Barang masuk & bayar supir di tablet (owner 22 Nov 2026, paket ③; rules v15):** Penjaga laci mencatat kedatangan di Stok › Barang masuk (form tablet
`gambarMasukTablet`, `stok.js`): kedatangan LANGSUNG jadi stok + **bon pemasok** (`caraBayar` 'utang', tanggal hari ini, `dariTablet`), harga per kg dari nota
supir. Keputusan owner (ditanya di depan): harga beda dari harga lalu → kedatangan ditandai (`hargaBeda`) dan owner dikabari (owner membetulkan dari HP lewat
koreksi kedatangan); pencatat Penjaga laci saja (`SERVER_BUKA.kedatangan = ['ben']`); **upah bongkar** diisi di form yang sama → titipan jenis `bongkar`
(menunjuk `batchId`), kedatangannya sendiri ditulis `biayaBongkar` 0; **bayar ke supir** → titipan jenis `bayarBon` (pemasok + batchId) — owner memilih bonnya
saat menyetujui (bawaan = bon kedatangan itu, `tpBonPilihan`). **Merek baru dicatat** (owner 22 Nov 2026: "jangan ditolak, nanti gua koreksi / hapus
kedatangannya"): buku baru atas nama yang diketik, TANPA kelas — draf tablet membawa `tanpaTebakKelas` sehingga `hitungMasuk` tidak memakai tebakan kelas dan
peta kelas tidak ditulis (jalur owner tetap memakai tebakan) — ditandai `merekBaru` dan disebut paling depan di kabar; kelas, jenis beras & harga jual diatur
owner. Nama yang diarsipkan tetap ditolak dengan kalimat (memulihkan = owner); harga jauh dari modal (pertanyaan varian) dicatat sebagai barang yang sama +
`hargaJauh`. Satu kiriman: kedatangan + titipan bongkar + titipan bayar supir + **kabar barang masuk**
(`persetujuan` tindakan `barangMasuk`, owner menandai "sudah diperiksa" seperti pesan). Logika `baru/js/layar/masuk-tablet-logika.js` (awalan `mt`, tanpa
tulisan). Owner memutus di Uang › titipan / papan Persetujuan lewat `tpSusunPutus` (`titipan-logika.js`): setuju upah bongkar = kedatangan ditulis ulang
dengan `biayaBongkar` + n dan `bongkarTitipan` (modal barang + kas keluar laci bertanggal datang, rumus mesin yang sama; penjaga dobel); setuju bayar supir =
`utangPemasokMutasi` bayar dari laci **bertanggal titipan**, ke bon pilihan (`hitungBayar` Bon pemasok: satu pembayaran satu bon, tidak melebihi sisa). Kartu
"Uang keluar & pesan" tablet punya jenis **Bayar bon pemasok** (bon lama lewat supir). Tanda terima tablet menyebut uang yang dibayar ke supir dari titipan
(`titipSupir`). Koreksi kedatangan owner membawa `dariTablet`, `hargaBeda`, `hargaJauh`, `merekBaru`, `bongkarTitipan`. Server: rules v15 `stafCatatMasuk(['ben'])`,
`stafKabarMasuk(['ben'])`, jenis titipan + `bongkar` / `bayarBon` (`docs/uji-rules-v15.md`, 23 kasus ★X). Notifikasi HP menyebut jenis baru sesudah owner
memasang ulang fungsi (`functions/pesan.js`). Alat uji `alat-uji/uji_masuk_tablet.py` (jsc di atas data contoh: kiriman, penjaga kiriman, laci sebelum/sesudah
setuju, bon, tanda terima; kontrol) + `uji_titipan.py`, `uji_akses_baru.py`, `uji_terima_barang.py`, `periksa_rules.py`, `uji_rules_emulator.py`.

**Tutup hari dari tablet (owner 22 Nov 2026, paket ④; rules v16):** kartu **Tutup hari** di Menu akun tablet (`tutup-tablet-panel.js`, hanya Penjaga laci
yang kisi `hitungLaci`-nya bukan "tidak"). Keputusan owner (ditanya di depan): Penjaga laci **menghitung laci per pecahan**, **timbang cepat** (barang
karung yang sama dengan lembar owner, `barangTimbang`), **cek wadah** (wadahLiteran 'cek' seperti di Jual, langsung tercatat) dan **amankan laci** (tablet
menyebut "pindahkan Rp… ke brankas" = hitungan − uang kembalian owner `aturanToko/tutupHari`, terbaca Penjaga laci lewat `DOK_BEN`; setelan tak terbaca =
tidak ditebak, uangnya tetap di laci; Ben menandai sudah / tidak dipindah). **Hitung buta**: tablet tidak pernah menampilkan seharusnya / selisih / alasan —
itu di HP owner. Kiriman = SATU `persetujuan` tindakan `hitungLaci` (menunggu; `tanggal` = hari yang DITUTUP, lewat tengah malam sebelum jam 12 = kemarin;
`lembar`, `receh`, `hitung`, `amankan`, `kembalian`, `timbang`, `cekWadah`). Cek QRIS & sisihkan laba tetap owner. **Owner menyelesaikan lembar** di
Uang › Tutup hari: "Pakai hitungan ini" (`hlTerapkan`, `tutup-tablet-logika.js`) mengisi laci, timbang & amankan (Ben tidak memindah = amankan DILEWATI);
draf membawa `dariHitung`, jam & tanggal tulis, `amankanTetap`. `hitungTutup`: laci SEKARANG = hitungan + uang laci yang tercatat **sesudah jam hitung**
(`tdSesudahHitung`: gerakan kas tempat laci + amplop/pindah uang, hari yang sama, jam lebih besar) — selisih tidak berubah oleh nota sesudah hitungan;
brankas = angka tablet. `susunTutup` menulis `kasFisikLaci` = laci saat ditutup, `dariTablet` {id, oleh, jam, hitung, sesudah, amankan}, dan di kiriman
yang sama: hitungan dipakai → `disetujui` (+ `tutupJam`), hitungan lain hari itu yang masih menunggu → `dibaca` (tidak dipakai). "Minta hitung ulang" =
ditolak beralasan (`hlSusunTolak`), terbaca di tablet. Papan Persetujuan tidak bisa "Setujui" hitungan (diarahkan ke Tutup hari); Tolak = minta hitung
ulang. Pita di Uang › Uang keluar menunjuk Tutup hari; kabar dalam aplikasi & push HP (`functions/pesan.js`, sesudah fungsi dipasang ulang) menyebut
hitungan laci. Server: rules v16 `stafHitungLaci(['ben']) && tglStaf` + aturanToko `tutupHari` terbaca ben (`docs/uji-rules-v16.md`, 19 kasus ★Y). Alat uji
`alat-uji/uji_tutup_tablet.py` (jsc + kontrol) + `periksa_rules.py`, `uji_rules_emulator.py`.
*Paket A (2 Des 2026, TH-4 · TH-5 · TH-6):* (1) uang yang SUDAH dipindah ke brankas di tablet (`amankanTetap`) = fakta — `hitungTutup` menganggap langkah
amankan beres selama hitungan tablet dipakai (status yang tergeser ke "belum" tidak lagi menghapus `pindahUang`); jalan keluarnya tetap Lepas hitungan tablet.
(2) "Pakai hitungan ini" membawa `timbangSistem` (buku tiap merek SAAT ditimbang di tablet); pembanding timbang = angka itu, jadi jualan sesudah ditimbang
tidak jadi "lebih" palsu (buku sesudah = buku sekarang + beda). Sistem tablet dihitung dari cache tablet — jualan perangkat lain yang belum sampai ke tablet
bisa membuat "kurang" palsu. (3) Tutup ULANG: penyesuaian timbang tutup sebelumnya (`dariTutup`) dihapus HANYA untuk merek yang ditimbang ulang sekarang;
sistem dasarnya = buku − Σ penyesuaian lama merek itu (untuk sistem tablet: hanya bila hitungannya tersusun sesudah tutup sebelumnya), jejak `koreksiBatal`
penyesuaian yang diganti dibawa ke penggantinya. Merek lain: penyesuaiannya tetap, baris timbangnya dibawa ke `tutupHari.timbang` bertanda `dibawa` (jam tutup
asal), tidak masuk "tidak dikerjakan", rekap menulis "dari tutup jam X".

**Cetak di tablet untuk Uang dan Laporan (owner 21 Nov 2026: "Oke kita bangun yang ini"):** di aplikasi tablet dialog cetak hanya berkelebat
lalu hilang, jadi tombol Cetak di Uang (slip upah, rekap tutup hari) dan di Laporan (dokumen) terasa mati. *Uang:* di aplikasi tablet kedua
teks itu dicetak LANGSUNG ke printer struk lewat `cetakTeks` (`inti/printer.js`) — selalu gaya teks, apa pun gaya struk yang disetel —
sesudah diubah jadi garis struk oleh `epGarisDariTeks` (`inti/escpos.js`): baris pertama jadi judul, baris "label   nilai" dipisah supaya
nilainya rata kanan selebar kertas, tanda yang tidak ada di printer diganti padanannya (÷ → /, ≈ → ~ ditambahkan). Satu cetakan pada satu
waktu; tiap ujung dikabarkan (tercetak lewat jalur apa · tunggu kabarnya · lihat kertasnya · TIDAK tercetak beserta sebabnya). Di peramban
(HP, Mac) tetap dialog cetak seperti dulu. *Laporan:* dokumen berkop itu untuk kertas besar; di aplikasi tablet CETAK dan simpan PDF ditolak
berkalimat SEBELUM nomornya dihitung, jadi tidak ada nomor Cetakan bernomor yang terpakai untuk dokumen yang tidak pernah keluar; kirim WA
tetap jalan. Halaman saja, tanpa APK baru. *Terbukti di Mac* (aplikasi tiruan): slip contoh berangkat sebagai 453 byte teks tanpa gambar dan
tanpa QR, nilainya rata kanan. **Belum terbukti di perangkat.**

**QR nota pindah ke DALAM gambar struk (owner 20 Nov 2026 malam: "barcode pindahin" ke samping tanda tangan; struk mau rapat atas-bawah):**
ruang kosong di struk dilacak dulu. *Bawah (±8 mm walau baris kosong sudah 0):* QR selama ini digambar PRINTER lewat perintahnya sendiri
(`GS ( k`), jadi selalu jadi baris tersendiri di bawah gambar struk, baru sesudah itu potong. *Atas (±10 mm):* jarak kepala cetak ke pisau —
kertas itu sudah lewat kepala cetak waktu struk sebelumnya dipotong; sistem toko tidak bisa menghapusnya. Satu-satunya saklar ada di halaman
setelan printer › Cutter Settings › "Top paper saving mode (only valid for full cut mode)" (teks dibaca dari halaman printer; cara kerjanya
belum terbukti, dan butuh Potong = penuh). *Yang dibangun:* `inti/qr.js` — penyusun QR murni (mode byte, koreksi M, versi 1–6 = sampai 106
huruf; lebih dari itu / huruf di luar ASCII → `null`). `gambarSertifikat` menggambar QR di celah antara ujung garis tanda tangan dan tepi
kiri cap: modul 3–5 titik (`qrTitikMuat`; QR nota 28 huruf = versi 3 = 29 modul × 4 titik ≈ 14,5 mm di kertas 80 mm, × 3 titik di 58 mm),
tanda tangan dan cap digeser turun supaya segaris tengah dengan QR, nama yang melayani dikecilkan bila menabrak. Hasil gambar membawa
`qrDiGambar`; `susunCetak` membuang perintah QR printer HANYA bila itu `true` — struk berakhir `ESC a 0 · ESC d <umpan> · GS V`, tepat
sesudah hiasan bawah. Gaya teks, dan struk yang QR-nya tidak muat, tetap memakai QR printer di bawah seperti dulu. Pratinjau struk di Jual
memuat QR yang sama. Logo tetap di sistem toko (gambar atas/bawah di halaman printer dibiarkan "nothing"). *Terbukti di Mac:* QR di
gambar struk (sesudah dijadikan hitam-putih, 80 mm dan 58 mm, nama pendek dan panjang) dibaca pemindai sungguhan (BarcodeDetector di panel
peramban) = teks notanya; penyusunnya dibaca 18 dari 18 untuk versi 1–6. **Belum terbukti di perangkat:** QR ±14,5 mm itu dibaca scanner
CPad dari kertas (dulu ±18 mm), dan potongan bawah sungguh rapat di printer toko.
*Lulus uji owner 21 Nov 2026 ±02.00:* QR di samping tanda tangan dibaca scanner CPad dan notanya terbuka; potongan bawah rapat. Kosong di
ATAS belum sesuai kemauan owner (saklar hemat kertas di halaman printer sudah dicentang; sistem toko tidak punya perintah umpan mundur).

**Satu perintah printer pada satu waktu, di sisi APLIKASI (owner 21 Nov 2026: "boleh kita kerjakan yang ini" — butuh APK baru):** sampai
APK 1.25 penjaganya hanya di halaman (`satuCetakan`). Kalau dua perintah tetap sampai ke aplikasi (halaman lama di perangkat lain, pintu
cetak yang belum lewat kunci), perintah kedua menanya printer, antre, habis waktu, lalu melepas sambungan yang sedang dipakai perintah
pertama. `PrinterSunmiPlugin` kini punya pintu: `status`, `cetak`, `bukaLaci`, `mode`, `setelMode`, `tspl` mengambil pintu di baris
pertamanya (`ambilPintu`); selama pemegangnya belum selesai, perintah lain ditolak berkode `SEDANG_CETAK` TANPA menyentuh sambungan, dan
`lepas` tidak melepas sambungan milik perintah yang sedang jalan. Semua jawaban plugin lewat `jawab()` / `tolak()`, yang melepas pintu lebih
dulu — tidak ada jalan keluar yang meninggalkan pintu terkunci; pemegang yang tidak pernah selesai dianggap lepas sesudah 90 detik (sama
dengan kunci halaman, lebih lama dari perintah terpanjang 12 + 4 + 60 detik); jawaban terlambat perintah lama tidak membuka pintu perintah
baru. Halaman: `cetakAsli` yang ditolak `SEDANG_CETAK` oleh aplikasi TIDAK jatuh ke kabel (bisa dobel) dan tidak memanggil `lepas` — sampai
ke layar sebagai "tunggu kabarnya dulu". **Belum terbukti:** kompilasi Java (Mac ini tanpa JDK — dibuktikan bangun APK di CI) dan
kelakuannya di CPad.

**CI dipercepat (owner 22 Nov 2026: "bisa dipercepat?"):** diukur di PR #171 — gladi tutup buku 77–87 menit (4 skenario ±43 + 6 kontrol ±32,
berurutan), `uji` 14–21 menit (102 langkah berurutan), `uji-peramban` ±12 menit, dan cabang ber-PR menjalankan semuanya DUA kali (push + PR; runner
macOS gratis paling banyak 5 sekaligus → antre). Sekarang: `pages.yml` push hanya di main (cabang diuji lewat pull_request); `uji` = matriks tiga
bagian, `uji-peramban` = dua (tiap langkah `if: matrix.bagian == N`, dibagi dari durasi nyata ±6 menit per bagian; ambil tag sistem-lama + uji
dokumen sisa satu bagian); `terbitkan` tetap menunggu SEMUA bagian. Gladi = matriks tujuh job Ubuntu: satu per skenario + kontrol dibagi tiga
kelompok (nomor modulo 3), tiap skenario & kontrol tetap di emulator sendiri, artefak per bagian. **Langkah CI baru wajib diberi `if:` bagian** —
dijaga `alat-uji/periksa_ci.py` (+ kontrol): langkah di bagian yang tidak ada di matriks = hijau palsu (tidak pernah jalan), tanpa `if:` = jalan di
semua bagian.

**Sidik jari owner — langkah 1 "cek sensor dulu" (owner 22 Nov 2026):** Android hanya tahu "jari ini terdaftar", bukan jari siapa, dan PIN layar
kunci tablet bukan pengaman (staf pasti dikasih PIN waktu layar terkunci). Keputusan: hanya jari owner yang didaftarkan, dan sidik jari owner di aplikasi
toko HANYA dibangun bila tablet bisa memasang **penanda jari baru** — kunci AES di AndroidKeyStore (alias `miqbal_penanda_jari`, wajib sidik jari KUAT
tiap pemakaian, `setInvalidatedByBiometricEnrollment`) yang hangus sendiri begitu ada jari baru didaftarkan. Plugin `Biometrik` (APK): + `kelas`,
`penandaPasang`, `penandaCek`, `penandaHapus`, `ujiKunci` (CryptoObject); pembungkus `sidikJariKelas`, `penandaPasang/Cek/Hapus`, `sidikJariKunci`,
`penandaTolak` (`inti/perangkat.js`); layar Perangkat (`uji-cetak`) berisi tombol & petunjuk uji owner (pasang → uji kunci → daftarkan satu jari lain
milik owner → cek wajib HANGUS → hapus). Belum ada fitur toko yang memakainya; Tahap A (masuk owner dengan jari, intip uang, jejak) menunggu hasil CPad.

**Sidik jari owner di tablet — Tahap A (owner 22 Nov 2026):** uji OrderPAD 3 (Android 14, APK 1.31): kelas sensor KUAT, uji kunci LULUS, penanda HANGUS
sesudah jari baru → dibangun. Logika `baru/js/layar/sidik-logika.js` (awalan `sj`); orang yang dibuka jari = orang pembuka Ringkas (`ringkasOrang`).
(1) **Masuk dengan jari** di "Siapa yang jaga?" (tombol SIDIK JARI di panel PIN orang itu; PIN tetap bisa) lewat `sidikJariKunci` (kunci penanda,
sidik jari kuat) — bukan `sidikJariUji`. (2) **Intip uang**: saat orang LAIN jaga, jari owner membuka Ringkas hari ini sementara (data uang ikut,
`intipAktif`), tertutup sendiri sesudah `aturanToko/peran.intipDetik` (15–600, bawaan 60; diatur owner di Orang di tablet) tidak disentuh, saat tirai /
pindah aplikasi / ganti orang. (3) **Jejak**: kiriman selama masuk lewat jari bertanda `lewat: 'sidik jari'` (jejak pencatat "[sidik jari]").
Dinyalakan / dimatikan DI TABLET oleh orang itu sesudah masuk PIN (Menu tablet › Sidik jari owner; nyala = pasang penanda + tempel jari, simpanan
perangkat `miqbal_sidik_owner_v1`). Penanda HANGUS (ada jari baru) / hilang = mati; hangus → pesan otomatis ke owner sekali begitu ada orang jaga.
Tahap B (owner menyetujui di tablet) belum. Alat uji `alat-uji/uji_sidik_tablet.py` (jsc + kontrol).

**Riwayat & batal — tahap 1 UANG (owner 22 Nov 2026):** owner sering salah catat → batal untuk semua catatan uang yang belum punya; owner saja
(tablet tidak). Menu › Toko ini › **Riwayat & batal** (`sistem: 'riwayat'`), logika `baru/js/layar/riwayat-uang-logika.js` (awalan `ru`, tanpa
DOM & tanpa menulis sendiri). Tab **Uang**: catatan uang per hari (geser hari) & per orang; **Batalkan** = alasan wajib (Salah catat / Tercatat dua
kali / Uji coba / ketik) + ketukan kedua; akibatnya tertulis sebelum tombol. Batal = catatan + pendampingnya (biaya admin pindah uang, ambilan amplop
`amk-`, pasangan pinjaman owner ↔ modal, pasangan saling lunas) disalin utuh ke `bukuHapus` (`jenisBatal: 'uang'`, `dokumen`, `efek`, `koreksi`) lalu
dihapus dari buku. Hari yang SUDAH ditutup (penutupan dengan jam ≥ jam catatan): `selisih`/`selisihLaci` digeser sebesar efek laci, `kasSeharusnya`
ikut, jejak `koreksiBatal` (pola batal nota `bnTutup`) — tanpa ini laba kena dua kali. Rekening / brankas / amplop di dalam titik kas: patokan titik
dibetulkan + `diubahPada` maju 1 ms (salinan perangkat lama tidak menang). Titipan tablet asal catatan → persetujuan `ditolak` + "Dibatalkan owner: …".
Ditolak: bulan terkunci, kasbon yang sisanya jadi minus, catatan buatan tutup hari (MDR, amankan, sisihan, setoran), saldo pembuka, pembayaran bersama
nota (→ Jual › Riwayat), bon pemasok/piutang non-bayar. Upah & tagihan bulanan: lihat "upah & tagihan bulanan" di bawah (23 Nov). Tab **Dibatalkan**: semua baris
`bukuHapus`; **Pulihkan** (hanya batal uang: catatan ditulis lagi dengan id sama, koreksi dibalik, ditolak bila id sama sudah ada lagi) dan **Hapus
permanen** (hanya baris arsip). Rules tetap (bukuHapus owner saja). Alat uji `alat-uji/uji_riwayat_uang.py` (jsc + statis + kontrol).

**Riwayat & batal — upah & tagihan bulanan (owner 23 Nov 2026, "Dua-duanya bisa"):** di tab **Uang** yang sama (`ru`). **Upah** = SATU pembayaran utuh:
`slipUpah` + baris gaji berkunci "Nama · tanggal" (`slip.kunci`) di `biayaBulanan` tiap bulan `slip.bulanan` + kasbon `caraBayar: 'Dipotong upah'` yang lahir
bersamanya (tidak ada kolom penghubung: dikenali dari tanggal, jam, nama, nominal = `slip.potong`; tampil sebagai pendamping, dibatalkan sendiri ditolak). Hanya
slip upah TERAKHIR tiap orang (`mulaiUpah` membaca `sampai` terbesar — slip lama dibatalkan selagi ada yang sesudahnya = hari itu tertutup tanpa uangnya); slip
bonus bebas; hari kerja (`absenKaryawan`) tidak disentuh → kembali "belum dibayar". **Tagihan** = satu pos (listrik / akses / keamanan / internet) satu bulan:
pos jadi 0, `tanggalBayarPos` / `dariPos` / `jamBayarPos` pos itu hilang; pos lain & gaji tetap. Dokumen bulan dipakai bersama → arsip `bukuHapus` `jenisBatal:
'uang'`, `bentuk: 'upah' | 'tagihan'`, `bagian` (baris gaji + `urutan` / pos + nominal, tanggal, tempat, jam); pulihkan menggabungkan bagian itu ke dokumen
SEKARANG (ditolak bila hari kerjanya / tagihannya sudah dibayar lagi). Pengaruh ke tempat uang = baris gerakan kas mesin (ber-id 0, label "… — biaya <Bulan
Tahun>", tempat dari `dariPos`); hari tertutup & titik kas dibetulkan seperti catatan uang lain. `susunBayarTagihan` kini menulis `jamBayarPos[pos]`; tagihan
lama tanpa jam dianggap dibayar sebelum tutup hari itu (kalimatnya ditulis). Gaji yang dibayar di sistem lama (tanpa slip) tidak lewat sini. Bulan terkunci &
tahun yang sudah ditutup buku (bulan biaya MAUPUN tanggal bayar) ditolak. Uji: `uji_riwayat_uang.py` (dokumen ditulis penulis asli `susunBayarUpah` /
`susunBonus` / `susunBayarTagihan`; asap cadangan lokal ikut membolak-balik `biayaBulanan` & `slipUpah`).

**Riwayat & batal — tahap 2 BARANG (owner 22 Nov 2026):** tab **Barang** di Menu › Toko ini › Riwayat & batal, logika `baru/js/layar/riwayat-barang-logika.js`
(awalan `rb`). Satu baris = satu KETUKAN: catatan satu kiriman bertanggal & bermenit sama dan bernomor Date.now()+acak berurutan (< 3 detik); anggota dicari
lewat kolom penghubung di dalam kiriman itu (`takarId`, `produksiId`, `bukaKarung`+`merkAsal`, `dariWadah`, `sisihWadah`, `bongkarWadah`, `dariId` karung bekas,
`kolam`). Keputusan owner: (1) isi ulang dibatalkan UTUH — karung yang dibuka balik ke tumpukan, tuang batal, karung bekas yang lahir ikut hilang; (2) sudah
dihitung sesudahnya (cocokkan, timbang tutup hari, bongkar, karung habis) → hitungan fisik PERTAMA sesudahnya per buku digeser (`selisih += pengaruh`,
`kgSistem −=`, nilai = selisih × modal saat hitungan, jejak `koreksiBatal` dengan angka `sebelum`/`sesudah`; pulihkan mengembalikan angka aslinya persis);
tanpa hitungan sesudahnya bukunya saja yang bergeser (boleh minus, disebut); (3) cocokkan dibatalkan PER BARANG (tumpukan, kemasan, kantong, wadah = penyesuaian
+ titik isi, karung terbuka = penyesuaian + catatan isi + karung bekasnya). Juga: sisih, tuang balik, bongkar, cek wadah, buka karung, karung habis /
dikembalikan / catat isi, samakan isi, pindah tempat (hanya yang terbaru; peta `tempatSimpan` kembali), pindah stok antarlokasi. Tampil tanpa tombol:
kedatangan, adukan, timbang tutup hari (tutup ulang), rework karantina, aktivasi wadah, pindah buku ganti nama / gabung / pisah, setelan (tahap 3), beli
kantong, karung bekas yang ikut catatan lain. Ditolak: bulan terkunci (termasuk hitungan sesudahnya), karung yang dibuka sudah jadi karung bekas di ketukan
lain (batalkan yang terbaru dulu). Batas: karung bekas hari yang sama yang DIHAPUS sebuah kiriman tidak kembali. Rules tetap. Arsip `bukuHapus`
`jenisBatal: 'barang'`, `jenis`, `dokumen`, `efek`, `koreksi.geser`. Alat uji `alat-uji/uji_riwayat_barang.py` (jsc memakai pencatat asli + render panel +
statis + asap cadangan lokal + kontrol).

**Riwayat setelan & harga — tahap 3 LIHAT SAJA (owner 22 Nov 2026):** tab **Setelan & harga** di Menu › Toko ini › Riwayat & batal (tanpa tombol batal;
setelan & harga dibetulkan di layarnya masing-masing). Sensus: dokumen setelan `aturanToko/*` DITIMPA tiap simpan — isi lamanya tidak pernah tersimpan (2 dari
21 punya `riwayat` sendiri); katalog harga punya riwayat lewat `hargaTerbit` (sejak 26 Sep). Mulai 22 Nov penulis owner (`firebase.js tulisBerkas`, sesudah
`beriAtribusiAkun`) memanggil `rsdSertakan` (`baru/js/data/riwayat-setelan.js`, murni): `aturanToko` & `hargaWadah` membawa `riwayatUbah` = entri
`{pada, tanggal, jam, oleh, perangkat, ubah: [{k, dari, ke}], baru?}` hanya bila ada kolom yang berubah (dua tingkat `induk.anak`; cap penulis, tanggal/jam
simpan, `riwayat*` tidak dihitung), paling banyak 30, riwayat lama SELALU dibawa dari salinan cache (penulis yang menyusun dokumen dari nol tidak
menghapusnya). Tidak disentuh: bukan owner, katalog harga (dibaca katalog HP kasir apa adanya), draf kerja katalog (`hargaDraf/hargaLabel/hargaSengaja`),
`kunciPeriode` (rules & jejak nilai lama sendiri). Tampilan `baru/js/layar/riwayat-setelan-logika.js` (awalan `rs`): terbitan katalog (lama → baru per
baris), harga wadah, setelan ber-riwayat, riwayat lama milik dokumen (nilai karung bekas, identitas, kunci bulan), setelan tanpa catatan = "terakhir disimpan —
isi sebelumnya tidak tercatat"; jam UTC digambar setempat; saring harga / setelan; dokumen sistem `hematHarian` tidak tampil. Alat uji
`alat-uji/uji_riwayat_setelan.py` (jsc + render panel + statis + asap cadangan lokal + kontrol).

**Sidik jari owner — Tahap B: PUTUSAN OWNER DI TABLET (owner 23 Nov 2026):** owner: satu tempel jari = SATU putusan; sandi akun owner diketik sekali di
tablet lalu disimpan TERKUNCI penanda jari; isi "lu yang pilih". Dipilih: titipan uang keluar, pesan & kabar barang masuk (dibaca), nego harga, bon lewat
batas, usul harga pelanggan — semuanya lewat `susunPutusPersetujuan` yang sama dengan HP/Mac (uang / setelan ikut di kiriman yang sama), dokumen permintaan
bercap `diputusDi: 'tablet · sidik jari owner'`; hitungan laci = TOLAK saja (minta hitung ulang); tutup hari di tablet TIDAK (akun tablet tidak membaca semua
koleksi uang, mis. kunci bulan). Plugin `Biometrik` (APK baru) + `rahasiaSimpan` / `rahasiaBuka`: AES-GCM dengan penanda yang sama (sidik jari KUAT lewat
CryptoObject tiap pakai, hangus bila ada jari baru); halaman menyimpan hanya `{data, iv, uid, dipasang}` di `miqbal_owner_tablet_v1`. Logika
`baru/js/layar/owner-tablet-logika.js` (awalan `ow`), jembatan `app.js ownerTablet` (nyalakan: sandi diperiksa ke server lalu dikunci jari; kunci dipasang ulang
= Tahap A ditandai mati dulu; putus: periksa → jari → dihitung ulang → kirim → sandi dibuang), kartu "Putusan owner" di Menu tablet (sandi = kolom password,
bukan isian/draf). Penulis `firebase.js tulisSebagaiOwner`: app Firebase kedua `ownerTablet`, auth `inMemoryPersistence`, cache memori (impor SDK dinamis —
SDK palsu uji peramban tidak berubah), offline ditolak, `jagaKunci`, pencatat setelan, jejak bertanda `lewat`, `await commit`, `signOut` di finally. Rules
tetap. Alat uji `alat-uji/uji_owner_tablet.py` (jsc + render kartu + statis + kontrol); kontrak plugin di `uji_perangkat_sunmi.py`.

**Sidik jari owner — setelan layar Perangkat dikunci jari (owner 23 Nov 2026, "lu yang pilih"):** layar Perangkat (`/baru/uji-cetak.html`) tidak masuk akun,
jadi siapa pun yang memegang tablet bisa mengubah jalur/alamat printer, lampu, mode kertas, dan — paling berbahaya — **menghapus penanda jari** (Tahap A/B mati
tanpa kabar). Begitu sidik jari owner menyala di tablet itu (`perangkat.js setelanTerkunciJari`: simpanan Tahap A belum hangus, atau sandi Tahap B tersimpan —
nama simpanan = `SJ_KUNCI` & `OW_KUNCI`, dijaga uji), lima tombol yang MENGUBAH (Simpan setelan, Simpan lampu, Pindah mode, Pasang penanda, Hapus penanda)
minta tempel jari owner lewat penanda (`sidikJariKunci`, kunci kuat). Periksa printer, cetak contoh, uji ukuran, label contoh, baca mode, uji sidik tetap
bebas. Penanda hangus / tidak ada (`penandaTakTerpakai`) = tidak ada yang bisa memeriksa → dibuka tanpa jari dengan catatan keras (owner dikabari soal hangus
oleh aplikasi toko), supaya owner tidak terkunci sendiri. Halaman saja, tanpa APK & rules.

## QR satu pintu — QR struk berguna untuk pembeli, scan surat jalan, keadaan nota saat di-scan (owner 26 Nov 2026, cabang `worktree-qr-satu-pintu`)

Owner 26 Nov 2026 memilih satu paket (A + B + C). Halaman saja — tanpa APK, tanpa rules baru, tanpa koleksi baru.

- **C · QR struk = chat WhatsApp toko.** Setelan struk punya isian baru **Nomor WhatsApp toko** (`aturanToko/struk` › `kop.wa`, disimpan dalam bentuk wa.me
  `62…` oleh `tkWaNomor`; salah ketik DITOLAK dengan kalimat; kosong = QR lama). Ada nomornya → `tkQrStruk` mengisi QR dengan tautan
  `https://wa.me/<nomor>?text=Halo, nota No. <6 angka> (<tanggal>)` dan kunci nota DI BELAKANG `#` (`#t:<trxId>` / `#g:` / `#i:`). Pembeli scan pakai kamera
  HP → WhatsApp toko terbuka berisi nomor notanya (bagian `#` tidak ikut terkirim). Tablet men-scan QR yang SAMA → `tkUraiPindai` membaca kunci di belakang
  `#` → notanya terbuka seperti dulu. Tautan maksimal 106 huruf (`TK_QR_WA_MAKS` = batas `inti/qr.js` versi 6): kepanjangan → pesan dipendekkan, tetap
  kepanjangan → QR kunci nota lama. Struk lama yang sudah tercetak (`MIQ:N:…`) tetap terbaca. Tautan WA lain / tautan apa pun tanpa kunci toko = kode biasa.
- **A · scan lembar surat jalan.** Cetak surat jalan (`antar-panel.js` › `cetakSJ`) kini ber-QR per lembar bila setelan printer perangkat menyertakan QR:
  **LEMBAR TOKO** = `MIQ:J:<id surat jalan>` (+ baris "Atau scan QR ini di tablet."), **LEMBAR PEMBELI** = WhatsApp toko berpesan nomor surat jalan
  (`#j:<id>` di belakangnya) bila nomor WA diisi, selain itu tanpa QR (`tkQrSJ`). Lembar toko yang dibawa pulang di-scan di Jual (`pindaiSJ`): masih di
  jalan → **tanda terima** terbuka (sama dengan tombol "diterima →": hak akun, uang bayar di tempat terisi sisa tagihnya, foto lembar tetap wajib); sudah
  diterima tapi uang bayar di tempat belum pulang → daftar Antar + isian **setor**; selain itu daftar Antar tersaring ke surat jalan itu + kabar keadaannya.
  Lembar berisi isian yang sedang dikerjakan tidak ditimpa.
- **B · keadaan nota saat struk di-scan.** Struk yang dibuka DARI SCAN (`bukaStruk({ …, scan: true })` → `strukScan`) menampilkan pita `pita-scan`
  (`pindai-logika.js` › `spKeadaanNota`, angka dari penyusun yang sudah ada — tidak ada angka baru): NOTA ASLI & berlaku / SUDAH DIBATALKAN / SUDAH DIKOREKSI,
  NOTA ASLI · sebagian (JLC-1: sebagian baris dibatalkan / dikoreksi — total, bon, retur & titipan dari baris yang masih berlaku, sama dengan Riwayat; struknya
  menjumlah baris hidup saja + "(N baris sudah … — tidak dihitung)"; bila uang diterima − kembali ≠ TOTAL tercetak "Total saat beli" = baris yang lahir saat beli
  (tanpa `koreksiDari`) supaya struknya tetap menutup, `notaDariBaris` › `barisHidup` / `totalAsli` / `totalSaatBeli` / `sebagian`), tanggal + umur + nama, total menurut data ("kalau angka di kertas beda, yang benar angka ini"), retur yang sudah terjadi (`notaAsalId`), lunas saat beli /
  sisa bon nota ini (`pnNota`, menutup ke mesin) + lewat jatuh tempo / sisa faktur (`fkNota`), surat jalan + uang bayar di tempat yang belum pulang. Awas
  (merah) = tidak berlaku, lewat jatuh tempo, atau uang bayar di tempat belum pulang. Tombol **Bayar bon / Bayar faktur ›** (hak `terimaBon` diperiksa dulu)
  → Pelanggan › Bon orang itu dengan lembar bayar terbuka (`pelanggan.buka('bon', orang, null, { bayar })`): faktur nota itu terpilih + nominal = sisa
  faktur; bon eceran: nominal = sisa nota HANYA bila nota itu yang tertua (bayar bon menutup yang tertua dulu), selain itu kosong + kalimat sebabnya;
  catatan "Scan struk nota No. …". Pencatatan tetap tombol bayar di Pelanggan (`susunBayarBon`) — pita & tombol tidak menulis apa pun.
- **Ketikan scanner nyasar** (cacat lama 21 Nov: teks QR masuk ke kotak cari Riwayat → "0 nota"): `app.js` memotret isi kotak isian di awal tiap rentetan
  ketikan (`beforeinput`); sesudah layar Jual memakai hasil scan, kotak yang isinya hanya bertambah potongan awal kode itu dikembalikan ke potretnya
  (begitu ketikan berhenti). Ketikan orang di kotak lain / di sela-selanya tidak disentuh. Belum terbukti di CPad (pemicunya hanya ada di perangkat).
- Uji: `uji_tanda_kenal.py` (isi QR, pengurai, sambungan Jual/app/antar/setelan; kontrol), `uji_pindai_struk.py` (keadaan nota, bon/faktur/surat jalan,
  setelan WA; kontrol). `bundel_baru.lengkapi` kini ikut membawa `tanda-kenal-logika.js` bila `struk-logika.js` / `pindai-logika.js` ada.
- **Belum terbukti:** QR 41 modul @ 3 titik (±15 mm) terbaca kamera HP dari kertas termal, ketikan scanner benar-benar dibuang di CPad.
  **Terbukti owner 26 Nov:** tautan WA dari QR dibuka kamera HP → WhatsApp toko (bagian `#` tidak mengganggu).

## Paket QR kedua — retur sekali scan, ulangi belanja, cap langganan (owner 26 Nov 2026, cabang `fitur/qr-paket-2` di atas `fitur/qr-satu-pintu`)

- **Retur sekali scan** (karung & kemasan): pita scan (`spKeadaanNota` › `barisRetur`, dihitung `rwNotaLengkap` yang sama dengan Riwayat) punya tombol
  **Retur <barang> ›** tiap baris yang bisa diretur → lembar retur baris itu (`tunjukNota`); yang tidak bisa disebut sebabnya. Nota tidak berlaku = tanpa retur.
  Scan tetap membuka lembar struk dulu (scan yang sama dipakai bayar bon & cetak ulang) — retur = satu ketukan.
- **Ulangi belanja** (QR struk tetap chat umum — keputusan owner): lembar struk punya **Ulangi belanja ini · harga hari ini** → `ulangiBarisNota` (inti
  `ulangiPembelian` 23 Sep yang dipecah: nota mana pun, lewat `masukkan()` + batas baris akun `SB()`, yang tidak ada / melampaui stok dilewati & disebut).
  Pembeli nota dipasang dulu (`gantiPelanggan`, harga tingkat ikut); keranjang berisi belanja orang lain ditolak berkabar; nota tidak berlaku tidak diulang.
- **Cap langganan** (`cap-logika.js`; owner: "adakan aja dulu", hadiah belum diputuskan): tiap NOTA atas nama pelanggan sejak tanggal mulai = 1 cap (tanpa
  scan); tiap `penuh` cap = 1 hadiah. Setelan di Pelanggan › Atur › **Cap langganan** (`aturanToko/pelanggan` › `cap { mulai, minRp, penuh, hadiah }`, dokumen
  yang sudah dibaca tablet; `susunAturCap` menulis dokumen UTUH, `susunAturPelanggan` membawa `cap` supaya tidak terhapus). Bawaan = **belum dimulai** (tidak
  tampil di mana pun) sampai owner mengetuk "Mulai cap hari ini". Hadiah diberikan lewat Potongan / bonus seperti biasa; di Jual › Bayar tombol **Tandai: hadiah
  cap diberikan** (hanya bila ada hadiah tersedia) → `s.capTukar` → baris nota bernama membawa `capDitukar: 1` (staf boleh menulis kolom tambahan di penjualan,
  rules tidak berubah; mesin uang tidak membacanya). `capHitung` = cap per nota (dibatalkan / sebelum mulai / di bawah minimal tidak), tersedia = penuh − ditandai.
  Tampil: lembar Bayar (`capTeksBayar`, "nota ini jadi 3/10" / CAP PENUH), struk (baris catatan saat struk disusun), kartu pelanggan. Batas: cap dihitung dari
  nota buku berjalan — sesudah tutup buku mulai dari nol (disebut di setelan).
- Uji: `uji_pindai_struk.py` (+ retur), `uji_jual_baru.py` (+ ulangiBarisNota), `uji_tanda_kenal.py` (sambungan), `uji_cap_langganan.py` (baru), `peta_akses.py`
  (jalur ulangi lewat SB()). `bundel_baru.lengkapi` membawa `cap-logika.js` bila `struk-logika.js` ada; `uji_faktur.MODUL` membawa tanda-kenal & cap-logika.

### Karcis ambil nanti & cek bon dari HP — rules v23 (owner 26 Nov 2026: "bangun bareng")

**Rules v23 WAJIB terbit di Console SEBELUM merge** (`docs/uji-rules-v23.md`, Wajib ★C1–★C4; `periksa_rules` ★C1–★C24 + kontrol; emulator V23).

- **Karcis ambil nanti** (`ambil-logika.js`, koleksi `ambilBarang`; keputusan owner: stok berkurang saat bayar + daftar titipan, boleh sebagian): Jual › Bayar
  saklar **Barang diambil nanti** (hanya bila keranjang punya karung / kemasan; diantar ≠ dititip) → `susunNotaDokumen` menulis nota seperti biasa + SATU catatan
  `titip` di kiriman yang SAMA (`abIsiTitip`: tiap baris karung/kemasan = id baris, nama, jumlah, satuan — disalin, jadi tetap terbaca sesudah nota diarsip tutup
  buku; `ambilBarang` TIDAK diarsip `tbDaftarKoleksi`). Struk = karcisnya (`abBarisStruk`: "DITITIP DI TOKO — ambil dengan struk ini"). Scan struk → pita
  "DITITIP — belum diambil …" + **Serahkan barang titipan ›** → lembar `ambil` (jumlah per baris, boleh sebagian; melebihi sisa / pecahan kemasan / ⅓ karung
  ditolak) → catatan `ambil`. Jual › **Titipan · N** = daftar (tertua dulu). Nota yang DIBATALKAN → titipannya gugur (`abNotaBatal`); nota yang sudah diarsip →
  tetap. Stok › Cocokkan menyebut barang titipan ("JANGAN ikut dihitung"). Tidak ada rupiah; mesin beku tidak membaca koleksi ini.
- **Cek bon dari HP** (`bon-publik-logika.js`, koleksi `bonPublik`, halaman `baru/bon.html` + `js/bon-halaman.js`): owner di Pelanggan › Bon › orang → **Buat tautan
  cek bon** (kode acak 22 huruf, `crypto.getRandomValues`, byte ≥ 248 dibuang) → **Kirim lewat WhatsApp** / **Cabut tautan** (dua ketukan; hapus dokumen = tautan
  mati). Isi dokumen = ringkasan `bpRingkas` (semuaBon & pnNota: nama, sisa, nota belum lunas, jatuh tempo) + `diperbarui`. HP/Mac OWNER menulis ulang ringkasan
  yang berubah (`app.js` › `sinkronCekBon`, 8 dtk sesudah data berubah, hanya bila SEMUA koleksi terbaca & bukan simulasi). Penulis pusat menulis `bonPublik` APA
  ADANYA — tanpa nama / uid / perangkat / lokasi penulis (dokumennya dibaca tanpa login). Halaman: kode di `#k=` (tidak terkirim ke server Pages), satu GET REST
  tanpa kredensial, CSP `connect-src` hanya Firestore, tanpa penyimpanan / tautan keluar, `noindex` + `no-referrer`. Batas: tablet tidak menulis ringkasan (owner
  saja) → bon yang dicatat di tablet baru masuk sesudah HP/Mac owner terbuka; jamnya tampil di halaman.
- Uji: `uji_ambil_bon.py` (30 + statis + kontrol), `periksa_rules.py` (v23), `uji_rules_emulator.py` (V23, akun tamu tanpa token). `bundel_baru.lengkapi` membawa
  `ambil-logika.js` bila jual / struk / pindai ada.

## Gladi ulang tutup buku 2026 atas cadangan 23 Nov — fitur November × tahun yang ditutup (23 Nov 2026, cabang `perbaikan/tutup-buku-fitur-nov`)

Gladi ulang semua alat tutup buku atas cadangan toko 23 Nov (lokal, `_privat/`): ritual lulus (14 baris sama, kartu pemeriksaan 27/27, Batalkan persis). Yang
ketahuan dari fitur sesudah gladi Oktober, dibetulkan atas keputusan owner 23 Nov (K-A, K-B, K-C — semua saran diambil):
- **K-B · Riwayat & batal tidak menyentuh tahun yang sudah ditutup buku.** `pindahUang`, `wadahLiteran`, `pindahTempat` (juga `slipUpah`) TIDAK ikut diarsip
  (`tbDaftarKoleksi`), jadi sesudah ritual catatan 2026-nya masih tampil bertombol Batalkan: membatalkan pindah uang 2026 menulis ulang patokan kas 31 Des
  (kas pembuka 2027), barang membatalkan sisa kelompok yang pasangannya sudah di arsip (kabar bohong), dan salinan 2026 di
  tab Dibatalkan bisa dipulihkan ke tahun yang sudah ditutup (catatan susulan; cocokkan mengubah stok tahun baru). Satu penjaga `toko.js tolakBukuDitutup(dok,
  apa)` (era = `tahunDitutup`) dipakai berdampingan dengan `tolakKunci` di `ruBaris`/`ruPeriksa` (anggota + koreksi tutup hari / titik kas)/`ruSusunPulih`/
  `ruDibatalkan` dan `rbBaris`/`rbPeriksa`/`rbSusunPulih`: baris tanpa tombol, kalimat "Tahun 2026 sudah ditutup buku — …; betulkan dengan catatan hari ini".
- **K-A · uang muka pesanan tidak menyeberang tahun.** Uang muka = `piutangMutasi` bayar ber-`untukPesanan` (diarsip), pesanannya belum tuntas (tidak diarsip)
  → nota Januari tidak terpotong, pemesan ditagih dua kali; g6 menahan dengan saran salah ("kembalikan uangnya"). Kini butir **g8** "Tidak ada pesanan
  ber-uang muka yang belum jadi nota" (`bkUangMukaTerbuka`, pembayaran ≤ 31 Des, pengembalian minus ikut dijumlah) dan jalan g6 untuk nama itu menunjuk
  Jual › Pesanan. Dibawa menyeberang otomatis = tidak (keputusan owner: jadikan nota / batalkan sebelum ritual).
- **K-C · titipan uang tablet bertanggal tahun itu yang menunggu** (`persetujuan` `uangKeluar`, `bkTitipanMenunggu`) = butir **g9**; disetujui sesudah ritual =
  uang keluar bertanggal tahun lama. g8 & g9 juga di pintu masuk `susunKunci` (seperti g1/g6/g7), `bisaLewati: false`.
- **Arus kas berkop lintas tahun:** sebelum ritual kas awal akhir bulan yang tidak terhitung titik kas (titik lebih muda) jatuh ke hitungan fisik tutup hari
  akhir bulan itu (`lpKasPadaLintas` → `lpKasAkhirBulan`) — sumber yang sama dengan potret sesudah ritual. Dulu sebelum "belum bisa dihitung", sesudah Rp….
- Kotak pasir `uji_uang_baru` (titipan contoh 19 Sep menunggu) kini menahan tutup buku lewat g9 — alat tutup buku memutusnya dulu (`uji_tutup_buku_bertahap`,
  `uji_tutup_buku_2027` kotak(), `uji_uang_baru` K6 memeriksa g9 berbunyi lalu memutusnya).

Alat uji: `uji_riwayat_uang.py` (+5 skenario, +5 kontrol), `uji_riwayat_barang.py` (+2, +3), `uji_tutup_buku_bertahap.py` S-A10 (+5, +6 kontrol),
`uji_potret_tahun.py` P2b (+1, +1 kontrol), `uji_uang_baru.py` (+1). Asap cadangan toko 23 Nov: bertahap, potret, pemeriksaan sesudah, belanja lulus; sesudah
ritual 0 catatan 2026 bertombol Batalkan (dulu 47 uang + 973 barang). Laporan gladi untuk owner: di luar repo (catatan sesi).

## Paket brief berikut — Transfer, stop bon, grosir/ecer, saran harga grosir, ganti pembeli (24 Nov 2026, cabang `paket/brief-berikut`)
Keputusan owner 24 Nov 2026 (memori `paket-brief-berikut-keputusan-24-nov`, semua "Recommended"; empat butir dari sensus brief 9 Okt + satu susulan owner).
Rules Firestore TIDAK berubah: semua setelan baru menumpang dokumen yang sudah terbaca tablet (`aturanToko/pelanggan`, `aturanToko/hargaTingkat`).

- **Stop bon** (`faktur-logika.js` `fkStopBonHari` / `fkStopBon` / `fkStopBonTeks`, `jual-logika.js` `stopBon` di ujung `kunciKr1`): bon tertua orang itu
  yang belum lunas lewat **N hari** → nota bon & bayar kurang baru ditahan lewat gerbang kredit B2 yang sama (staf minta persetujuan owner, owner meloloskan
  dengan dua ketukan; papan owner menyebut tanggal bon tertua, umurnya, batas dan sisa bon). N diatur owner di **Pelanggan › Atur** (`stopBonHari`,
  bawaan 30, 0 = mati, 0–365). Umur dihitung dari hari ini setempat (`hariIniIso`), bukan dari `umurHari` mesin. Kasir darurat tidak ditahan.
- **Ganti pembeli satu nota** (`ganti-pembeli-logika.js`, awalan `gp`; Jual › Riwayat › nota › "Ganti pembeli", owner saja, alasan wajib, ketukan kedua):
  semua baris nota itu pindah nama (`namaSebelum`, `gantiPembeliPada`, `gantiPembeliAlasan` dicatat), bon dan pelunasan saat beli ikut pindah. Ditolak bila
  nota batal/dirinci, bulan terkunci / tahun ditutup, sudah diretur atau hasil tukar retur, terikat pesanan atau surat jalan, nota bon tanpa nama baru,
  atau bon lamanya sudah dibayar terpisah. Nama persis sama ditolak; beda huruf besar-kecil saja boleh (membetulkan ejaan). Hapus nama pelanggan sudah ada
  di kartu pelanggan (tidak dibangun ulang).
- **Grosir vs ecer per jenis barang** (`grosir-ecer-logika.js`, awalan `ge`): karung utuh = "Grosir (karung utuh)"; literan, kemasan, repack = "Ecer
  (literan · kemasan · repack)"; ongkir antar dipisah dari `hargaTotal` (bukan jualan beras). Tampil di Laporan › Harian (`data-k="jenis-hari"`), teks WA
  rekap harian & tutup hari ("Penjualan per jenis:"), dan popover omzet Dasbor. Arsip lama tanpa baris tidak dihitung ulang (`jenis: null`).
  B5: baris "Eceran" di Laporan › Per pelanggan diganti nama **"Pembeli umum"** (isi dan rumusnya tetap, cuma namanya).
- **Saran harga grosir per jumlah karung** (`harga-tingkat-logika.js` `htGrosir`, `grosir` di `aturanToko/hargaTingkat`; Pelanggan › Harga grosir, owner
  saja): jenjang per merek+berat `{ min karung 2–1000, harga per karung }`, paling banyak 5, jenjang lebih tinggi tidak boleh lebih mahal, daftar kosong =
  hapus. Baris karung yang jumlahnya mencapai jenjang menawarkan "pakai harga grosir · hemat Rp…" **hanya bila lebih murah** dari harga pembeli itu
  (tingkat / harga khusus / eceran) — tidak ditumpuk; nego tetap di atasnya. Nota mencatat `hargaSumber: 'grosir'`, `grosirMin`, `tingkatHarga`
  ("grosir ≥ N karung"), dan potongannya ikut "dilepas dari harga eceran" di Laporan › Per pelanggan.
- **Transfer = cara bayar keempat** (mesin dibuka atas izin owner 9 Okt, **dibekukan ulang** `beku2.py --catat`): tombol Transfer di dua lembar bayar Jual
  (HP/Mac & tablet) dan di bayar bon pelanggan ("Transfer → rekening"). Uang tidak diketik, angka persis (pembulatan Rp500 hanya tunai); sisa pesanan ber-DP
  bisa dilunasi lewat Transfer (pelunasan saat beli ber-`caraBayar: 'Transfer'`). Mesin: `kantongBayar` menaruh Transfer di **rekening** seperti QRIS
  (tanpa MDR), `hitungArusKasInti` memisah "Penjualan transfer" (`pos.transfer`) dari tunai, `daftarGerakanKas` berlabel " · Transfer", `bakuCaraBayar`
  kenal "Transfer". Tutup hari: transfer bukan uang laci, omzet ikut, tanpa MDR; baris **"Transfer masuk rekening · cocokkan dengan mutasi bluBCA"**
  (jual + bayar bon hari itu). Laporan › Harian, teks WA, Dasbor dan saring Jual › Riwayat memisah Tunai · QRIS · Transfer · Bon. Kasir darurat tetap
  Tunai / QRIS / Bon.

Alat uji: `uji_faktur.py` E2 stop bon + H Transfer (85, kontrol berbunyi), `uji_jual_baru.py` GP ganti pembeli (463, +8 kontrol), `uji_laba_pelanggan.py`
F grosir/ecer (36, +8 kontrol), `uji_harga_tingkat.py` J saran grosir (81, 31 kontrol), `uji_uang_baru.py` TF Transfer (184, +6 kontrol),
`uji_pesanan.py` DP lewat Transfer (66, +1 kontrol). Dua kontrol lama `uji_uang_baru` dan satu `uji_pesanan` ikut teks baru (tidak basi).

## Paket tampilan tablet — push tablet, lonceng, Kemasan per nama, dock lipat + layar penuh (23 Nov 2026, cabang `paket/tablet-tampilan`)
Keputusan owner 23 Nov 2026 (memori `tablet-tampilan-keputusan`): push tablet = **push penuh lewat Google**, ikon = **lonceng + balas langsung**, Kemasan
per nama = **semua perangkat**, dock = **lipat + layar penuh**. Mesin uang beku TIDAK disentuh.

- **Jual › Kemasan per nama** (`jual-logika.js` `kelompokKemasanNama`, `jual.js` `satuKemasan`, `jual.css` `.kartu-kemasan`): satu kartu per nama kemasan,
  tombol ukuran (5/10/20/25 kg) berisi harga (termasuk harga bertingkat pembeli) & sisa, ukuran habis tetap tampak; ketukan tombol = ketukan chip lama.
  Kartu termurah per kg (harga eceran) dulu, ukuran kecil → besar; kartu masuk bergiliran, tombol ukuran menyusul, terpilih bercahaya emas.
- **Dock lipat** (`index.html` `.nav-lipat` + `#dockBuka`, `kerangka.css` `body.dock-lipat`, `app.js` `dockLipat`, localStorage `miqbal_dock_lipat_v1`):
  pegangan kecil di atas menu bawah → menu turun mengecil jadi tombol bulat (HP kanan, tablet kiri); ruang dipakai keranjang, lembar, rak. Tablet
  (720–1099 px): kolom keranjang mulai dari ATAS layar (dulu di bawah judul → BAYAR tertutup dock sebelum digulir).
- **Layar penuh Android** (APK baru: `MainActivity.terapkanLayarPenuh`, `PerangkatPlugin.layarPenuh`, `perangkat.js` `setelLayarPenuh` / `layarPenuhAda`;
  saklar di Menu akun tablet & Menu › Toko ini › Perangkat & antrean): bilah status & navigasi disembunyikan, geser dari tepi = muncul sebentar; diterapkan lagi saat aplikasi
  kembali ke depan / fokus kembali.
- **Lonceng kabar & pesan** (`lonceng.js`, `kabar-baru-logika.js` `kbLonceng` / `kbTandai` / `kbBacaLihat` / `kbTulisLihat`, kepala 8 layar, `#lembarLonceng`):
  owner = permintaan yang menunggu (pesan & kabar barang masuk ditandai dibaca + dibalas langsung lewat `tpSusunPutus`, pintu yang sama dengan Uang);
  akun tablet = permintaannya + jawaban owner. Angka = belum dibuka di perangkat ini (peta per akun, localStorage `miqbal_lonceng_v1`); goyang saat kabar baru.
- **Push aplikasi tablet** (`notif-tablet.js`, `firebase.js` `simpanTokenTablet` / `hapusTokenTablet`, plugin resmi `@capacitor/push-notifications`,
  rules **v17** blok `notifPerangkat`, fungsi server **`kabarTablet`** + `functions/pesan.js` `pesanPutus` / `kirimanTablet`): token atas nama akun yang
  masuk di tablet; jawaban owner atas permintaan akun itu dikirim sebagai notifikasi Android saluran "Kabar toko". APK butuh rahasia repo
  `GOOGLE_SERVICES_JSON` (`apk/pasang.py` `pasang_firebase`). Langkah owner: `docs/notifikasi-tablet.md`; rules: `docs/uji-rules-v17.md`.

Alat uji: `uji_tablet_tampilan.py` (82, kontrol 22/22), `uji_jual_baru.py` N kemasan per nama (463, 3 kontrol baru), `periksa_rules.py` v17 (model 15 kasus
★Z + 8 kontrol), `uji_rules_emulator.py` bagian V17 (5 kontrol), `uji_titipan.py` (fungsi server kini dua: hanya membuang token mati).

## Pesan owner ke tablet (23 Nov 2026, cabang `paket/pesan-owner-tablet`)
Owner: "gimana gua kirim pesan lewat mac/HP ke tablet?" → "Ya, bangun". Dulu owner hanya bisa MEMBALAS pesan tablet.
- `kabar-baru-logika.js` `kbSusunPesanOwner` (awalan kb): satu dokumen `persetujuan` `{ tindakan: 'pesanOwner', status: 'terkirim', untuk: 'tablet', teks ≤ 500 }`.
  Status `terkirim` (bukan `menunggu`) → tidak masuk lonceng/daftar menunggu owner, `pesanNotif` (push HP owner) menolaknya, `ssPersetujuan` menyaringnya.
  `kbSidik`/`kbBanding`: tablet berbunyi "Pesan dari owner"; `kbLonceng`: tablet = kabar baru (semua akun bukan-owner), owner = tiga pesan `terkirim`.
- `lonceng.js` `lcKirim`: kotak "Kirim pesan ke tablet" di lembar lonceng owner (owner saja), lewat `tulisDokumen`.
- `functions/index.js` **`kabarDariOwner`** (onDocumentCreated persetujuan) + `pesan.js` `pesanDariOwner`: push ke token `notifPerangkat` (semua, atau satu akun
  bila `untukUid`). Rules tetap v17. Pasang ulang fungsi di Cloud Shell sesudah merge. ARS-8 (4 Des 2026): `kabarDariOwner` & `kabarTablet` hanya mengirim
  ke token akun tablet yang MASIH AKTIF (`uidAktif` = aksesAkun `aktif == true`, `pesan.js` `saringPenerima`) — akun yang dinonaktifkan (tablet hilang) tidak dikirimi.
Alat uji: `uji_tablet_tampilan.py` (96, kontrol 32/32), `uji_titipan.py` (fungsi server: tiga pemicu, hanya membuang token mati).

## Obrolan di lonceng, logo M, kartu wadah ringkas (23 Nov 2026, cabang `paket/obrolan-logo-wadah`)
Owner: (1) "hapus catatan takar % di kartu wadah literan" → "Hapus semua, tapi catatan terakhir takar, jam, oleh tetap ada"; (2) "notifikasi & kabar … bisa
balas pesan … seperti WhatsApp" → **Obrolan di lonceng**; (3) "ikon logo aplikasi gak rapi di tablet … ganti logo" → **"logo M aja gak perlu IQ"**.
- **Kartu wadah (Jual › Literan)**: hanya "takar terakhir HH:MM · oleh" (`wbKomposisiTurunan().terakhir`); komposisi % / banding merek & baris selisih wadah
  dibuang dari kartu (rinciannya tetap di Stok › Wadah literan). `uji_cache_chip_literan.py`: oracle baru + kontrol "komposisi kembali tampil".
- **Obrolan** (`kabar-baru-logika.js` `kbLonceng(akun, daftar, dilihat, hariIni)` → `obrolan` / `nObrolan` / `belumDibaca` / `lihatObrolan`; `kbTandai(isi, bagian)`):
  satu utas dari dokumen `persetujuan` yang sudah ada — `pesan` (tablet → owner; ✓ menunggu, ✓✓ dibaca), `pesanOwner` (owner → tablet), balasan lama = gelembung
  owner. Owner: semua pesan tablet, belum dibaca = status `menunggu` (server). Tablet: pesan akun ini + semua pesan owner, belum dibaca = peta perangkat.
  Tab Kabar = permintaan selain pesan. `lonceng.js`: tab Obrolan | Kabar, gelembung beranimasi, label hari, kotak ketik (owner `kbSusunPesanOwner`, tablet
  `tpSusunPesan`), owner membuka Obrolan = `lcBacaSemua` (tpSusunPutus dibaca tanpa balasan, satu kiriman, tiap id sekali per pembukaan).
  `kbBanding` & `functions/pesan.js` `pesanPutus`: dibaca TANPA balasan = diam (tanpa pita / push) → **pasang ulang fungsi di Cloud Shell sesudah merge**.
  Pesan owner kini mempertahankan baris baru. Rules tetap v17.
- **Logo M**: `apk/ikon_m.py` (perender Python murni, tanpa Pillow) membuat `icon-sistem.svg`, PNG 512/192/180/32, dan `apk/ikon-depan-432.png` (latar depan
  ikon adaptif transparan). `apk/pasang.py` `pasang_ikon`: latar depan = simbol transparan, latar belakang `LATAR_IKON` #101314, ikon bulat dipotong lingkaran,
  layar pembuka hitam malam. APK baru dibangun otomatis sesudah merge (berkas `apk/` berubah). Monogram "IQ" di dalam aplikasi (gerbang G4) tidak diubah.
Alat uji: `uji_tablet_tampilan.py` (116, kontrol 45/45: obrolan, push diam, logo = hasil ikon_m.py, latar depan transparan), `uji_cache_chip_literan.py` (16, kontrol 10/10).

## Paket KPI laba — 15 butir margin, harga, angka harian, beli & gudang (owner 24 Nov 2026, cabang `claude/paket-kpi-laba-2cd8ea`; rules v19)
Paket brief terakhir sebelum sistem dibekukan 15 Des 2026. ATURAN: tiap angka baru memanggil fungsi sumber yang sudah ada (satu angka satu sumber, sumbernya
disebut di layar); mesin uang (`baru/js/mesin/*`, laba bersih, arus kas) TIDAK disentuh. Komposisi di `baru/js/layar/kpi-laba-logika.js` (awalan `kl`, tanpa DOM).
Setelan owner = satu dokumen `aturanToko/kpiLaba` (target harian, kas minimum, target margin per jenis; kolom yang tidak dikirim tidak tertimpa) + batas HPP di
`aturanToko/catatStok.hppMaksPerKg` (dokumen yang sudah dibaca tablet, ditulis UTUH — saklar FIFO & ambang mutu ikut disalin).

| Butir | Sumber angka | Layar |
|---|---|---|
| 1 margin laba kotor % per bulan & per jenis | `laporan-logika.js` `jenisBulan` / `lpJenisRentang` (baris mesin laba; retur ikut jenis NOTA ASAL; ongkir → "lain"; penjaga: Σ jenis = laba kotor, omzet ber-HPP, omzet tanpa modal, jumlah baris) | Laporan › Laba › kartu Margin & mark-up · Dasbor |
| 2 margin laba usaha % | `keManaLabaKotor`: laba kotor − biaya toko − biaya karyawan − potongan QRIS + susut; **identitas dijaga**: laba usaha − hapus buku ± lebih/kurang kas = laba bersih mesin | sama |
| 3 margin laba bersih % + "sesudah perkiraan PPh final" | laba bersih mesin; `pjPerkiraanBulan` − uang keluar toko bertulis pajak/PPh bulan itu (sudah di biaya → tidak terpotong dua kali); pajak yang jelas bukan PPh (PBB, pajak rumah/tanah, kendaraan, reklame, restoran/hotel — `KL_BUKAN_PPH`, kecuali bertulis "PPh") tidak dihitung, dan keduanya disebut di baris PPh & kartu PPh (T3, perburuan bug 2 Des) | sama |
| 4 saran harga & mark-up | `klSaranBaris`: modal satuan katalog (`hgSemua`) ÷ (1 − target), dibulatkan ke atas seperti usul; target per jenis = owner atau BAWAAN margin terwujud 3 bulan (`klTargetMargin` = `lpJenisRentang`); hanya saran | Harga › Katalog (lembar ubah + kartu Target margin) |
| 5 pembanding BPS 9,84 % / 11,35 % (2016, termasuk angkut) | konstanta `KL_BPS` + sumber; grosir = karung utuh, ecer = kemasan · literan · repack | Laporan, Harga, Dasbor |
| 6 GMROI per merek | `merekBulan` ÷ `stok-logika.js` `umNilaiRata` (sisa akhir hari × modal per kg buku, buku per tanggal = Umur & putaran) | Laporan › Laba › kartu GMROI |
| 7 siklus uang (hari) | `umRingkas` (periode ÷ perputaran) + `tertagihBon` − `bpHariBayar`; bagian yang belum ada disebut | Dasbor |
| 8 omzet hari ini vs target | `rekapHari` vs target owner / bawaan `titikImpas.omzetImpasHari`; lampu hijau tercapai · kuning sesuai laju jam toko (`JAM_BUKA`–`JAM_TUTUP` Ringkasan) · merah di bawah laju | Dasbor · Menu › Toko ini › Target & ambang |
| 9 ambang kas minimum | `saldoKantong` EMPAT tempat (owner 24 Nov: "Semua empat tempat"), tegas `<`, kosong = mati | Dasbor · Menu |
| 10 nota terbesar 10 teratas hari / 7 hari / bulan | `riwayat-logika.js` `rwTerbesar` (nota yang sama dengan Jual › Riwayat; batal tidak); ketuk = `keTujuan({ ke: 'jual', jalur: 'riwayat', rwBuka })` | Laporan › Harian · Dasbor (3) |
| 11 bon dalam kg beras | `klModalPerKg` (Σ sisa × modal per kg buku ÷ Σ sisa = nilai neraca) | Pelanggan › Bon (owner saja) · Dasbor piutang |
| 12 HPP maksimal per kg per merek | `stok-catat-logika.js` `ckBatasHpp` / `ckHppLewat` / `hitungMasuk.lewatHppMaks` (HPP = `hitungHppMerkDalamBatch` mesin, tegas `>`, tanda saja) | Stok › Barang masuk (+ atur, owner) · Laporan per merek · Dasbor |
| 13 rata-rata hari bayar pemasok | `bon-pemasok-logika.js` `bpHariBayar` (bayar yang menunjuk bonnya, ditimbang rupiah; bon lama, tanpa tunjuk, tanggal janggal disebut) | Harga & Pemasok › Bon pemasok |
| 14 cek mingguan timbangan & gudang | `sistem-logika.js` `ssCekGudang` / `susunCekGudang` + jenis pengingat `gudang` (tiap `gudangTiap` hari, bawaan 7); koleksi BARU `cekGudang` | Menu › Toko ini › Pengingat (owner) · Menu tablet (Penjaga laci) |
| 15 lama pemenuhan pesanan | `pesanan-logika.js` `poLamaPenuhi` (riwayat status: dipesan → diantar pertama / jadi nota terakhir yang masih jadi nota; batal tidak) | Dasbor |

**Rules v19** (owner 24 Nov: "Ben juga dari tablet") = v18 + blok `cekGudang` + fungsi `stafCekGudang` (Penjaga laci atas namanya, lima hal benar/salah, catatan
≤ 160, kolom dibatasi; ubah & hapus owner). Penjaga kiriman `akses.js` `cekGudangSah` = bentuk yang sama (BACA_STAF + BUAT_STAF `cekGudang: ['ben']`).
Uji server: `docs/uji-rules-v19.md` (★G1–★G18, wajib owner ★G1–★G3); `periksa_rules.py` lapisan v19 (+ kontrol); `uji_rules_emulator.py` bagian V19.
Owner menerbitkan v19 SEBELUM PR digabung — tanpa v19 pendengar `cekGudang` di HP/tablet staf ditolak server (disebut di Sistem › Perangkat) dan Simpan cek ditolak.

Pilihan teknis yang dipasang (bukan keputusan baru): ketiga margin satu penyebut = omzet ber-HPP (penyebut rasio titik impas) supaya tangganya bisa dibanding;
laba usaha tidak memasukkan hapus buku & lebih/kurang kas (rumus brief), keduanya tampil di rincian; angka BPS dicek ke publikasinya
(24 Nov): MPP = nilai penjualan − nilai pembelian (hlm. 6), 9,84 / 11,35 % = "rasio MPP" (hlm. 17, Tabel 3), PEMBAGINYA TIDAK DISEBUT di publikasi
(metodologi & kuesioner VPDP16 juga tidak) — layar menyebutnya konteks dan menaruh margin (÷ harga jual) DAN mark-up (÷ modal) toko di sampingnya.

Alat uji: `uji_kpi_laba.py` (67 kotak pasir + 19 statis, kontrol 37/37), `periksa_rules.py` (v19), `uji_menu_baru.py` (laci Toko ini 7 baris).

## Pondasi — delapan lampu "kuat tidak untuk naik tingkat?" (owner 24 Nov 2026, cabang `fitur/pondasi`; tanpa rules baru)
Asalnya catatan owner "Pondasi bisnis": usaha runtuh saat naik tingkat karena yang dibesarkan cuma omzet, sedangkan keuangan, organisasi & rantai pasok tidak
ikut dikuatkan. Sebagian besar bahannya sudah ada (Neraca, Laba, Biaya, Bon pemasok, Uang, KPI laba) tetapi tersebar; yang ditambah = SATU tempat yang
menjawab pertanyaan itu. ATURAN (sama dengan paket KPI laba): `baru/js/layar/pondasi-logika.js` (awalan `pd`, tanpa DOM) HANYA MEMBACA — tiap angka memanggil
fungsi sumber layar lain dan menyebut sumbernya; mesin uang tidak disentuh, tidak ada koleksi baru, tidak ada rules baru. Satu-satunya tulisan = ambang owner
di `aturanToko/pondasi` (owner sudah boleh menulis dokumen `aturanToko` mana pun).

| Lampu | Sumber angka | Warna |
|---|---|---|
| 1 utang dibanding harta | `neracaPada`: kewajiban ÷ aset | ambang owner `utangMaks` (mati = tanpa warna) |
| 2 bon pemasok yang segera jatuh tempo | `susunBon` (Bon pemasok): `lewat` + `dekat` (≤ `dekatHari`, setelan owner di Bon pemasok) vs uang toko; jendela 30 hari hanya disebut — bon yang masih jauh dibayar dari penjualan (lampu 8), kalau ikut dibandingkan dengan uang hari ini toko yang berjalan di atas tempo pemasok merah selamanya (terlihat di asap data toko 24 Nov) | FAKTA: uang kurang / ada yang lewat tempo = merah; ada bon tanpa tempo = kuning |
| 3 uang toko cukup berapa hari | uang toko (`neracaPada.N.kas`) ÷ biaya toko per hari (`ugLabaBersih` 30 hari ÷ 30) | ambang owner `kasHariMin` |
| 4 hasil atas harta & modal | laba bersih 30 hari (`ugLabaBersih`) ÷ aset, ÷ `modalTertanam` (modal 0 → DISEBUT belum bisa) | rugi = merah (fakta); ambang owner `hasilMin` = kuning |
| 5 ambil pribadi dibanding laba | `priveRentang` 90 hari vs laba bersih 90 hari; batas aman bulan ini `aturKeluar` | FAKTA: ADA ambil dan lebih besar dari laba = merah; bulan ini lewat batas aman = kuning |
| 6 laju tumbuh | omzet 30 hari vs 30 hari sebelumnya (`lpHariRentang`); utang pemasok, uang & stok dari `neracaPada` dua tanggal | hanya bila omzet NAIK: utang naik lebih cepat DAN uang turun = merah; salah satunya = kuning |
| 7 bergantung pada satu pemasok | `daftarPemasok`: porsi RUPIAH belanja pemasok terbesar, 90 hari | ambang owner `pemasokMaks` |
| 8 prakiraan 30 hari [PERKIRAAN] | `pdKasDepan`: uang kini + gerak toko 30 hari terakhir sebelum bayar bon LAMA pemasok (perubahan uang − setor/tarik modal + `bpHariBayar` 30 hari − bayar bon yang lahir dalam 30 hari itu `bonBaru`, SL-2) − bon jatuh tempo | di bawah nol = merah; di bawah kas minimum owner (`kpiLaba`) = kuning |

Yang belum bisa dihitung (titik kas belum ada / disetel sesudah 30 hari lalu, catatan belum 60 hari, tidak ada kedatangan) DISEBUT "belum" — tidak dianggap 0,
tidak diberi warna. Tiap lampu dibungkus: galat di satu lampu jadi kalimat di lampunya, tujuh lainnya tetap. "Kuning mendekati batas" = dalam `PD_DEKAT` (10) %
dari ambang; ambang TEGAS (`>` / `<`, sama dengan ambang bukan merah). **Disiplin dalam** (`pdDisiplin`, hanya Laporan): hari berjualan 30 hari terakhir yang
ditutup malamnya (hari ini & tahun yang sudah ditutup buku tidak ikut) + cek mingguan gudang (`ssCekGudang`). Tiga hal yang tidak bisa diukur sistem
(rekening terpisah, legalitas, modal awal sebelum sistem) ditulis sebagai pertanyaan (`PD_LUAR`), bukan lampu.

Layar: Laporan › **Pondasi** (keluarga baru di antara Neraca & Dokumen: kartu atas + deret delapan lampu, daftar lampu — ketuk = rincian, aturan warna, sumber
& tombol ke layar asalnya, Disiplin dalam, lembar "Atur ambang lampu") · Dasbor › kartu **Pondasi toko** (`dbPondasi` = `pdPondasi` apa adanya, kelompok
`pondasi`, dipertahankan saat ganti rentang & ikut dipanaskan). Bundel uji: `bundel_baru.lengkapi` menambahkan modul ini bila `dasbor-logika.js` ikut.

Uang toko 30 hari lalu (lampu 6 & 8): titik kas maju tiap tutup hari, jadi mesin tidak menghitung mundur — dipakai `lpKasPadaTanggal` (laporan-logika, BARU):
hitungan fisik tutup hari TERAKHIR pada/sebelum tanggalnya (kolom `titik`, aturan `lpKasAkhirBulan`) + catatan uang sesudahnya; tanpa itu DISEBUT belum bisa.
Mulus: `pdPondasi` & `pdDisiplin` diingat per versi data + hari (+ titik kas) — tanpa itu tiap ketukan menghitung ulang neraca dua tanggal & laba 30/90 hari
(`uji_layar_mulus.py` macet sebelum ingatan dipasang). Hasilnya dipakai bersama; jangan diubah di tempat.

Alat uji: `uji_pondasi.py` (60 kotak pasir + 11 statis, kontrol 39/39; asap data toko lokal bila cadangannya ada), `uji_tata_letak_ringkasan_stok.py` (lajur kiri Dasbor + kartu Pondasi).

## Pondasi paket kedua — kuartal, kekayaan dari waktu ke waktu, rantai pasok, risiko, organisasi (owner 24 Nov 2026, cabang `fitur/pondasi-2`; PR A = hanya membaca)
Owner sesudah melihat layar Pondasi: "cuma segini doang?" lalu meminta SEMUA sisa catatannya + "Kuartal 1, 2 dan seterusnya", dikerjakan sekarang. Paket dibagi
tiga PR: **A hanya membaca (ini)** · B target per kuartal + rapor kuartal cetak + pengingat akhir kuartal (menulis setelan) · C buku pegangan/SOP (rules v20).
ATURAN tetap: tidak ada rumus uang baru, tidak ada koleksi/rules baru; tiap angka memanggil fungsi sumber dan menyebut sumbernya; yang tidak bisa dihitung DISEBUT.

| Bagian | Fungsi | Sumber | Layar |
|---|---|---|---|
| Kuartal K1–K4 | `kuartal-logika.js` `kwRekap` / `kwTahun` / `kwDaftar` | Σ tiga bulan `rekapTahun` (termasuk potret tahun yang ditutup); pemeriksa Σ kuartal = tahun; ambil pribadi `priveRentang` | Laporan › **Kuartal** (keluarga baru sesudah Bulanan) |
| Kekayaan akhir kuartal + potret lampu | `kwKekayaan`, lampu di `kwRekap` | `neracaPada` + `lpKasAkhirBulan`; aturan warna & ambang `pondasi-logika` (`pdLampu…`, `pdAtur`) | sama |
| Kekayaan dari waktu ke waktu | `pdKekayaan` | tiap akhir bulan: `neracaPada(akhir, kini, lpKasAkhirBulan(bulan))`; bulan berjalan = hari ini | Laporan › Pondasi |
| Rantai pasok | `pdRantai`, `pdPorsiPemasok` | porsi belanja; **`bpLamaKirim` (bon-pemasok-logika, BARU)** = hari dari dipesan (Belanja) sampai datang, aturan `pesananSemua`; gerak harga = harga beli terakhir vs kedatangan sebelumnya (riwayat `daftarPemasok`); `tempoPemasok` | sama |
| Risiko & prakiraan | `pdRisiko`, `pdSkenario`, `pdBatasTurun`, `pdPolaHari` | `ugLabaBersih` 30 hari + uang toko Neraca; skenario: laba kotor turun sebanding, biaya toko tetap; pola hari = rata-rata omzet per nama hari, 56 hari (`hariTerakhir`) | sama |
| Organisasi | `pdOrganisasi` | **`rwPerOrang` (riwayat-logika, BARU)** nota per pencatat (`oleh`) & yang dibatalkan; `ngBuku` (nego & potongan); `riwayatTutup` (siapa menghitung laci, selisih) | sama |
| Modal untuk lampu 4 | `pdHasil` | posisi toko saat sistem mulai mencatat = modal tercatat + beda "belum terjelaskan buku" Neraca (`neracaPada.selisihBuku`); minus → DISEBUT, tidak dipakai membagi | Laporan › Pondasi › lampu Hasil |

Catatan penting:
- **Modal awal** — kata owner: "Modal awal tulis aja dimulai 8 Agustus. Karena sebelumnya gak ada catatan." Ditafsirkan: posisi toko pada hari catatan pertama, DIHITUNG
  dari buku untuk lampu saja. TIDAK ditulis sebagai setoran modal (`modalOwner` setor menaikkan uang toko) — keputusan K9 (Neraca tidak diubah) tetap utuh.
- **Kuartal tidak utuh** (catatan mulai di tengahnya, atau masih berjalan) ditandai `utuh: false` + sebab; banding dengan kuartal sebelumnya ditulis "BUKAN banding
  setara". Lampu bon pemasok & prakiraan tidak ikut potret kuartal (hanya bisa dihitung untuk hari ini).
- **Kekayaan bulan lampau** butuh tutup hari yang menyimpan `titik` di bulan itu; tutup hari lama (sebelum kolom itu ada) → bulan itu "belum bisa dihitung".
- **Prakiraan musiman belum ada**: catatan belum setahun; pola hari dalam minggu saja, dan layarnya mengatakan begitu.
- Empat kartu baru di Pondasi dibungkus sendiri-sendiri (galat satu kartu tidak mematikan yang lain) dan hasilnya diingat per versi data + hari + titik kas.

Alat uji: `uji_pondasi.py` (kotak pasir + statis + `--kontrol`, kini memuat kuartal & paket kedua; asap data toko lokal memeriksa Σ kuartal = tahun).

### Pondasi paket kedua · PR B — target per kuartal, rapor kuartal siap cetak, pengingat (cabang `fitur/pondasi-2b`, di atas PR A; menulis SETELAN saja, tanpa rules baru)
- **Target per kuartal** — owner mengisi target omzet, laba bersih, dan utang paling banyak di akhir kuartal (rupiah; kosong = tidak ditarget). Disimpan di
  `aturanToko/pondasi.targetKuartal['YYYY-Kn']` lewat `susunTargetKuartal` (pondasi-logika; SATU pintu tulis modul = `pdSimpanAtur` — ambang lampu & target
  kuartal lain ikut disalin). Pembaca tunggal: `ssTargetKuartal` (sistem-logika). Penilaiannya `kwTarget` / `kwLampuTarget` (kuartal-logika): tercapai =
  hijau · belum tercapai tapi sesuai LAJU HARI (capai ≥ target × bagian kuartal yang lewat) = kuning · di bawah laju = merah · kuartal selesai tidak punya
  kuning · utang lewat batas = merah. Layar: Laporan › Kuartal › kartu Target + lembar "Atur target".
- **Rapor kuartal** — `kwRapor`: dokumen berkop satu halaman berbentuk `laporanBerkop` (hasil kuartal, tinggal di toko, kekayaan, kuartal sebelumnya, target,
  potret lampu), dikeluarkan lewat `keluarkan` yang sama (cetak · PDF · WA; tercatat di Cetakan bernomor `dokumenCetak` jenis `kuartal`). DRAF bila kuartalnya
  belum utuh / bulannya belum final; syarat kop sama dengan laporan berkop lain. Di aplikasi tablet hanya kirim WA (aturan dokumen kertas besar).
- **Pengingat** — jenis baru `kuartal` ("Target kuartal belum diisi", setelan `hariKuartal`, bawaan 7 hari sebelum, ke Owner): target kuartal BERIKUTNYA yang
  belum diisi jatuh di hari pertama kuartal itu; kuartal BERJALAN yang masih kosong ditagih hanya `SS_KUARTAL_SUSUL` (14) hari pertamanya, supaya tidak jadi
  pengingat "lewat" yang abadi. Kunci kuartal (`ssKuartalKey` / `ssKuartalGeser` / `ssKuartalAwal`) tinggal di sistem-logika — satu sumber untuk pengingat &
  kuartal-logika (sistem-logika tidak boleh mengimpor kuartal-logika: bundel uji yang memuat sistem-logika tidak semuanya memuat mesin laporan).

### Pondasi paket kedua · PR C — buku pegangan (cabang `fitur/pondasi-2c`, di atas PR B; **rules v20 — owner menerbitkan di Console SEBELUM PR digabung**)
Keputusan owner 24 Nov 2026: "Tetap rules v20" (ditawari cara tanpa rules — menumpang di `aturanToko/peran` — dan menolaknya).
- **Rules v20** = v19 + PERSIS satu nama dokumen: `aturanToko/bukuPegangan` masuk daftar baca ben & karyawan; tulis tetap owner. Salinan pembanding
  `firestore.rules.v19`, pemeriksa `periksa_rules.py` (`ke_v19` / `periksa_v20`, 11 kasus ★D, beda v19 = ★D3 & ★D4), emulator bagian V20, langkah owner
  `docs/uji-rules-v20.md`. `akses.js` `DOK_STAF.aturanToko` ikut (perangkat staf mendengar dokumennya). `docs/prosedur-pulih-darurat.md` mengutip sidik &
  baris 2 rules → ikut diperbarui ke v20 (dijaga `uji_dokumen_sisa.py`).
- **Logika** di sistem-logika (tanpa modul baru — menu-logika sudah mengimpornya): `ssPegangan` (pembaca), `ssPeganganUntuk(peran)` (owner semua; ben / karyawan =
  bab "Semua" + bab perannya), `susunBabPegangan` / `susunHapusBab` / `susunGeserBab` (satu dokumen `{ id, bab: [{ id, judul, isi, untuk }], tanggal, jam }`;
  judul 3–80 huruf & tidak kembar, isi 5–2.000 huruf, paling banyak 40 bab). Bukan uang, bukan stok.
- **Layar**: owner — Menu › Toko ini › **Buku pegangan** (`gambarPegangan`: tulis bab, ubah, naik/turun, hapus dua ketukan); staf — kartu **Buku pegangan** di
  menu tablet (`kartuPegangan`, baca saja, bab untuk perannya). Tidak ada tanda "sudah dibaca": itu butuh tulisan staf, tidak dibuka v20.


## Pondasi paket ketiga — Pelanggan, pilar marketing (owner 25 Nov 2026, cabang `fitur/pondasi-3`; hanya membaca, tanpa rules baru)
Owner sesudah paket kedua lulus: "apa lagi yang belum padahal ada di catatan?" — pilar ketiga catatannya (marketing: segmen · target · posisi) belum punya satu
angka pun di Pondasi. Jawaban "Ya, pelanggan dulu". Yang dibangun = satu kartu **Pelanggan · siapa yang membeli** di Laporan › Pondasi (`pdPelanggan`, dibungkus
sendiri, diingat per versi data + hari + titik kas):

| Isi kartu | Dari mana (tidak ada rumus uang baru) |
|---|---|
| Omzet yang pembelinya dikenal (nota bernama vs tanpa nama), tiga bulan = bulan berjalan + dua sebelumnya | `pelangganBulan(key, 3)` — kolom baru `pembeli` (SEMUA pembeli bernama satu per satu, usaha + eceran bernama), `tanpaNama`, `omzetBarang` |
| Pembeli terbesar & porsi omzetnya (5 teratas) | `pelangganBulan().pembeli`; warna hanya dari ambang owner `pembeliMaks` di `aturanToko/pondasi` (mati = tanpa warna; kuning dalam `PD_DEKAT` %) |
| Per kelompok pembeli: laba kotor, margin, porsi laba (tingkat harga + Pembeli umum) | `pelangganBulan().tingkat` apa adanya (= kartu Per pelanggan di Laporan › Laba) |
| Datang lagi atau tidak, 30 hari: baru · kembali · bangku kosong | `semuaOrang` (Pelanggan) — kolom baru `pertama` (hari kunjungan pertama) |

- Pembeli = NAMA di nota (`kunciPelanggan`). Nota tanpa nama tidak bisa dipilah dan DISEBUT (jumlah nota & rupiahnya), tidak dianggap satu orang.
- Penjaga: Σ `pembeli` + `tanpaNama` = `omzetBarang` = Σ kelompok; bila angka per pelanggan tidak menutup ke Laporan (`menutup` salah) kartu berkata begitu dan
  tidak memberi kesimpulan. Tahun yang sudah tutup buku: kalimat arsip `pelangganBulan` dipakai apa adanya.
- Delapan lampu TIDAK bertambah (jangkar "delapan lampu" di Dasbor & uji tetap): warna pembeli terbesar hidup di dalam kartunya.
- Ikut dibetulkan: kalimat ketiga "Yang tidak bisa diukur sistem" — dulu "hasil atas modal hanya memakai setoran modal yang tercatat", basi sejak lampu 4
  memakai posisi toko pada hari pertama sistem mencatat (owner menegaskan 25 Nov: "posisi toko per 8 Agustus 2026").

Alat uji: `uji_pondasi.py` (kotak pasir pelanggan dihitung tangan lewat selisih sebelum–sesudah, statis, 7 kontrol baru; asap data toko memeriksa `menutup`).

## uji_layar_mulus: pemanasan Dasbor diukur sebagai barisnya sendiri (25 Nov 2026, cabang `perbaikan/uji-mulus-pemanasan`; hanya alat uji)
Sejak pemanasan Dasbor di latar (mulus Android paket 3, 23 Nov) bagian DATA TOKO `uji_layar_mulus.py` tidak pernah selesai (batas 1.200 dtk). Sebabnya di alat uji:
peramban tiruannya tidak punya `requestIdleCallback`, jadi pemanasan jatuh ke `setTimeout` dan ikut dikuras `__sisa()` sesudah TIAP aksi yang mengubah data, di
semua layar; di rangkaian tanpa ingatan itu berarti seluruh Dasbor dihitung ulang 24–29 dtk per perubahan data. Kode toko tidak salah dan tidak diubah.
Sekarang: `requestIdleCallback` tiruan punya antrean sendiri (`__luang`), dibuang di awal tiap aksi, dan pemanasan diukur SATU kali ("pemanasan Dasbor di latar
(waktu luang) sesudah nota baru" + "Dasbor dibuka sesudah dipanaskan"), dengan pemeriksaan PEMANASAN dan satu kontrol (rantai tidak dijadwalkan → berbunyi).
Bagian data toko tidak jalan di CI (tidak ada cadangan) — jalankan sendiri di Mac sesudah mengubah apa pun yang berjalan di latar.

## Pondasi paket keempat — siapa pegang apa & catatan percobaan (owner 25 Nov 2026, cabang `fitur/pondasi-4`; menulis SETELAN saja, tanpa rules baru)
Sisa catatan "Pondasi bisnis" sesudah paket ketiga: struktur organisasi & R&D. Keputusan owner (ditanya di depan): pembagian tugas dibaca **owner + staf**;
percobaan **dicatat + diukur otomatis**; prakiraan musiman **menunggu data setahun** (tidak dibangun).
- **Siapa pegang apa** — `ssTugas` / `susunTugas` / `susunHapusTugas` (sistem-logika): urusan · pemegang · pengganti, paling banyak 30. Disimpan sebagai kolom `tugas`
  di dokumen `aturanToko/bukuPegangan` yang SUDAH terbaca staf (rules v20) → tanpa rules baru. Tiap simpan membawa `bab` DAN `tugas` utuh (`ssDokPegangan`) —
  menyimpan bab tidak menghapus tugas dan sebaliknya. Owner: Menu › Toko ini › Buku pegangan (bagian kedua); staf: kartu "Siapa pegang apa" di menu tablet
  (`kartuTugas`, baca saja). Pondasi › Organisasi: `pdTugas` — urusan tanpa pengganti = kuning dan disebut. Ini BUKAN hak akses (akses tetap di Peran).
- **Catatan percobaan** — `ssPercobaan` / `susunPercobaan` / `susunHapusPercobaan`: judul · merek (kosong = seluruh toko) · mulai · selesai · catatan · kesimpulan,
  satu dokumen `aturanToko/percobaan`, owner saja. ANGKA TIDAK DISIMPAN: `pdPercobaan` mengukur tiap dibuka — selama percobaan dibanding rentang sama panjang
  tepat sebelumnya, per hari (omzet · kg · laba kotor · margin). Yang belum bisa dibandingkan disebut (belum mulai, pembanding lebih tua dari catatan pertama,
  menyentuh tahun arsip, merek tanpa jualan).
- **Sumber baru** `merekRentang(awal, akhir)` (laporan-logika): per merek untuk rentang tanggal bebas — peta merek, modal nota, retur & pemisahan ongkir yang sama
  dengan `merekBulan`; TANPA susut (susut dicatat per bulan). Dijaga: bulan penuh = `merekBulan` (omzet · kg · baris per merek).
- Layar Laporan memanggil pintu tulis percobaan lewat pondasi-logika (`pdSusunPercobaan` …) — pondasi-logika tetap hanya menulis `aturanToko/pondasi` sendiri.
  `pdPercobaanMaks` sengaja FUNGSI: bundel Dasbor memuat pondasi-logika tanpa sistem-logika.
Alat uji: `uji_pondasi.py` (tugas & percobaan dihitung tangan, 10 kontrol baru).

## Pondasi paket kelima — sanggup bayar upah, biaya antar per kiriman, harta pribadi owner (owner 25 Nov 2026, cabang `fitur/pondasi-5`; tanpa rules baru)
Tiga butir catatan "Pondasi bisnis" yang baru terjawab sebagian. Semua di Laporan › Pondasi, tiap kartu dibungkus sendiri & diingat per versi data.
- **Sanggup bayar upah** — `pdUpah`: upah per bulan = baris "Upah & gaji" `kendaliBulan` (gaji kotor mesin laba), rata-rata ≤ 3 bulan penuh terakhir yang ADA
  upahnya; upah yang sudah dikerjakan & belum dibayar = `kendaliBulan(bulan berjalan).U.total`; uang toko = Neraca hari ini. Warna = fakta: uang toko minus /
  kurang dari upah yang belum dibayar → merah; kurang dari satu bulan upah → kuning. Hanya membaca.
- **Biaya antar per kiriman** — `pdAntar`: 3 bulan (berjalan + 2), dari baris "Bensin & angkut" `kendaliBulan` + ongkir ditagih & jumlah nota diantar
  (`ajOngkirRentang`). Biaya belum dicatat / tidak ada nota diantar → DISEBUT belum bisa dihitung (bukan Rp0 per kiriman). Tanpa warna (kebijakan owner).
  Baris itu juga memuat kuli & parkir yang bukan antaran — disebut di layar, tidak dipisah dengan tebakan. Hanya membaca.
- **Harta pribadi owner** — isian owner per kuartal (`susunPribadi` → kolom `pribadi` dokumen `aturanToko/pondasi`; ambang lampu & target kuartal ikut disalin),
  `pdPribadi` menaruhnya berdampingan dengan kekayaan bersih toko akhir kuartal (`pdKekayaan`). Pribadi naik selagi kekayaan toko turun = kuning. Owner saja
  (dokumen `pondasi` tidak di daftar baca staf).
Alat uji: `uji_pondasi.py` (tangan + 7 kontrol baru; asap data toko mencetak lampu upah & porsi ongkir, tanpa rupiah).

## Pondasi paket keenam — nilai tambah, kemas sendiri, skenario harga beli naik (owner 25 Nov 2026, cabang `fitur/pondasi-6` di atas paket kelima; HANYA MEMBACA)
Sisa catatan "Pondasi bisnis" yang bisa dijawab dari data yang sudah ada (audit ulang kalimat per kalimat sesudah owner bertanya "yakin sudah semua?").
- **Nilai tambah** — `pdNilaiTambah` (90 hari): laba kotor per kg beras yang dijual KARUNG UTUH vs ECER / KEMASAN; selisihnya = nilai tambah per kg; porsi kg & porsi
  laba kotor ecer. Sumber baru `jenisRentang(awal, akhir)` (laporan-logika): pengelompokan `geJenis` (= Laporan › Harian), baris nota lewat `lpNotaKeMerek` yang
  sama dengan `merekRentang` → Σ tiga kelompok = `merekRentang().semua` (dijaga uji). Sisi yang hanya punya retur = "tidak ada jualan", bukan kg minus.
  Owner melihat angkanya dan bertanya "literan gak ada?" → kelompok ecer DIRINCI: `ecerRinci` = literan · kemasan · repack (Σ = ecer), tiap baris dengan
  laba kotor per kg & selisihnya dibanding karung utuh.
- **Yang dikemas sendiri** — sumber baru `kemasRentang(awal, akhir)`: adukan / repack yang menghasilkan kemasan (`ambilProduksiBerlaku`), TANPA pindah buku jadi
  karung utuh, takar ke wadah, kemasan beli jadi & stok awal. Kg jadi, adukan, ongkos kantong (`biayaKemasan`) + upah kemas (`upahRepacking`) per kg — angka yang
  tersimpan di catatan adukannya. Ongkos itu SUDAH di dalam modal kemasan, jadi nilai tambah di atas sudah bersih darinya (layar menyebutnya).
- **Kalau harga beli naik** — di kartu Risiko: `pdSkenarioBeli` / `pdBatasBeli` (murni): harga beli naik 2 · 5 · 10 %, harga jual & kg tetap → laba bersih 30 hari
  berkurang sebesar tambahan modalnya; batas = laba bersih ÷ modal barang terjual; "tertutup kalau harga jual naik Rp… per kg". Modal barang terjual 30 hari =
  `jenisRentang().semua.hpp`.
Tanpa warna (seberapa banyak dikemas sendiri = keputusan owner). Tanpa susut stok. Alat uji: `uji_pondasi.py` (tangan + 8 kontrol baru; jangkar statis impor
`geJenis` — bundel uji satu-lingkup TIDAK melihat impor yang hilang, peramban melihatnya).

## Pondasi paket ketujuh — pihak yang berkepentingan & tinjauan bulanan (owner 25 Nov 2026, cabang `fitur/pondasi-7`; menulis SETELAN owner saja, tanpa rules baru)
Dua butir terakhir catatan "Pondasi bisnis" (stakeholders · tata kelola / tinjauan rutin). Keputusan owner (ditanya di depan): pihak **diisi sistem lalu dilengkapi
owner**; tinjauan **tiap bulan**, berisi **potret angka + catatan owner**. Keduanya di Laporan › Pondasi, owner saja (dokumennya tidak di daftar baca staf).
- **Pihak yang berkepentingan** — `pdPihak`: daftar DISUSUN dari data (pemasok yang mengirim = `pdRantai`, 5 pembeli terbesar = `pdPelanggan`, staf aktif =
  `aturUpah`) + pihak yang ditambahkan owner (bank, pemilik tempat, …). Catatan per pihak (`harap` · `butuh`) di `aturanToko/pihak` (`ssPihak` / `susunPihak` /
  `susunHapusPihak`). Baru separuh ditulis = BELUM lengkap. Pihak dari data tidak bisa dihapus (catatannya dikosongkan); catatan untuk pihak yang tidak lagi muncul
  di data TETAP ditampilkan ("tidak lagi muncul di data toko"). Tiap sumber dibungkus sendiri.
- **Tinjauan bulanan** — `aturanToko/tinjauan` (`ssTinjauan` / `susunTinjauan` / `susunHapusTinjauan`): satu catatan per bulan — yang berjalan · yang tidak ·
  KEPUTUSAN (wajib). Saat PERTAMA disimpan `pdPotret` dibekukan bersamanya: warna delapan lampu + kekayaan bersih, uang toko, laba bersih 30 hari. Mengubah tulisan
  TIDAK mengganti potret. `pdTinjauan` membandingkan potret tiap tinjauan dengan keadaan sekarang (lampu merah dulu → sekarang, lampu mana yang berubah warna).
  Paling banyak 36 bulan terbaru.
- **Pengingat** — jenis baru `tinjauan` ("Tinjauan bulanan belum ditulis", setelan `hariTinjauan`, ke Owner): bulan LALU yang belum ditinjau, jatuh tanggal 1 bulan
  ini, ditagih hanya `SS_TINJAUAN_SUSUL` (14) hari pertama dan hanya kalau bulan lalu ada jualannya.
Alat uji: `uji_pondasi.py` (tangan + 11 kontrol baru).

## Barang masuk & mutu — Tahap 1 (owner 26 Nov 2026, cabang `fitur/barang-masuk-1`; tanpa rules baru)
Kelompok yang dipilih owner dari sensus ulang 26 Nov. Keputusan owner (dua putaran tanya): kurang timbang diselesaikan dengan TIGA cara per klaim (bon dipotong ·
diganti barang · cukup dicatat); tolak saat datang DAN retur sesudah masuk stok; timbang SAMPEL; mutu rinci per kelas; ongkos kirim supir = masuk modal beras, tunai
dari laci; potong bon = kg ikut yang datang; barang 5 / 10 kg = per baris pilih buku Kemasan atau buku beras. Dibangun BERTAHAP:
- **Tahap 1 (ini)** — ongkos kirim, timbang sampel, mutu rinci, catatan & surat untuk pemasok, klaim TERCATAT. Stok / bon / modal tidak berubah oleh catatan & klaim.
- Tahap 2 — potong bon membukukan (kg ikut yang datang), tolak saat datang, retur sesudah masuk stok.
- Tahap 3 — ukuran karung 5 / 10 kg diatur owner (buku Kemasan atau beras), timbang sampel saat opname.

Isi Tahap 1 (semua di `stok-catat-logika.js`, layar Stok › Barang masuk):
- **Ongkos kirim** — isian `ongkir` di kepala lembar. `biayaBongkar` (yang DIBACA MESIN BEKU: modal per kg & uang keluar laci hari itu) = upah bongkar + ongkos kirim;
  kolom baru `ongkosKirim` menyimpan bagian ongkirnya (`ckOngkir`). Tanpa ongkir dokumen berbentuk lama persis. Draf koreksi memisahkannya lagi. Akibat yang
  diketahui: layar lain yang menyebut "bongkar" dari `biayaBongkar` (rata bongkar per kg di Harga, kedatangan di Laporan › Biaya) kini memuat ongkir juga.
  Tablet (Penjaga laci) belum punya isian ongkir — owner mengisinya lewat Koreksi kedatangan.
- **Timbang sampel** — `sampelKarung` + `sampelKg` per baris → rata-rata per karung & PERKIRAAN berat seluruh baris (`tmBaris.sampel`, `perkiraan`). Dipakai hanya bila
  "berat timbang seluruh baris" kosong; perkiraan TIDAK ditulis sebagai `timbangKg`.
- **Mutu rinci** — `kelasMutu` (premium / medium) + `menir`, `kuning`, `butirLain` (%) & `gabah` (butir per 100 g). Ambang per kelas = `aturanToko/catatStok.mutuKelas`
  (`susunAturMutuKelas`); bawaan hanya patah & menir (premium 15 % · 0,5 %, medium 25 % · 2 % — angka riset owner, periksa dengan aturan yang berlaku), sisanya 0 =
  tidak dinilai. Baris tanpa kelas: dicatat, tidak dinilai.
- **Catatan untuk pemasok & klaim** — kolom `catatanPemasok` [{ jenis kurang|lebih|tertinggal|mutu, merk, jumlah, satuan, ket }] & `klaim` { cara potong|ganti|catat,
  status, nilai, … } PADA dokumen kedatangan (`cpKedatangan` · `cpDraf` · `susunCatatanPemasok` · `cpDaftar`). Usul baris dibaca dari timbang & mutu AWAS. Dokumen
  kedatangan disalin utuh — dijaga uji: stok, bon & laba sama persis sebelum/sesudah. Koreksi kedatangan membawa kolom ini. Bulan terkunci → ditolak.
- **Surat siap cetak** — Laporan › Dokumen › Dokumen kecil › **Catatan untuk pemasok** (`dokumenKecil('pemasok', idKedatangan)`): baris nota, hasil timbang / sampel,
  mutu, catatan, permintaan. Kedatangan tanpa catatan tidak dicetak.
Alat uji: `uji_barang_masuk_baru.py` (78 kotak pasir + statis, kontrol 69/69). Jebakan bundel: komentar di BELAKANG baris `import` di laporan-logika menjatuhkan
bundel asap uji ini — komentar impor ditaruh di baris sendiri.

## Barang masuk & mutu — Tahap 2 (owner 26 Nov 2026, cabang `fitur/barang-masuk-2`; tanpa rules baru): potong bon membukukan · retur · tolak saat datang · catatan bebas
Owner sesudah Tahap 1 tayang: "Lanjut tahap 2. Sekalian catatan bebas untuk gua ketik sendiri untuk dikirim ke pemasok."
- **Catatan bebas** — kolom `catatanBebas` (≤ 600 huruf) di dokumen kedatangan: diketik di lembar Barang masuk ATAU di lembar Catatan untuk pemasok; tercetak di
  surat. Kedatangan yang hanya punya catatan bebas / baris ditolak tetap bisa dicetak (`cpBaca().ada`).
- **Potong bon membukukan ("kg ikut yang datang")** — bon pemasok = Σ `subtotalHarga` baris kedatangan (mesin beku), jadi memotong bon = mengurangi kg baris:
  kolom baris `kgPotong`; kg buku = jumlah × isi karung − kgPotong, nilai = kg buku × harga (harga per kg TETAP; jumlah karung tetap). `hitungPotongKlaim` /
  `susunPotongKlaim`: hanya klaim berkara `potong` yang statusnya "Disetujui pemasok" dan belum dibukukan; kg diambil dari baris catatan berjenis "kurang".
  Sesudahnya klaim = selesai + `dibukukan { kg, rp, tanggal }` (tidak bisa dua kali; caranya tidak bisa diganti / dihapus).
- **Retur sesudah masuk stok** — `susunReturPemasok(id, { merk, kg, alasan })`: jalan yang sama (kg baris turun → stok & bon turun), alasan wajib, tidak boleh lebih
  dari sisa buku. Dibukukan pada kedatangan ASALNYA (mesin beku tidak punya gerak "retur ke pemasok" bertanggal hari ini) — layar menyebutnya.
- Keduanya lewat **`susunPotong` → `susunSimpanMasuk`** (jalur koreksi kedatangan), jadi semua penjaganya berlaku: bulan terkunci, bon yang sudah dibayar (nilai
  tidak boleh di bawah yang dibayar), baris bal, pindah nama. Jejak di kolom `potongan` [{ jenis klaim|retur, tanggal, kg, rp, alasan, baris }]. HANYA kedatangan
  BON: yang tunai ditolak dengan kalimat (uang kembali dari pemasok belum bisa dibukukan). Timbang tetap dibanding kg nota ASLI (kg buku + kgPotong).
- **Tolak saat datang** — baris bertanda `ditolak` + alasan di lembar Barang masuk: TIDAK masuk `merkList` (tidak masuk stok & bon), dicatat di kolom `ditolak`
  [{ merk, jumlahKarung, beratKarung, kg, nilai, alasan }] dan tercetak di surat. Semua baris ditolak = tidak ada kedatangan yang dicatat (ditolak dengan kalimat).
Alat uji: `uji_barang_masuk_baru.py` (101 pemeriksaan — bon & stok dihitung tangan lewat selisih; kontrol 86); `peta_akses.py` mengukur `susunPotong`.

## Barang masuk & mutu — Tahap 3 (owner 26 Nov 2026, cabang `fitur/barang-masuk-3`; tanpa rules baru): klaim langsung · uang kembali tunai · isi karung bebas · tablet
Owner sesudah Tahap 2: "buatkan jalur masuk tersendiri untuk pembelian tunai lalu klaim. Tapi seringnya gua langsung klaim saat itu juga (tunai maupun BON)";
"Ukuran disini gak saklek 5 atau 10 kg saja … termasuk setengah kg, 2,5 kg"; "Di akun tablet … juga adakan".
- **Klaim langsung saat datang (tunai & bon)** — isian "kg yang dipotong" per baris di lembar Barang masuk (`kgPotong` di draf; `mPotongTimbang` memakai selisih
  timbang baris itu). Kg buku & nilai baris sudah dari kg yang benar-benar datang (rumus Tahap 2), jadi kedatangan tunai hanya mengeluarkan nilai sesudah potong
  dan kedatangan bon hanya menagih nilai sesudah potong. Jejak: `potongan` [{ jenis 'klaim', saatDatang: true, kg, rp, alasan, baris }] (alasan = `alasanPotong`
  draf, bawaan "kurang timbang saat datang"); tercetak di surat pemasok. Koreksi kedatangan membawa `kgPotong` dan TIDAK menulis jejak baru.
- **Uang kembali dari pemasok (kedatangan TUNAI, klaim / retur belakangan)** — `hitungPotong` tidak lagi menolak kedatangan tunai (`tunai`, `uangKembali`,
  `dalamTitik`). Jalan bukunya sama (kg baris turun → nilai belanja tunai kedatangan itu turun). Uangnya masuk LACI: kedatangan yang belum termuat patokan kas
  (tanggal > tanggal patokan) → laci di buku naik sendiri; yang SUDAH termuat (tanggal ≤ patokan; baris belanja mesin tidak berjam) → `susunPotong` ikut menulis
  `pengaturan/titikKas` dengan `laci += uang kembali` dan `diubahPada` maju 1 milidetik (pola `riwayat-uang-logika` — dokumen menang atas salinan perangkat).
  Tanpa itu uang kembali terbaca "lebih kas" di tutup hari dan menambah laba, padahal ia pengganti stok yang tidak jadi diterima. Mesin uang beku tidak diubah.
  Jejak: `potongan[].uangKembali` + `tempat` + `kePatokan`. Patokan bentuk lama (tanpa `diubahPada`) ditolak dengan kalimat.
  **Laci ATAU rekening** (owner: "bisa juga selain laci, yaitu rekening") — `PT_TEMPAT`, dipilih saat membukukan (`ptTempat` / `rtDraf.tempat`). Belanja tunai di
  mesin selalu keluar dari laci, jadi ke REKENING ditulis lewat patokan kas (`ptUbahPatokan`): sudah termuat patokan → rekening + uang kembali; belum termuat →
  laci − uang kembali & rekening + uang kembali (laci di buku sudah naik sendiri lewat belanja yang mengecil; jumlah patokan tetap). Tanpa patokan kas sama
  sekali, ke rekening ditolak dengan kalimat. "Dipotong dari pembelian berikutnya" dibangun di Tahap 4.
- **Isi karung bebas** — `aturanToko/catatStok.ukuranKarung` (daftar milik owner, 0,25–100 kg, dua angka di belakang koma, ≤ 12 ukuran; belum diatur = 50 & 25):
  `ukuranKarungPilihan`, `susunTambahUkuran`, `susunHapusUkuran`; lembar owner "Atur isi karung". Karung berukuran lain masuk BUKU BERAS PER KG merek itu
  (kg = jumlah × isi karung); buku sendiri 'Merek 25 kg' tetap hanya untuk karung 25 kg merek dua ukuran. Merek yang tidak pernah datang 50 / 25 kg:
  `beratKarungBuka` = isi karung kedatangan terakhirnya, dan saldo pembuka tutup buku memakai ukuran itu (bukan 50). Pilihan "masuk buku
  Kemasan (dijual per kemasan)" dibangun di Tahap 4; rak Jual "karung utuh" tetap hanya 50 / 25 kg, ukuran lain dijual per kg / liter.
- **Tablet (Penjaga laci)** — lembar tablet memakai pembantu yang sama (`pilUkuran`, `pilPotong`, `pilTolak`): isi karung dari daftar owner, klaim langsung,
  tolak baris, catatan bebas untuk pemasok; timbang sampel & mutu rinci sudah ikut sejak Tahap 1 (`gambarCekMasuk`). **Ongkos kirim** dari tablet = titipan
  berjenis `bongkar` bertanda `ongkir: true` (bentuk rules v15 tidak berubah); disetujui owner = `biayaBongkar += n` DAN `ongkosKirim += n`. Kedatangan tablet
  tetap BON dengan `biayaBongkar 0`; kabar owner menyebut potongan, baris ditolak, dan ongkos kirim.
Alat uji: `uji_barang_masuk_baru.py` (141 pemeriksaan, kontrol 118) dan `uji_masuk_tablet.py` (58 pemeriksaan, kontrol 21).

## Barang masuk & mutu — Tahap 4 (owner 26 Nov 2026, cabang `fitur/barang-masuk-4`; tanpa rules baru): kemasan jadi · dipotong di pembelian berikutnya · sampel opname
Owner: "Lanjut sisa yang belum dibangun." — tiga butir yang di Tahap 3 ditulis BELUM.
- **Kemasan jadi dari pemasok** — baris lembar Barang masuk (owner, kedatangan baru) bisa dijadikan KEMASAN JADI (`masuk: 'kemasan'` di draf): karung kecil
  yang dijual utuh per kemasan. Bentuk dokumennya = baris BAL sistem lama yang sudah dikenal mesin beku: baris kedatangan `bentuk: 'bal'` + `kemasanJadi: true`
  (nilainya tetap bagian bon / belanja tunai; dilewati buku beras per kg) + SATU dokumen `produksiKemasan` beli-jadi pasangannya (`beliJadi`, `dariBatch`,
  tanpa beras karung & kantong) yang melahirkan unit di buku Kemasan. Modal per kemasan = (nilai baris + porsi bongkar & ongkos kirim menurut kg) ÷ jumlah
  kemasan (`hitungHppMerkDalamBatch`). `hitungMasuk` → `kemasan`, `nilaiKemasan`, `unitKemasan`; baris kemasan bukan `sah` (tidak ikut hitungan karung, varian,
  kelas, timbang). Koreksi kedatangan membawa baris itu apa adanya (penjaga baris bal: tanggal / bongkar / kg karung ditolak); hapus kedatangan mencabut
  pasangannya dan DITOLAK bila kemasannya sudah keluar (buku Kemasan tidak boleh minus). Tidak ada di tablet; tidak bisa dipotong / ditolak / diretur per kg.
  Harga jualnya diatur di Harga seperti kemasan lain.
- **Dipotong di pembelian berikutnya** — pilihan ketiga `PT_TEMPAT` (`berikut`) saat membukukan klaim / retur kedatangan TUNAI. Saat dibukukan: kg & nilai
  kedatangan lama turun (stok benar hari itu), uangnya BELUM kembali sehingga laci di buku tidak boleh naik: kedatangan yang belum termuat patokan kas → patokan
  laci − potongan; sudah termuat → patokan tidak disentuh. Jejak `potongan[]` { tempat 'berikut', tunggu }. `ptMenunggu(pemasok)` = yang belum dipakai.
  Kedatangan BARU pemasok itu menawarkannya (`draf.pakaiPotong`, `hitungMasuk.tunggu / potongTunggu`): `ptSusunPakai` menulis `potonganPakai` { rp, dari } di
  kedatangan baru + patokan laci + potongan; kedatangan BON ditambah satu `utangPemasokMutasi` bayar sebesar potongan dari laci yang menunjuk bon itu (laci
  tetap, bon tinggal selisihnya). Mesin tetap mencatat nilai penuh barangnya (stok & modal benar). Ditolak: potongan > nilai barang, kedatangan bertanggal ≤
  tanggal patokan kas, tanpa patokan. Kedatangan pemakai: cara bayar / pemasok / tanggal dikunci, tidak bisa dihapus; kedatangan berpotongan `berikut` tidak
  bisa dihapus. Uangnya ternyata dibayar pemasok → `susunTerimaPotongan` (patokan laci / rekening + potongan, `dipakai` di jejaknya). Daftar periksa tutup buku
  (`minusBuku`) menyebut potongan yang masih menunggu — kedatangannya akan diarsipkan. Selama menunggu potongannya tercatat sebagai harta "Piutang ke pemasok" di neraca
  (Tahap 5, di bawah).
- **Timbang sampel saat opname** — Cocokkan › Tumpukan gudang: isian "berapa karung ditimbang" + "berat seluruh sampel" (`ccSampel`). Karung utuh yang dihitung
  × rata-rata sampel (kg lepas tidak ikut dikalikan; sampel berlaku untuk karung 50 kg, atau 25 kg bila hanya itu yang dihitung; rata-rata di luar 80–105 %
  isi karung ditolak). Hasilnya PERKIRAAN yang dipakai sebagai hitungan bila owner mengetuk PAKAI; selisihnya dibukukan seperti hitungan biasa dan dokumen
  `penyesuaianStok` membawa jejak `sampel` { karung, kg, isiKarung, rata }.
Alat uji: `uji_barang_masuk_baru.py` (178 pemeriksaan, kontrol 160).

## Barang masuk & mutu — Tahap 5 (owner 26 Nov 2026, cabang `fitur/barang-masuk-5` di atas Tahap 4; tanpa rules baru): piutang ke pemasok di neraca · semua barang masuk di tablet · catatan dicetak dari tanda terima
Owner: "Ya, buatkan pos piutang ke pemasok di neraca." · "Adakan juga di tablet." + "Semua tentang barang masuk adakan di tablet." · "Coba untuk catatan bisa
juga di cetak lewat tanda terima, tidak hanya melewati dokumen." Mesin beku tidak diubah.
- **Piutang ke pemasok (neraca)** — potongan `berikut` yang belum dipakai / uangnya belum diterima kini HARTA. Dihitung `piutangPemasokPada(sampai)` (toko.js) dan
  ditambahkan di SATU pintu, `ingatNeraca`: kolom `piutangPemasok`, `nPiutangPemasok`, dan `total` + pos itu. Semua pembaca ikut dari pintu itu: Laporan › Neraca
  (`neracaPada`: baris harta "Piutang ke pemasok", harta & kekayaan; juga saat kas dari hitungan tutup hari akhir bulan), Pondasi & Kuartal (lewat `aset`),
  Menu "toko ini kaya atau tidak", potret kunci bulan (`kpPotret`, kini lewat `ingatNeraca`), dan baris tutup buku (`barisBuku`, id `piutangP`). TANPA potongan
  menunggu objeknya PERSIS objek mesin (tidak ada kolom / baris baru) — neraca toko yang tidak punya potongan byte-sama dengan sebelumnya.
  **Per tanggal:** lahir = tanggal KEDATANGAN asalnya (sejak hari itu kg & nilai kedatangannya di buku sudah turun — stok per tanggal ikut turun); selesai = tanggal
  kedatangan yang memakainya, hari owner menyetujui usul dari tablet (`potonganPakai.disetujui`), atau hari uangnya dicatat diterima (`potongan[].dipakai`).
  **Tutup buku:** pos ini TIDAK menyeberang (kedatangannya diarsipkan) — gerbang g6 (`minusBuku`) tetap menyebut tiap potongan yang masih menunggu dan kalimatnya
  kini menyebut posnya; pakai dulu / catat uangnya diterima sebelum tahun dikunci.
- **Semua tentang barang masuk di tablet (Penjaga laci)** — sensus lembar owner vs lembar tablet, dan cara tiap selisih ditutup:
  | di lembar owner | di tablet sebelum Tahap 5 | sekarang |
  |---|---|---|
  | baris karung, isi karung bebas, klaim langsung (kg dipotong), tolak baris, timbang & sampel, mutu rinci, catatan bebas | ada | ada |
  | upah bongkar, ongkos kirim, bayar supir | titipan ke owner | tetap titipan |
  | baris KEMASAN JADI | tidak ada | ADA — baris bal + satu `produksiKemasan` beli-jadi (create staf sudah dibuka rules sejak v3); paling banyak 8 baris kemasan per kedatangan (`MT_BATAS.kemasan`, kiriman terbesar 14 dari 20 pemeriksaan server — diukur `peta_akses`); modal per kemasan tidak ditampilkan di tablet |
  | catatan untuk pemasok (kurang / lebih / tertinggal / mutu) + cara klaim | hanya catatan bebas | ADA saat mencatat — kolom `catatanPemasok` & `klaim` (status "sudah disampaikan", nilai dari timbang) ikut tersimpan; "isi dari hasil timbang & cek mutu" satu ketukan |
  | memakai potongan yang menunggu | tidak ada | USUL — kolom `usulPakaiPotong` { rp, dari } di kedatangannya; bon dicatat PENUH; owner menyetujui di Koreksi kedatangan (`ptUsulPakai` → `susunSetujuPakaiPotong`: `potonganPakai` + satu bayar bon dari laci bertanggal HARI DISETUJUI + patokan laci + potongan; `susunLepasUsulPakai` = tidak dipakai) |
  | catatan & klaim belakangan, retur ke pemasok, koreksi, hapus kedatangan | tidak ada | USUL — lembar "Kedatangan tersimpan" (lembar tanda terima) punya kartu "Catatan & usul untuk owner": `mtSusunUsul` menulis SATU kabar barang masuk (`persetujuan`, tindakan `barangMasuk`, bentuk rules v15) berkolom `usul` { jenis catatan / retur / koreksi / hapus, … }. Owner melihatnya di Koreksi kedatangan (kartu "Usul dari tablet"): usul catatan / retur MENGISI lembarnya (`mtDrafDariUsul`), owner memeriksa lalu menyimpan sendiri — kiriman itu sekaligus menandai usulnya "sudah diperiksa" |
  | tanda terima + cetak catatan pemasok | tanda terima | 28 Nov: catatan ikut di kedua lembar tanda terima (lihat bawah) |
  | tanggal datang, tunai / bon, kelas & varian merek baru, uang kembali ke laci / rekening, potong bon membukukan, patokan kas, hapus, Atur (isi karung, ambang mutu, batas HPP) | owner saja | TETAP owner (keputusan owner 22 Nov: tablet selalu bon bertanggal hari ini, uang lewat titipan, koreksi / hapus oleh owner) |
  Akun tablet tidak pernah menulis kedatangan yang SUDAH tersimpan, `pengaturan/titikKas`, atau bayar bon — karena itu tidak ada rules baru. `akses.js`: pasangan
  beli-jadi kedatangan tablet dihitung tindakan KEDATANGAN (bukan adukan), jadi Penjaga laci yang kisi adukannya "tidak boleh" tetap bisa mencatat kemasan jadi.
- ~~Catatan untuk pemasok dicetak dari kartu tanda terima~~ — **DIGANTI 28 Nov 2026** (owner: "Fitur cetak catatan barang masuk hapus … cetak 2 lembar … ada
  catatannya"): tombol "CETAK CATATAN PEMASOK" dan `tbmGarisCatatan` DIHAPUS. Catatan yang DITULIS toko ikut tercetak di KEDUA lembar tanda terima & teks
  WhatsApp-nya — lihat bagian "Tanda terima 2 lembar berlogo (28 Nov 2026)" di bawah. Surat berkop tetap di Laporan › Dokumen › Dokumen kecil (`cpIsiSurat`).
Alat uji: `uji_barang_masuk_baru.py` (185 pemeriksaan, kontrol 174), `uji_masuk_tablet.py` (88, kontrol 47), `uji_terima_barang.py` (145, kontrol 47),
`peta_akses.py` (jalur `susunSetujuPakaiPotong` & `susunLepasUsulPakai` terdaftar; kiriman tablet terbesar diukur). Belum dicoba: menyimpan ke data toko, cetak di
printer sungguhan, push kabar usul di HP owner.

## Barang masuk & mutu — Tahap 6 (owner 25 Nov 2026, cabang `fitur/barang-masuk-6` di atas Tahap 5): stok ikut hasil timbang · "50 kg hanya tampilan"
Owner: "Ya, stok ikut timbang. Jadi 50 kg hanya tampilan saja … termasuk ketika jual ke customer." Empat keputusan (AskUserQuestion 25 Nov): karung terlama
dulu (FIFO per kedatangan, bukan rata-rata) · wajib timbang / sampel · kedatangan 25 Nov dibetulkan jadi kg timbang · timbang LEBIH ikut menaikkan stok. Uang ke
pemasok tetap sesuai nota; adukan tetap memotong kg yang diketik. Mesin beku tidak diubah, tanpa rules baru. Sensus dampak: catatan sesi `tahap6-sensus-stok-ikut-timbang.md`.
- **Bentuk baris kedatangan baru** — `kgTerima` = kg hasil timbang yang dibukukan (timbang seluruh baris, atau perkiraan sampel rata-rata × jumlah karung) = TANDA
  baris "ikut timbang". `totalKg` (dibaca mesin: stok & modal) = `kgTerima − kgRetur`; `subtotalHarga` (bon / belanja tunai) = (jumlah × isi karung − `kgPotong`) ×
  harga — TIDAK ikut timbang, jadi modal per kg = (nilai nota + bongkar) ÷ kg timbang (naik bila kurang, turun bila lebih). Kedatangan yang ikut timbang tetap
  ikut timbang saat dikoreksi (`drafDariKedatangan().ikutTimbang` = ada baris ber-`kgTerima`); kedatangan LAMA tanpa `kgTerima` tetap rumus lama persis.
- **Wajib timbang** — `susunSimpanMasuk` (satu pintu owner & tablet `mtSusunSimpan`) menolak baris karung kedatangan ikut timbang yang belum ditimbang / disampel
  (`hitungMasuk().ikutTimbang.belum`, kalimat menyebut barisnya). Baris ditolak & kemasan jadi tidak ditimbang. Batas wajar 80–105 % kg nota (`CS_BATAS`, sama
  dengan sampel opname) — di luar itu = salah ketik (berat satu karung diketik sebagai berat seluruh sampel). Lembar owner & tablet: isian timbang selalu terbuka
  bertanda WAJIB; kartu Jumlah: "nota X kg → dibukukan Y kg (kurang / lebih …). Uang tetap sesuai nota".
- **Klaim & retur pada baris ikut timbang** (`hitungPotong` / `susunPotong`): klaim belakangan (bon dipotong / uang kembali / dipotong di pembelian berikutnya)
  = UANG saja turun — stoknya sudah dari timbang ("Stok tidak berubah"); retur ke pemasok = uang DAN stok turun (`kgRetur` bertambah). Baris lama: rumus Tahap 2 (kg
  buku & uang turun bersama). Klaim langsung saat datang (`kgPotong` di lembar) = uang dipotong; stok tetap hasil timbang.
- **Berat asli karung** — modul daun `baru/js/layar/berat-asli-logika.js` (hanya membaca data/toko.js). Lapisan per nama buku = baris kedatangan (+ karung utuh
  hasil adukan, faktor 1) diurut tanggal lalu id — sama dengan lapisan modal FIFO mesin. Faktor baris = kgTerima ÷ (jumlah × isi karung). Sisa buku S kg = S kg
  TERAKHIR jejeran (yang keluar selalu yang terlama); n karung "50 kg" yang keluar berikutnya = kg nominal n × 50 diambil dari depan, tiap bagian lapisan ×
  faktornya (karung yang menyeberang dua kedatangan memakai keduanya sebanding). Buku TANPA baris ikut timbang (`baAda` = false) → semua pembaca memakai angka lama
  persis (byte-sama: ASAP GLOBAL cadangan 25 Nov tetap BYTE-SAMA).
- **Jual** (`jual-logika.js`): baris keranjang karung = berat asli sesudah yang dipegang keranjang & struk parkir (`kgDipegangKarung`); saat nota DICATAT
  (`pecahItemsWadah`, juga rinci karcis) kg pastinya dihitung ulang berurutan dari depan buku (struk parkir belum mengambil apa pun) + modalnya (FIFO membaca kg baru;
  saklar mati = modal per kg × kg). Label, harga per karung, struk, riwayat tetap "50 kg" (`beratKarungAcuan`). Sisa karung di rak & langit-langit keranjang =
  `baMaksKarung` (15 karung 49,8 kg = 15, bukan 14,5). Retur dengan nota: pecahan karung dari berat asli nota itu; retur tanpa nota: berat asli karung yang terakhir
  keluar (`baKgKembali`).
- **Hitungan karung lain**: tumpukan gudang (`tumpukanGudang().karung`: Cocokkan, Stok › Tempat, lokasi) = karung terbaru (`baKarungTumpukan`); Cocokkan › Tumpukan
  tanpa sampel = karung utuh × berat asli karung terbaru (`ccSampel(isi, merk)` → `kg` asli, `kgNota` nominal; sampel tetap mengalahkan); tanda terima menulis
  "jumlah × isi = kg nota" + "hasil timbang (dibukukan) Y kg"; surat pemasok membandingkan timbang dengan kg nota (jumlah × isi).
- **Pembetulan kedatangan lama** (`hitungBetulTimbang` / `calonBetulTimbang` / `susunBetulTimbang`, owner saja, dua ketukan): kartu "Stok ikut timbang ·
  kedatangan lama yang bukunya masih ikut nota" di lembar Barang masuk (dan di Koreksi kedatangan itu) — pratinjau per baris: nota, buku lama → baru, modal per kg
  lama → baru, sisa buku sekarang → sesudah, uang tetap. Jalannya koreksi kedatangan (`susunSimpanMasuk`, semua penjaga) dengan draf ikut timbang; jejak `betulTimbang`
  + riwayat koreksi. Nota jual yang sudah tercatat TIDAK diubah. Ditolak: sudah ikut timbang, punya retur ke pemasok (kg retur lama tercampur klaim), baris tanpa
  timbang, bulan terkunci, uang berubah. Asap cadangan 25 Nov (kedatangan tunai 7 baris bertimbang sampel): buku turun 15,4 kg, uang & nota jual tidak berubah.
- **Tidak diubah (dicatat)**: kasir darurat (`kasir-darurat-nominal.html`) tetap memotong 50 kg per karung (mengubahnya = rantai versi sw-kasir); karung yang dibuka
  ke belakang wadah (kolam karung, `kg: berat`) tetap 50 / 25 kg — selisih ≤ 0,2 kg per karung muncul di Cocokkan / susut wadah. Adukan memotong kg yang diketik.
- **Saldo pembuka tutup buku membawa berat asli** (owner 25 Nov 2026, pilihan "bawa berat asli"; cabang `fitur/tutup-buku-berat-asli` di atas Tahap 6). Dulu
  `pembukaBuku` menulis satu baris per buku (`totalKg` = sisa 31 Des) tanpa tanda timbang → sesudah tutup buku semua karung sisa dianggap 50 kg lagi (karung terakhir
  tiap buku nyangkut ½ sampai Cocokkan). Sekarang baris utama buku yang sisanya berasal dari kedatangan ikut timbang membawa `beratAsli` = [{ kg, faktor, dari }]
  — sisa 31 Des sebagai potongan lapisan TERLAMA dulu (`baSisaPada`: lapisan bertanggal ≤ 31 Des saja, cara potong = `baAntre`, potongan berfaktor sama digabung,
  `dari` = tanggal kedatangan asal, ikut terbawa ke tahun-tahun berikutnya). Potongan pertama boleh membawa `keluar` = faktor karung yang terakhir keluar sebelum
  tutup buku (retur tanpa nota sesudah ritual tetap memakai berat karung kedatangan sebelumnya — sisa yang tepat di batas kedatangan). `baLapisan` memecah baris itu
  jadi lapisan per potongan — HANYA di batch `tutupBuku` dan hanya bila Σ kg potongan = `totalKg` (± 0,01); selain itu satu lapisan faktor 1. Kolom baris yang lain
  (kg, karung, modal, rupiah, tanda buku) TIDAK berubah, mesin & modal FIFO tidak membaca kolom baru, `ringkasPembuka` (berita acara) tidak menyalinnya, katalog kasir
  tidak membacanya, rules tidak berubah (baris batch owner tidak diperiksa kolomnya). Buku tanpa kedatangan ikut timbang: baris PERSIS seperti dulu (cadangan 25 Nov:
  dokumen pembuka BYTE-SAMA dengan kode Tahap 6; sesudah pembetulan 25 Nov disimulasikan: 7 baris membawa `beratAsli`, tanpa kolom itu byte-sama).
  Batas yang diketahui: karung yang dihitung Cocokkan MELEBIHI buku (karung asal tak dikenal) sesudah tutup buku berfaktor potongan pertama, bukan kedatangan lama
  yang sudah diarsip (sebelum ritual: kedatangan terlama). Modal FIFO karung sisa: lihat butir berikut (dulu "temuan terpisah", sekarang dibangun).
  Uji: `uji_tutup_buku_bertahap.py` S-BERAT (tangan: 5 buku, ritual penuh, sebelum = sesudah untuk karung berikutnya, n karung, langit-langit, retur tanpa nota,
  tumpukan, rak Jual; tahun berikutnya; potongan rusak diabaikan) + 9 kontrol; ASAP SIAP 2027 membandingkan berat asli tiap buku dan menambah jalur "sesudah
  pembetulan timbang 25 Nov" (`--asap=`).
- **Saldo pembuka membawa modal FIFO per kedatangan & nilai apa adanya** (owner 25 Nov 2026, dua kotak pilihan: "bangun per kedatangan" — bukan "ritual
  sebelum jualan Januari" / "biarkan" — lalu "simpan apa adanya"; cabang `fitur/tutup-buku-modal-lapisan` di atas `fitur/tutup-buku-berat-asli`). Dulu sisa buku
  31 Des ditulis SATU baris bernilai rata-rata FIFO yang dibulatkan ke rupiah: nota Januari yang tercatat SEBELUM ritual memotong modal kedatangan terlama, tapi
  sesudah ritual sisa yang sama dinilai rata-rata → "periksa ulang" Stok beras TIDAK SAMA dan nota Januari sesudah ritual dimodali rata-rata (bukan terlama); dan
  pembulatan rupiah per buku menggeser modal per kg sepersekian rupiah sehingga pembulatan per merek loncat Rp1 begitu ada nota Januari (terlihat juga di buku
  bermodal tunggal). Sekarang (`tutup-buku-logika.js`, mesin & rules TIDAK berubah):
  - `bkIrisanModal(st)` = sisa buku pada 31 Des sebagai irisan lapisan modal mesin (posKeluar … ujung jejeran, rupiah cara `mfIrisan`; sisa melebihi jejeran =
    lapisan pertama; irisan bersebelahan bermodal sama digabung). Buku FIFO dengan > 1 irisan ditulis SATU BARIS PER IRISAN, terlama dulu — mesin sudah membaca
    tiap baris batch sebagai lapisan sendiri (tanggal & id batch sama, urutan baris dipertahankan) dan menilai baris dari `subtotalHarga ÷ totalKg`. Karung
    (`jumlahKarung`) dibawa baris pertama saja (Σ = dulu); `hargaPerKg` tetap rata-rata buku di semua baris (harga beli terakhir di layar tidak bergeser); berat asli
    dibagi per irisan (`bkPotongBerat`, Σ potongan = kg baris, `keluar` hanya di potongan pertama baris pertama).
  - `subtotalHarga` = nilai sisa APA ADANYA (rupiah pecahan, seperti `hppPerUnit` kemasan) untuk SEMUA buku → modal per kg sesudah ritual = sebelum ritual persis.
    Rupiah tetap dibulatkan PER MEREK saat dijumlah: `barisBuku` (sudah) dan `sesudahDariPembuka` (sekarang per merek, langkah 4 & kartu pemeriksaan sesudah);
    baris lama yang sudah bulat memberi jumlah yang sama persis.
  - `ringkasPembuka` (berita acara) menggabung irisan berurutan satu buku jadi satu baris (kg dijumlah) — kartu pemeriksaan sesudah menghitung karung di rak &
    tanda buku per buku seperti dulu.
  Bukti: S-MODAL kotak pasir (saklar FIFO menyala; 3 buku: tiga irisan, satu modal berpecahan, irisan modal ≠ potongan berat; nota & kedatangan Januari sebelum
  ritual) — hitungan tangan, langkah 4 & periksa ulang SAMA, per merek kg / rupiah / modal 50 & 120 kg berikutnya / berat karung berikutnya sebelum = sesudah, + 10
  kontrol. ASAP cadangan 25 Nov: 6 jalur LULUS, termasuk dua jalur baru "nota Januari tiruan sebelum ritual" (sebelumnya periksa ulang TIDAK SAMA); dokumen pembuka
  dibanding kode lama: dokumen selain batch beras & ringkasan berita acara byte-sama, langkah 4 sama, beberapa buku jadi 2 baris (Σ kg, rupiah dibulatkan, karung &
  harga per kg = baris lama), baris tunggal hanya berbeda pecahan rupiah (< Rp0,5).
  Batas yang diketahui (bukan dari perubahan ini): (1) saklar FIFO MATI (rata-rata) + kedatangan Januari sebelum ritual → periksa ulang bisa beda: rata-rata sejak
  awal tidak bisa dibawa satu saldo pembuka (kotak pasir S-BERAT dengan modal per kg beda = Rp5.085 — dulu dikira FIFO; toko FIFO menyala sejak Okt). (2) kedatangan
  BERTANGGAL 1 Jan yang dicatat sebelum ritual: id-nya lebih kecil dari batch pembuka (id = jam ritual), jadi mesin & berat asli mengurutkannya di DEPAN sisa tahun
  lalu → periksa ulang beda. Keduanya hilang bila ritual dikerjakan 1 Jan dini hari sebelum catatan Januari apa pun (keputusan K3, 9 Okt).
Alat uji: `uji_barang_masuk_baru.py` (212, kontrol 201 — skenario Tahap 1–5 ditimbang "pas" lewat `bundel_baru.TIMBANG_PAS`), `uji_masuk_tablet.py` (93, kontrol 50),
`uji_jual_baru.py` (473, kontrol 260), `uji_terima_barang.py` (147, kontrol 49), uji lain yang menyimpan kedatangan memakai `bundel_baru.TIMBANG_PAS`;
`peta_akses.py` (`susunBetulTimbang` terdaftar). Belum dicoba: menyimpan ke data toko, kasir darurat, cetak tanda terima di printer sungguhan.

## Paket Susut + HPP & harga minimum (owner 26 Nov 2026, cabang `claude/susut-hpp-minimum-a8e4fe`; tanpa rules baru, mesin beku tidak diubah)

Dari sensus ulang 26 Nov bagian 1c: Susut (A8 A40 A41 A71 A72 A73 A128 A135) + HPP & harga minimum (A11 A64 A65 A66 A97 A98). Logika di
`baru/js/layar/susut-harga-logika.js` (awalan `sh`, hanya membaca; satu-satunya tulisan = setelan `aturanToko/hargaMinimum`), dijaga `alat-uji/uji_susut_harga.py`
(kotak pasir + `--kontrol` + asap cadangan toko).

**Keputusan owner (AskUserQuestion 26 Nov 2026):** target susut se-toko = susut 3 bulan selesai yang tercatat, DIGABUNG (Σ kg hilang ÷ Σ kg keluar + hilang),
sampai owner mengetik angka; ambang per merek kuning 0,5 % · merah 1 %; penyebut susut % tetap "beras yang keluar"; harga minimum = modal + biaya toko per kg
(3 bulan selesai, digabung) + target laba per kg (bawaan 0 = impas), di bawahnya DITANDAI saja; alarm HET bawaan Rp500/kg. Semua angka = setelan owner.

- **Setelan susut** ada di dokumen yang sama dengan kartu Per merek (`aturanToko/merekLaporan`): `ambangSusutPersen` = merah (sudah ada), `ambangSelidikPersen` =
  kuning (≤ merah; dokumen lama tanpa kolom ini = min(0,5, merah)), `targetSusutPersen` (null = terukur). `lpJadiMerek` memberi `selidik` (kuning, bukan merah).
- **Satu pengumpul per merek** `lpKumpulMerek` (dulu badan `merekBulan`) dipakai `merekBulan` DAN `susutRentang` — susut mingguan tidak mungkin beda rumus.
  `susutRentang` punya penjaga: Σ selisih semua kelompok = Σ `barisSusutStok` rentang itu.
- **Alami vs operasional (A71):** Cocokkan › Tumpukan bersampel menyimpan `sampel.alamiKg` = berat karung yang dihitung menurut sampel − menurut buku (berat asli
  kedatangan bila ikut timbang). Bertanda, TIDAK dijepit; operasional = selisih − alami. Sampel lama tanpa kolom ini = `nSampelLama` (seluruhnya operasional).
- **Opname penuh (A135):** hitungan tumpukan & kemasan yang COCOK PERSIS kini ditulis (`selisihKg`/`selisihUnit` 0, `nilaiRp` 0, `cocokPersis: true`) — jejak
  "sudah dihitung"; `barisSusutStok` melewati Rp0, stok tidak bergerak. Kantong & bahan yang cocok persis tetap tidak ditulis. Akibat sampingan yang benar: hitungan
  cocok persis kini juga menuntaskan tanda "perlu dicocokkan" nota / takar (dulu hanya hitungan berselisih).
- **Per pemasok (A73):** tiap baris susut beras dibagi ke kedatangan yang masih di tumpukan saat dihitung (buku sebelum dihitung `kgSistem` = kedatangan TERBARU
  sampai tanggal itu, mundur sampai tertutup; karung terlama sudah keluar dulu). Buku tanpa kedatangan = kelompok sendiri. Σ pemasok = Σ baris, persis.
- **Harga minimum (A97) & HET (A98):** `shMinimumKatalog` (tampil / terbit), `shDekatHet` (≥ HET = lewat, ≥ HET − jarak = dekat). Susut TIDAK masuk minimum —
  hanya angka bantu "HPP layak jual" = modal ÷ (1 − target susut) (A64). Biaya per kg dari `kbBiayaKgBulan` (kendali-biaya, biaya toko tanpa susut & hapus buku).
- **Kalkulator sebelum beli (A65 · A66):** Harga & Pemasok › Belanja, kartu "Hitung sebelum beli" — modal per kg dibagi kg TIMBANG kalau diisi, modal per karung,
  impas, untung di HET / harga jual rencana. Tidak menulis apa pun (`hb` = isian layar).
- **HPP periode (A11):** Laporan › Bulanan — nilai stok awal (neraca hari sebelumnya) + pembelian + stok yang dicatat + beli kantong & bahan + upah adukan − nilai
  stok akhir, dibanding HPP nota + susut. Pembanding, bukan angka laba: bedanya (stok dinilai ulang dengan modal rata-rata terbaru, nota tanpa modal, koreksi
  modal) disebut. Uji: harga beli tetap → beda 0 persis.
- Layar: Laporan › Laba (kartu Susut: target, tren 6 bulan bergaris target, alami vs operasional, opname bulan ini, per pemasok 3 bulan; Per merek: pita kuning &
  Atur target/kuning/merah), Laporan › Mingguan (susut per merek sementara), Laporan › Bulanan (HPP periode), Harga › Katalog (kartu Harga minimum & HET, baris
  di lembar ubah, peringatan sebelum terbit), Dasbor › Mutu usaha (susut vs target + merah/kuning, opname, harga di bawah minimum, dekat HET).

## Kas & rekening + bon pelanggan eceran (owner 26 Nov 2026, sensus ulang 26 Nov bagian 1c; cabang `claude/kas-rekening-bon-eceran-965f73`; tanpa rules baru)
Keputusan owner (satu AskUserQuestion 26 Nov): kas kecil = **batas + tanda nota + foto nota, wajib/tidaknya foto setelan owner**; cocok rekening = **centang per baris DAN
unggah berkas, bentuknya diatur sendiri** ("agar gua tidak perlu ngoding lagi"), nama bank di layar → **"rekening usaha"**; setor = **ingatkan bila brankas lewat batas**;
bon eceran = **paket saran** (jatuh tempo per nota, hari tagih Sabtu, syarat bon baru). Mesin beku (`beku.js`, `pembantu.js`) TIDAK diubah; `firestore.rules` TIDAK diubah.
- **Kas kecil (A37)** — `uang-logika.js` `aturKasKecil` / `ksKena` / `ksPeriksa` / `ksHari` / `ksNotaKurang` / `susunAturKasKecil` / `susunTandaNota`. Kas kecil = uang keluar
  untuk toko / karyawan dari LACI (catat sendiri & titipan tablet); bukan: dompet owner, brankas, rekening, amplop, catatan otomatis (MDR, admin, tutup hari), tagihan
  "(bulanan)". Setelan di `aturanToko/uangKeluar.kasKecil` (bawaan per catatan 150.000 · sehari 300.000 · nota mulai 50.000 · foto tidak wajib; 0 = mati) — penyimpan
  aturan uang keluar & kas kecil saling MEMBAWA kolom. Lewat batas = alasan wajib (`alasanKasKecil`); ≥ notaMin = pilih "ada nota" / "tanpa nota + alasan" (`nota`,
  `alasanNota`); foto wajib = nota "ada" baru tersimpan bila fotonya ikut. Foto = koleksi `fotoBon` yang sudah ada (owner saja), `idBon` = `'uk-' + id catatan`, ditulis
  DULU (id catatan dipesan layar, `D.idDok`), baru catatannya (`fotoNota: [id foto]`) — catatan yang menyebut foto selalu punya foto. Tablet belum bisa mengirim foto:
  titipan tablet ditandai (lewat batas merah sebelum disetujui; sesudahnya "nota belum ditandai" sampai owner menandai / memfoto di Uang › Uang keluar › Hari ini).
  Dasbor & hero Uang keluar: kas kecil hari ini, sisa, catatan yang notanya belum beres. Urung 90 detik tidak menghapus fotonya (foto yatim owner, tidak terbaca di mana pun).
- **Setor ke bank (A84)** — `aturPindah` + `setorBatas` (bawaan 20.000.000) & `setorSisa` (bawaan 10.000.000), `susunAturPindah` kini MEMBAWA kolom lama, `ugSetor`,
  rutin "Setor ke bank" (`rutinPindah`, brankas → rekening, alasan "Setor ke bank", tanpa biaya admin — pakai Pindah uang biasa bila ada admin). Pengingat `setor`
  (jatuh hari ini, hanya bila brankas > batas) & Dasbor.
- **Buku kas harian semua tempat (A55)** — `kas-rekening-logika.js` `khPatokan` / `khPosisi` / `khSusulan` / `khGerakHari` / `khBukuHari`, kartu Laporan › Harian
  `data-k="buku-tempat"`, Dasbor "awal hari → sekarang". Posisi akhir hari = patokan terbaru pada/sebelum hari itu (kolom `titik` tutupHari atau titik kas; terbaru
  menang) + `saldoKantong(iso, patokan)` + catatan bertanggal hari patokan yang dicatat sesudah patokan dipasang (gerakan kas, amplop, pindah; aturan `ugSesudahTitik`).
  Per tempat: awal (akhir kemarin) + masuk − keluar ± pindah + **beda** = akhir — beda = hitungan tutup hari (laci: = selisih laci) / patokan disetel ulang, disebut.
  Hari ini: empat tempat tanpa catatan susulan = kas mesin (`cocokMesin`). Tidak dibangun: hitung fisik brankas & amplop di Tutup hari (ritual tidak diubah).
- **Cocok rekening (A35 · A134 · B86 · B128)** — keluarga baru **Uang › Rekening** (`gambarRekening`), logika `cr*` di `kas-rekening-logika.js`. `crBaris(dari, sampai)`
  = semua uang lewat rekening dari sumber yang sama dengan `saldoKantong` (gerakan kas bertempat rekening + pindah uang + amplop berlawan rekening); penjualan
  QRIS / transfer satu NOTA = satu baris; Σ baris = gerakan rekening (penjaga identitas di uji). Centang "ada di mutasi" per baris (tangan atau dari berkas) →
  `aturanToko/cocokRek-YYYY-MM.cek` (satu dokumen per bulan tanggal barisnya; centang lain dibawa). Berkas mutasi (`crBacaMutasi`): CSV / TSV berkepala (kolom ditebak
  dari nama kepala & isinya; owner memilih kolom tanggal / keterangan / nominal atau masuk & keluar / DB-CR / saldo, urutan tanggal, desimal) atau teks tempelan
  (disalin dari PDF: tanggal di depan, angka sebelum saldo, DB/CR); PDF tidak dibaca langsung. Bentuk berkas diingat per tanda kepala (`crSusunBentuk`, paling banyak 8,
  di `aturanToko/rekening.bentuk`). Isi berkas TIDAK disimpan. `crCocokkan`: persis (arah sama, rupiah ≤ toleransi, hari ≤ toleransi; terdekat) lalu QRIS GABUNG
  (pencairan GoPay Merchant = Σ QRIS satu hari, atau Σ itu − potongan QRIS yang tercatat hari itu). Cocok saldo (`crHitungHasil` / `crSusunHasil`): bank − buku =
  penjelasan yang dibawa (UK-7: bawaan + penjelasan cocok sebelumnya, kecuali jenis sementara "Belum dicatat di buku" — BUKAN sisanya; hitungan rekening
  lewat Catat isi rekening yang lebih akhir dari cocok itu = pangkal baru, bawaan 0, penjelasan bertanggal sebelumnya disebut terserap — `crPangkal`; cocok sebelumnya = `crSemuaHasil` terbaru menurut tanggal cocok, tanggal yang sama menurut urutan simpan di dokumen — `hasil` yang berlaku, lalu `riwayatHasil` — BUKAN jam simpan: cocok yang diulang esok pagi tetap yang terakhir) + Σ baris mutasi yang tidak ada di buku (penjelasan berjenis: uang pribadi owner, biaya bank, … daftar owner) − Σ baris buku yang belum
  dicek → sisa = belum terjelaskan. Hasil DISIMPAN di dokumen bulan itu (`hasil`, hasil lama turun ke `riwayatHasil` ≤ 5); **titik kas TIDAK ditulis** (yang mau
  menyetel buku: Pindah uang › Catat isi rekening). Pengingat `rekening` (bulan lalu belum dicocokkan · akhir bulan ini), Dasbor "N transaksi belum dicek · terakhir
  dicocokkan". Setelan `aturanToko/rekening` (toleransi hari 3, rupiah 0, jenis penjelasan) ikut riwayat setelan; `cocokRek-` DILEWATI riwayat setelan (`RSD_LEWAT_AWALAN`).
  Teks layar "mutasi bluBCA" (Tutup hari, Jual) → "mutasi rekening usaha".
- **Piutang per nota (B29 · B30 · B31)** — `bon-logika.js` `pnTempo` / `pnStatus` / `pnNota` / `pnRingkas`, tab **Pelanggan › Bon › Jatuh tempo**, Dasbor "per nota".
  Sisa mesin tiap orang dibagi ke nota terbukanya lewat `rincianBelumLunas` (pembagian buku bon yang sama); jatuh tempo: faktur → jatuh tempo faktur; nota bon lain →
  tanggal + tempo kartu, kosong = "waktunya ditagih" (`tagihHari`, bawaan 14 — angka yang sama dengan status "waktunya ditagih"); saldo awal = satu nota. Kelompok lewat ·
  hari ini · 7 hari ke depan (besok … +6) · belum · tanpa tanggal MENUTUP ke total bon mesin; kalau satu orang tidak menutup, `tidakMenutup` + pita merah. Lewat dibagi
  umur keterlambatan memakai batas kelompok umur owner. `umurHari` mesin tidak disentuh. Batas: sesudah tutup buku bon tahun lalu terbaca SATU nota bertanggal bon
  tertua orang itu (saldo pembuka `marginBon` tidak membawa tanggal tiap bon).
- **Hari tagih tetap (A105)** — `aturPelanggan().hariTagih` (Senin = 0 … Minggu = 6, -1 = mati, bawaan Sabtu), `pnHariTagih`: hari itu Papan tagih membuka "Tagih hari ini"
  (nota jatuh tempo sampai hari itu + janji yang lewat / jatuh hari itu); hari lain = hari tagih berikutnya + siapa saja. Pengingat `tagih` (ke Owner & Ben).
- **Syarat bon baru (A101)** — `faktur-logika.js` `fkSyaratAtur` / `fkSyaratBon` / `fkMundurBulan`, dipanggil `kunciKr1` (jual-logika) sesudah "terdaftar": langganan ≥
  `syaratBulan` bulan sejak catatan pertama (belanja, saldo awal bon, pembayaran) DAN ≥ `syaratNota` nota dalam `syaratHari` hari (bawaan 1 · 2 · 90; 0 = syarat itu mati). Batas kredit yang diisi owner di
  kartu = lolos. Tidak lolos = gerbang kredit B2 yang sama (karyawan minta izin, owner dua ketukan). Lintas tutup buku: belanja pertama & hari belanja ≤ 31 Des dari
  ringkasan tahun yang diarsip (`ringkasArsip().pelanggan.hari` & `kredit.hari`, satu nota per hari). Kasir darurat tidak ditahan (sama dengan stop bon).
- Setelan Pelanggan › Atur: hari tagih (pilih hari / mati) & tiga angka syarat — `susunAturPelanggan` menyimpannya (batas sah). Pengingat baru `setor`, `rekening`,
  `tagih` (SS_JENIS_PENGINGAT, hari sebelum diatur owner); setor & rekening dihitung `khSumberPengingat` dan diteruskan app.js lewat `lokal.uang` (pola `lokal.pajak`).
Alat uji: `uji_kas_rekening.py` (kotak pasir + kontrol + asap cadangan), `uji_bon_eceran.py` (kotak pasir + kontrol + asap), `peta_akses.py` (`susunTandaNota`),
`uji_isian_lokal.py` (`crBerkas` bukan isian), `uji_menu_baru.py` (hari tagih dimatikan di kotaknya). Belum dicoba di data toko: menyimpan setelan & centang ke
Firestore sungguhan, foto nota dari HP owner, berkas mutasi asli dari bank.

## Banding pemasok (owner 26 Nov 2026) — sensus ulang 1c: A6 · A18 · A19 · A95 · A129 · A137; cabang `claude/banding-pemasok-9396fc`; RULES v21

Keputusan owner (satu AskUserQuestion, 26 Nov 2026): harga tawaran & acuan dicatat **owner + Ben lewat usul** (rules v21) · pengingat **Jumat** (harga ≥ N pemasok
minggu ini, sebelum belanja Senin) & **tanggal 1** (banding bulan lalu) · layak jual **plus susut gudang dan plus potongan mutu Rp** · acuan **ketik manual + coba
tarik otomatis**. Angka kebijakan (N pemasok, hari, tanggal, potongan mutu per tanda, daftar sumber, wilayah) = setelan `aturanToko/bandingPemasok` (lembar Atur).

- **Hitungan — `baru/js/layar/banding-pemasok-logika.js` (awalan bd, baca saja).** Satu baris = satu merek satu kedatangan (`bdBaris`): nilai & porsi bongkar +
  ongkir = mesin `hitungHppMerkDalamBatch`; kg diterima = kg buku (baris ikut timbang) · hasil timbang / sampel − kg retur (baris lama) · kg nota bila belum
  ditimbang (disebut "nota"). Modal sampai toko = (nilai + bongkar) ÷ kg diterima; pecahan nota + bongkar & ongkir + timbang MENUTUP (sisa pembulatan di
  bagian terakhir, `bdTutup`). Layak jual = (modal + potongan mutu) ÷ (kg × (1 − susut gudang pemasok)) — susut = `shSusutPemasok` 3 bulan (#214), potongan mutu
  = Rp/kg owner × tanda AWAS `tmBaris.tanda` (stok-catat, ditambah paket ini — satu penilai ambang). Harga tawaran = PERKIRAAN (ongkir tidak disebut → rata-rata
  toko, bongkar rata-rata toko, susut rata-rata toko; mutu belum diketahui). Banding per KELAS (`hetUnit`). Penjaga: Σ modal baris + bagian lewat (bal / tanpa kg)
  = nilai kedatangan bulan itu di sapuan Bon pemasok (`daftarPemasok`). `bdBulan` (A95 urutan + hemat), `bdMinggu` (A129 berjajar + tanggal), `bdRapor` (A137:
  timbang = `rekapTimbangMutu`, retur/tolak/klaim = `cpBaca`, susut, lama kirim, tawaran), `bdAcuan` (A19 terbaru per sumber × tingkat × mutu vs modal kelas HET
  30 hari), `bdTren` (A6, 6 bulan), `bdCalon`, `bdRingkas`.
- **Catatan — `baru/js/layar/banding-catat-logika.js` (awalan bc, modul DAUN: toko.js + pembantu + format).** Satu penjaga isian `bcBacaIsi` untuk owner, tablet,
  dan saat menyetujui usul (harga rupiah bulat 1.000–100.000 per kg, pecahan DITOLAK; tanggal ≤ hari ini & ≤ 62 hari lalu). Simpan TANPA koleksi baru:
  `aturanToko/banding-YYYY-MM` { entri[], dibanding } (bulan = bulan tanggal harga; catatan, dilewati riwayat setelan — `RSD_LEWAT_AWALAN`). Pengingat
  `bcSumberPengingat` dipanggil `ssSumberPengingat` (jenis `banding` & `bandingBulan`). Usul tablet `bcSusunUsul` → persetujuan `hargaBanding`; owner Setujui di
  papan Persetujuan → `bcPasangUsul` (catatan atas nama pengusul, `dariUsul`). Hasil tarik otomatis `bcTarik` = USULAN, owner Pakai satu per satu.
- **Layar.** Harga & Pemasok › keluarga keempat **Banding pemasok** (tab Minggu ini · Banding bulan · Rapor pemasok · Harga acuan · Tren modal; lembar + Harga
  tawaran / + Harga acuan / Atur; tandai bulan sudah dibanding). Menu › baris Banding pemasok. Tablet Penjaga laci: kartu "Harga dari pemasok lain"
  (`banding-panel.js`). Papan Persetujuan: usul tampil satu per satu (tidak ikut setujui sekaligus).
- **Rules v21** = v20 + `stafUsulBanding(['ben'])` di create `persetujuan` (bentuk: tindakan hargaBanding, menunggu, mintaUid penulis, jenis tawaran | acuan,
  harga bulat 1.000–100.000, kalimat 1–300, tanpa keputusan). Cermin perangkat `akses.js usulBandingSah`. Pembanding `firestore.rules.v20`, `periksa_rules.py`
  (kasus ★E1–★E19, kontrol), emulator bagian V21, `docs/uji-rules-v21.md`, sidik di `docs/prosedur-pulih-darurat.md`. **Owner menerbitkan v21 SEBELUM merge.**
- **Fungsi server** `tarikAcuan` (functions/index.js, Jumat 06.00 WIB) + `functions/acuan.js` (murni, diuji jsc): GET alamat publik Panel Harga Bapanas
  (`/front/harga-pangan-informasi`, dibaca dari kode halaman panel) → sisir JSON: objek bernama "beras premium/medium" (bukan SPHP/Bulog) + angka harga
  1.000–100.000 → `aturanToko/acuanTarik`. Bentuk jawaban TERLIHAT 26 Nov 2026 (`data[].name` · `today` = harga hari ini · `yesterday`/`yesterday_date` = kemarin,
  tidak dipakai · 0 = belum ada data): level 1 = produsen (nama "… Penggilingan"), 3 = eceran, 2 = pedagang besar (TEBAKAN — bernilai 0 hari itu, ditandai di layar).
  Gagal = status gagal + potongan jawaban. Dipasang owner lewat `functions/pasang.sh` (Cloud Shell; menyalakan Cloud Scheduler).
- Uji: `alat-uji/uji_banding_pemasok.py` (kotak pasir dua bundel: hitungan & sistem-logika, + statis, `--kontrol`, asap cadangan toko); `peta_akses.py --kiriman`
  mengukur usul tablet (2/20 access call).

## Paket Stok minus, label & kepatuhan (owner 26 Nov 2026, sensus ulang 1c; cabang `claude/stok-label-kepatuhan-a74880`; rules v22, mesin beku tidak diubah)

Tiga kelompok sensus ulang bagian 1c: **Stok minus & gudang** (B49 B50 B53 B54), **Label & kedaluwarsa** (A49 A62 A78), **Kepatuhan** (A16 A38 A45), plus permintaan
owner di tengah kerja: **"Oh iya adakan/pasang notifikasi"**. Dijaga `alat-uji/uji_gudang_label_patuh.py` (kotak pasir + statis + `--kontrol` + asap cadangan toko).

**Keputusan owner (satu AskUserQuestion 26 Nov 2026):** label kemasan adukan = **Lengkap** (merek, kelas mutu, berat bersih, nama & alamat toko, tanggal kemas,
"baik dipakai sebelum", QR toko; umur simpan bawaan 6 bulan, diatur owner) · label tanggal masuk tumpukan = **sesudah Barang masuk** (+ cetak ulang dari Jual ›
Label) · kalender = semua usulan + tambahan yang masuk akal (owner: "belum kepikiran … tambahkan isi apa saja yang perlu") · yang menandai "sudah dikerjakan" =
**Owner + Penjaga laci dari tablet** (rules v22).

- **Gudang — `baru/js/layar/gudang-logika.js` (awalan gd, BACA SAJA, tanpa sistem-logika).** `gdMinus` = buku minus dengan ambang yang SAMA dengan `minusBuku`
  (gerbang tutup buku: beras termasuk buku wadah ≤ −0,01 kg, kemasan & kantong < −0,001), rupiah = sisa × nilai per satuan neraca (`barisBuku`), urut terdalam,
  yang belum bisa dinilai di belakang, 10 teratas (B49 B50). **SBW-8 (8 Des 2026)**: daftar beras & kemasan minus kini SATU sumber `bukuMinusStok(sampai)`
  (toko.js; `MINUS_BERAS_KG` −0,01 · `MINUS_KEMASAN_UNIT` −0,001) — dibaca `gdMinus`, `minusBuku`, kalimat tolak Neraca (`neracaPada`), tombol "cocokkan stok"
  (`minusNeraca`), HPP periode (`shHppPeriode`) & Menu "kaya". Dulu Neraca memakai daftar mesin (sackMinus < −0,05 kg) sehingga buku −0,03 kg menahan tutup buku
  tetapi tidak disebut Neraca. Kantong minus tetap BUKAN alasan Neraca menolak; objek `neracaPada` & rupiahnya tidak berubah (ASAP GLOBAL byte-sama). `gdBuang(bulan)` = baris `merekBulan` (susut & selisih kurang/lebih) dikelompokkan per JENIS beras
  (`jenisUntukMerk`) + kantong & bahan + retur tidak layak jual (kg + taksiran modal `hppTaksiranRetur`, nasibnya di karantina); penjaga: Σ rupiah = "Susut &
  selisih stok" Laporan (B53). `gdTugas` = sepuluh jenis tugas terbuka dengan tujuan layarnya (kabar barang masuk menunggu, pesanan ke pemasok belum datang,
  pesanan pelanggan belum dikirim, antar di jalan/gagal, karantina, opname rutin, cek mingguan, wadah perlu diisi, buku minus, kemasan lewat/dekat); pindah antar
  lokasi = disebut tidak berlaku selama satu lokasi (B54). Setelan opname/cek gudang/lokasi dibaca langsung dari `aturanToko` (bentuk `ssAtur`), diuji sama dengan
  sumber pengingat sistem-logika.
- **Label & kedaluwarsa — `baru/js/layar/label-logika.js` (awalan lb).** Setelan `aturanToko/catatStok.label` { umurBulan, ambangHari, kedaluwarsa, kelas{kunci kemasan} }
  — dokumen yang SUDAH dibaca tablet; `susunAturLabel` menyalin catatStok utuh. TANPA kolom baru di dokumen adukan: "baik dipakai sebelum" = tanggal adukan +
  umur simpan (`lbTambahBulan`, akhir bulan dijepit). `lbRingkasKemasan` = lapisan adukan tersisa FIFO (yang laku = adukan terlama), lewat/dekat/aman, stok
  awal beli jadi = tanpa tanggal kemas (A62). `lbIsiKemasan` (A49) & `lbIsiTumpukan` (A78) = bentuk `tkIsiLabel` + `baris`. Alamat = kop struk (dibaca tablet).
  `escpos.js` `epSusunLabel`/`epTsplLabel` mencetak `baris` (TSPL: kanan QR, berhenti sebelum tepi bawah — label lengkap butuh stiker ≥ 40 mm); tanpa `baris` =
  byte lama persis (uji membandingkan dengan escpos.js sebelum paket ini). Panel `label-panel.js`: kartu label sesudah adukan (Stok › Adukan, rincian) & sesudah
  Barang masuk (di samping tanda terima); satu-satunya tulisan = kode label toko baru (`tandaKenal`, pintu Jual). Jual › Label & kartu › Buat label: kemasan =
  label lengkap + pilih tanggal kemas; karung = QR kasir atau label tanggal masuk per kedatangan; **Atur label** (owner).
- **Kepatuhan — `baru/js/layar/patuh-logika.js` (awalan pt).** Butir & bentuk usaha = `aturanToko/kepatuhan` (owner menulis; v22: Penjaga laci membaca). Bawaan
  `PT_BAWAAN`: SPT Tahunan (tanggal kosong = ikut bentuk usaha: orang pribadi 31 Mar, badan 30 Apr), cek HET / potongan QRIS / aturan pajak tiap tanggal 1 (A16;
  kuning bila terakhir dicek > 30 hari, belum pernah = kuning sesudah putaran pertamanya lewat), izin & legalitas (sekali, owner isi tanggal), periksa label tiap 3
  bulan, tera ulang timbangan, THR karyawan, tutup buku 31 Des. Putaran `ptPutaran`: yang terakhir jatuh (≥ `PT_MULAI` 26 Nov 2026) bila belum dikerjakan, selain itu
  berikutnya; bulanan/3 bulanan yang terlewat tidak menumpuk. Tanda = koleksi BARU `kepatuhanCek` (tambah-saja, `susunCentangPatuh`; lewat wajib catatan).
  `ptCocokPajak` (A45): bentuk usaha vs jenis WP profil pajak, PKP = PPN belum dicatat, belum dikonfirmasi ke KPP. Layar: Laporan › Pajak › kartu Kalender
  kepatuhan + Atur (`patuh-panel.js`); Menu › Pengingat → kartu "sudah dikerjakan" (owner & tablet Penjaga laci).
- **Notifikasi.** Pengingat (`SS_JENIS_PENGINGAT` + `patuh`, `kemasan`, `minus`; hari sebelum dibawa sumbernya) — sumbernya dihitung modulnya dan diteruskan app.js
  lewat `lokal.patuh` / `lokal.gudang`. **Lonceng**: pengingat ketiga jenis itu yang sudah jatuh (lewat & hari ini) masuk sebagai kabar `pg|…` untuk orang yang
  diingatkan (owner semuanya) — `kbLonceng(…, pengingat)`; "Buka" → Menu › Pengingat. **Push pagi**: fungsi server `kabarPatuh` (functions/index.js, tiap hari
  07.00 WIB) + `functions/patuh.js` (murni; rumus putaran = cermin `ptPutaran`, uji membandingkan ±1.500 kombinasi): kirim bila ada butir tepat H-ingatkan / H-7 /
  H-3 / H-1 / hari H, atau yang lewat pada hari Senin; ke HP/Mac owner (`notifOwner`) dan tablet Penjaga laci aktif (`notifPerangkat`). Kemasan & stok minus TIDAK
  di-push dari server (butuh mesin stok) — hanya lonceng & pengingat. Dipasang owner lewat `functions/pasang.sh`.
- **Dasbor.** Kartu Stok + blok Gudang (buku minus berrupiah, tugas terbuka, kemasan bertanggal, beras hilang bulan ini per jenis) = `gdDasbor`; Mutu usaha + baris
  Kalender kepatuhan = `ptDasbor`. Stok › tab baru **Tugas gudang** (empat kartu, baris diketuk → layarnya).
- **Rules v22** = v21 + `(id in ['tutupHari', 'kepatuhan'] && staf(['ben']))` di baca `aturanToko` + fungsi `stafCekPatuh` + blok `kepatuhanCek` (read owner ||
  ben, create owner || stafCekPatuh(ben), ubah & hapus owner). Cermin perangkat: `akses.js` `DOK_BEN_PATUH`, `BACA_BEN`, `CEK_PATUH_KOLOM`, `cekPatuhSah`
  (karyawan tidak memasang pendengarnya). Pembanding `firestore.rules.v21`, `periksa_rules.py` (★Q1–★Q21, kontrol), emulator bagian V22, `docs/uji-rules-v22.md`,
  `peta_akses.py --kiriman` (tanda Ben 2/20 access call). **Owner menerbitkan v22 SEBELUM merge.**

## Aset tetap & penyusutan (owner 26 Nov 2026, modul ERP no. 70 — sensus ulang 26 Nov bagian 2; cabang `claude/jurnal-aset-tetap-cd2022`; tanpa rules baru, mesin beku tidak diubah)

Keputusan owner (satu AskUserQuestion 26 Nov 2026): daftar aset = **isian owner + bawaan** (umur per jenis: peralatan kecil 4 th · peralatan besar & mesin 8 th ·
kendaraan 8 th · bangunan 20 th; nilai sisa 0; garis lurus) **dan boleh menunjuk catatan Uang keluar** · penyusutan **memotong laba bersih** · **mulai 1 Des 2026**,
isian lama `aturanToko/laporan.asetTetap` diganti daftar (di cadangan 25 Nov dokumen itu tidak ada). Jurnal berpasangan (no. 69) = paket berikutnya (PR terpisah).
- **Logika** `baru/js/layar/aset-tetap-logika.js` (awalan `ast`, modul DAUN: data/toko.js + format saja — uang-logika memakainya). Dokumen `aturanToko/asetTetap`
  { mulai, aset: [{ id, nama, jenis, harga, tanggalBeli, umurBulan, sisa, dariKeluar?, catatan?, dicatat, diubah }] } — owner saja (rules sudah begitu; staf tidak
  membacanya, jadi laba di perangkat staf tanpa penyusutan — staf tidak menampilkan laba bersih). Susut terkumpul s.d. akhir hari t = round((harga − sisa) × hari
  terpakai / hari umur) (`astSusut`), penyusutan rentang = S(b) − S(a − 1): Σ hari = bulan persis. `astEfekLaba(dari, sampai)` = penyusutan hari ≥ mulai + uang keluar
  yang ditunjuk (≤ harga aset, bulan catatannya — boleh sebelum mulai) + `sebelum` (bagian sebelum mulai, tidak memotong laba). `astPada(t)` = nilai buku per tanggal.
- **Satu pintu laba**: `ugLabaBersih` (uang-logika) menambah kolom `penyusutan`, `asetDariBiaya`, `nAsetDariBiaya` HANYA bila daftar tidak kosong; `labaBersih =
  labaMesin + lebihKurangKas − penyusutan + asetDariBiaya`; `ugEfekAset(L)`. Identitas yang menyusun laba dari bagiannya ikut ditambal: `keManaLabaKotor` (baris
  `asetBiaya` & `penyusutan`), `labaBulan` terjun, laba-rugi berkop (baris + catatan), Kendali biaya (`menutup`, terjun, titik impas: penyusutan = biaya, uang
  keluar yang dipindah bukan), KPI laba usaha (penyusutan = biaya usaha), Menu "untung berapa". Tutup hari: dasar sisihan tetap `labaMesin` (uang tunai).
- **Neraca** (`neracaPada`): daftar punya ≥ 1 barang → baris "Aset tetap (N barang · harga beli − penyusutan)" = nilai buku per tanggal, isian lama tidak dipakai,
  `total` (kekayaan) ikut nilai buku, catatan menyebut aset bawaan owner & penyusutan sebelum mulai (bagian dari beda "belum terjelaskan"). Daftar kosong = objek
  byte-sama dengan sebelumnya (ASAP GLOBAL).
- **Bulan terkunci**: `astGeserKunci` menolak simpan / hapus / ganti tanggal mulai yang membuat laba bulan terkunci (Kunci bulan atau tahun yang ditutup) berubah.
- **Layar** Laporan › keluarga baru **Aset tetap** (`aset-panel.js`): nilai hari ini bergulir + pita, penyusutan bulan ini & s.d. hari ini, 12 bulan ke depan (batang),
  daftar (baris bergiliran, pita nilai buku), lembar catat/ubah (jenis → umur bawaan, "dibawa owner / sebelum sistem" atau tunjuk Uang keluar dengan cari; calon di
  bulan terkunci / sudah ditunjuk diredupkan; pratinjau susut per bulan & laba yang naik), hapus dua ketukan, atur tanggal mulai. Neraca: tombol "Aset tetap · buka
  daftar aset" menggantikan lembar isian satu angka.
- Uji `alat-uji/uji_jurnal_aset.py` (kotak pasir angka harapan dihitung terpisah + statis + `--kontrol` + asap cadangan toko); `peta_akses.py` (`susunAset`,
  `susunHapusAset`, `susunAturAset`). Belum dicoba di data toko: menyimpan daftar ke Firestore sungguhan, laba Desember di HP owner.

## Jurnal berpasangan (owner 26 Nov 2026, modul ERP no. 69 — sensus ulang 26 Nov bagian 2; cabang `claude/jurnal-berpasangan` di atas cabang aset tetap; tanpa rules baru, mesin beku tidak diubah)

Keputusan owner (AskUserQuestion 26 Nov 2026): jurnal = **turunan + koreksi owner**. Tidak ada catatan baru di tiap transaksi (mesin beku tidak boleh dibuka);
jurnal DISUSUN dari catatan yang sudah ada. Satu-satunya tulisan baru = entri koreksi yang owner ketik sendiri.
- **Logika** `baru/js/layar/jurnal-logika.js` (awalan `jr`). Bagan akun `JR_AKUN` (harta · kewajiban · modal & penyesuaian · laba; `khusus` = baris yang hanya ada di jurnal,
  `penyesuaian` = penjelas beda "belum terjelaskan buku", `koreksi` = boleh dipakai koreksi owner). `jrKejadian()` = satu entri dua sisi per catatan (nota, bon pelanggan,
  retur, kasbon, modal & pinjaman owner, barang masuk & potongan pemasok, bon pemasok, bayar biaya bulanan & upah, uang keluar, utang ke owner, kantong & bahan, susut,
  selisih laci tutup hari, amplop, pindah uang, aset tetap, koreksi). Baris uang diletakkan dengan penentu tempat yang SAMA dengan saldoKantong (`kantongGerakan`).
  Per periode (`jrPeriode`): + jatah biaya bulanan per hari (mesin `jatahBiayaBulananHari`, pasangannya "biaya bulanan & upah yang belum dibayar") + penyusutan (laba / sebelum
  mulai) + uang disetel ke patokan (`khPatokan`: hitungan tutup hari / titik kas; bedanya ke "uang dihitung ulang", bukan laba) + penilaian akhir (stok ke nilai Neraca,
  saldo minus buku pembantu ke kelebihan bayar, sisa = "beda buku pembantu"). `jrSaldo(s)` = saldo semua akun di akhir hari s.
- **Penjaga** (uji): tiap entri seimbang; saldo awal + entri = saldo akhir tiap akun; Σ saldo = 0; baris uang = gerakan kas mesin + amplop + pindah per hari per tempat;
  laba jurnal = `ugLabaBersih` tiap bulan (+ koreksi owner, disebut); uang per tempat = `saldoKantong`; tiap baris Neraca (uang, stok, piutang, kasbon, piutang pemasok,
  aset tetap, utang pemasok, utang owner, modal) = `neracaTanggal`; `selisihBuku` Neraca = Σ pecahan bernama (`jrCocok`), beda buku & akun antara nol.
- **Koreksi owner**: `aturanToko/jurnalKoreksi` { entri: [{ id, tanggal, ket, baris: [{ akun, d, k }] }] } — owner saja (rules sudah begitu). Hanya akun laba, utang lain,
  harta lain, koreksi modal (uang, stok, bon, utang pemasok & modal owner lewat layarnya sendiri); seimbang; tanggal di bulan yang belum dikunci; ≤ 300 entri.
  `susunKoreksi` / `susunHapusKoreksi` (dua ketukan). Koreksi mengubah laba & neraca JURNAL saja — laba Laporan tidak berubah.
- **Layar** Laporan › keluarga baru **Jurnal** (`jurnal-panel.js`): pilih bulan, empat lampu penjaga (seimbang · laba = Laporan · uang = tempat uang · neraca = Laporan),
  tab Neraca saldo (awal · debit · kredit · akhir per akun, pita debit/kredit tumbuh), Entri (per jenis, 40 per halaman), Buku besar (saldo berjalan), Cocokkan (uang per
  tempat, neraca, laba, pecahan beda belum terjelaskan dengan pita), Koreksi owner. Layar lebar: Cocokkan selalu di kolom kanan.
- Uji `alat-uji/uji_jurnal_aset.py` (bagian JR: kotak pasir kaya + kontrol + asap cadangan toko: semua bulan sejak catatan pertama), `peta_akses.py` (`susunKoreksi`,
  `susunHapusKoreksi`). Batas: tahun yang sudah ditutup buku — catatannya diarsip, jurnalnya ditolak dengan sebabnya (belum dicoba: sesudah tutup buku 2026).

## Paket Dasbor (owner 26 Nov 2026, sensus ulang 1c: B1 B9 B88 B89 B90 B91 B95 B109 B113 B127; cabang `claude/dasbor-sensus-fbcdb5`; tanpa rules baru, mesin beku tidak diubah)

Grup Dasbor terakhir sensus 1c sebelum sistem beku 15 Des 2026. Dijaga `alat-uji/uji_dasbor_sensus.py` (kotak pasir + statis + `--kontrol` + asap cadangan toko).

**Keputusan owner (satu AskUserQuestion 26 Nov 2026):** angka utama = **widget yang owner atur sendiri** (kata owner: "Gua aja yang atur, bisa di pindah, bisa
dihapus. bisa di sesuaikan ukurannya. Seperti halnya menambahkah widget di layar HP, memindahkan aplikasi dengan di tekan") · headline = **omzet + laba + yang
mendesak** · pembanding omzet = **kemarin + hari yang sama minggu lalu, sampai jam yang sama** · stok minimum = **hari + kg per barang**.

- **Banding & rata-rata nota (B1 B9 B113).** `dbBanding` (dasbor-logika): omzet & nota hari ini = `rekapHari` (Laporan › Harian); kemarin jam segini & hari yang
  sama minggu lalu jam segini = rumus Cincin `rkJamSegini` (ringkasan-logika, membungkus `rkJumlahRentang`; indeks `rkIndeks` diingat per versi data) — nota
  sesudah jam sekarang belum ikut; sebelum toko mencatat / rincian per jam ikut arsip tutup buku = disebut, bukan Rp0. Rata-rata nilai nota = `lpRataNota`
  (laporan-logika: omzet sesudah retur ÷ nota, dari `lpHariRentang`); bulan ini vs bulan lalu sampai tanggal yang sama (`dbBulanBanding`, bulan pendek = tanggal
  terakhirnya; bulan lalu yang tidak utuh = disebut). Kunci ingatan banding bergeser tiap 5 menit (`dbKunciTambahan`), jadi "jam segini" tidak beku sejak pagi.
- **Saringan tanggal (B95).** `DB_PERIODE` Hari ini · Kemarin · 7 hari · Bulan ini · Bulan lalu · Tahun ini (tahun buku 1 Jan – 31 Des) · Pilih tanggal; `dbPeriode`
  = omzet, laba kotor, nota, rata-rata nota, retur (`lpRataNota`) + pembanding periode sebelumnya (Hari ini = kemarin jam segini). Laba bersih & biaya HANYA untuk
  pilihan berbulan = Σ `kendaliBulan` (mesin Laporan › Laba, tagihan bulanan sebulan penuh); rentang hari bebas: disebut, tidak dipecah per hari. Pilihan terakhir
  diingat per perangkat (`miqbal_baru_dasbor_periode`).
- **Cap "data per HH.MM" (B109).** `firebase.js` `status.dataPer` { hidup = masuk + semua koleksi dijawab server + tidak offline, putus = saat hidup berhenti,
  tersimpan = jam tersambung terakhir di perangkat ini (`miqbal_baru_terakhir_tersambung`, diperbarui tiap menit selama tersambung) }; app.js meneruskannya ke
  Ringkasan (`dataPer`). `dbCapData`: tersambung = jam sekarang · tanpa internet = jam terakhir tersambung (hari lain disebut harinya) + awas · cadangan = saat
  diunduh. Cap di kepala tiap kartu Dasbor & headline; diganti tiap menit tanpa menggambar ulang.
- **Headline (B91).** `dbHeadline(D, perhatian)`: omzet hari ini vs kemarin jam segini · laba bersih bulan ini sampai hari ini vs titik impas (`titikImpas.kurang`) ·
  N hal perlu perhatian & yang paling mendesak (daftar Perlu perhatian Ringkasan apa adanya, yang awas didahulukan). Tiap bagian diketuk = layarnya.
- **Enam bulan (B113).** `dbEnam`: laba bersih & biaya per bulan = `trenBiaya` (Laporan › Biaya); kas, piutang, stok per akhir bulan = `pdPosisiBulan` (pondasi-logika:
  `pdKekayaan` yang sama — bulan item kini membawa kas · piutang · stok · utangPemasok dari neraca bulan itu). Kartu "Enam bulan" = panel tambahan (12/12).
- **Stok minimum per barang (B127) — `stok-minimum-logika.js` (awalan sm, modul DAUN: data/toko.js + format).** Setelan `aturanToko/stokMinimum` { barang:
  { 'karung|<merek>' | 'kemasan|<kunci>': { hari } | { min } } } (owner saja; aturanToko/{id} sudah owner create/update). Bawaan semua barang = `smHariBawaan` =
  `aturanToko/belanja.ambangHari` dibaca dengan aturan yang SAMA dengan `aturBelanja` (uji menutupnya, termasuk null/teks/rusak); hari tersisa `smHari` = `hariHabis`
  Belanja. Di bawah minimum: buku minus · sisa < minimum jumlah · hari ≤ batas. `smBawahDari` = SATU penghitung untuk Dasbor (`dbStokMin`, kartu Stok per merek
  `dbStok.merek.awas`) dan Perlu perhatian (`susunPerhatian`) — dulu konstanta `AMBANG_HARI_KRITIS` 4 hari. Belanja: `smAturKelompok` (batas kelompok harga =
  batas terbesar anggotanya; minimum kg → hari dengan laju merek itu) & `smHariMerek` (daftar "Di bawah stok minimum"); tanpa angka per barang = Belanja sama persis.
  Lembar Stok › Gudang › "Stok minimum per barang" (`stok-minimum-panel.js`, keadaan dipratinjau dari ketikan). Tablet penjaga tetap ≤ 4 hari (tidak membaca setelan
  owner). Di `bundel_baru.py` modulnya ikut otomatis (`SM_PEMAKAI`).
- **Tata letak (owner 26 Nov 2026, empat pratinjau).** Desain ulang "semua kartu jadi widget ringkas" DITOLAK ("Jelek. Bagusan seperti semula"); kartu
  lama tetap UTUH. Lalu "Gak rapet … besar kecil-nya kartu bisa gua sesuaikan … Bukan hanya klik jadi besar atau kecil" → tiap kartu Dasbor = PANEL yang lebar
  & tingginya ditarik sendiri; pilihan owner: **merapat otomatis** & **HP satu kolom**. Mode Dasbor: kolom samping (Perlu perhatian, catatan katalog)
  DISEMBUNYIKAN ("kartu perlu perhatian ganggu"), Dasbor selebar layar di Mac. Cincin tetap seperti dulu.
- **Panel (B88 B89) — `dasbor-widget-logika.js` (awalan wg, tanpa rumus uang) + `dasbor-kisi.js`.** Susunan = daftar `{ id, w, h }`: `w` lebar 2–12 kolom
  (kartu ≥ 3), `h` tinggi dalam baris 8 px (10–250) atau `null` = ikut isi. BAWAAN = urutan kartu lama (Hari ini, Margin & target, Tren 12/12, Bulan ini, Wadah,
  Pemicu, Piutang, Stok, Mutu, Pondasi, Pelanggan usaha; lebar 6/12, tinggi ikut isi) — isi kartunya fungsi `kartuX` yang sama (`kartuPenuh` di dasbor.js).
  Katalog "+ Tambah kartu": kartu Dasbor yang dihapus · tambahan (Ringkas hari ini = headline B91, Periode = saringan tanggal B95, Enam bulan B113, Perlu
  perhatian) · 22 angka (omzet/banding, rata-rata nota, uang toko, laba bersih vs impas, piutang lewat, bon pemasok, stok minimum, …; `isi(D)` membaca kelompok
  dasbor yang SAMA, uji menutupnya ke kartunya). `wgBersih` membuang id tak dikenal/kembar, menjepit lebar & tinggi, membaca `ukuran` lama (kecil/lebar/besar/
  penuh). Disimpan di `aturanToko/dasbor` { widget: [{ id, w, h }] } (owner saja, ikut semua perangkat owner). Kisi CSS grid 12 kolom × baris 8 px,
  `grid-auto-flow: row dense` = merapat: panel tinggi-otomatis diukur `ResizeObserver` → `grid-row-end: span n`; panel bertinggi tarikan menggulir isinya.
  Tekan lama (`TEKAN_LAMA` 520 ms) / Atur = mode atur: seret = pindah (geser FLIP), pegangan kanan = lebar, bawah = tinggi, sudut = keduanya (melekat ke
  kolom & baris, chip "w/12 · N px"), "tinggi otomatis", × hapus, + tambah, Kembalikan bawaan, Batal; "Selesai" menyimpan SEKALI (`simpanWidget` →
  `tulisDokumen`). HP (< 720 px): satu kolom, urutan sama, ukuran tarikan diabaikan, pegangan tidak tampil. Angka yang berubah berkilau lewat Web Animations
  (markup tidak berubah → gambar yang hidup = gambar segar, `uji_layar_mulus`).

## Brankas & catatan sesudah tutup (owner 26 Nov 2026, "Batalkan + paket brankas"; cabang `claude/brankas-catatan-susulan`; tanpa rules baru, mesin beku tidak diubah)

Sebab: uang di brankas / rekening / amplop yang dicatat SESUDAH tutup hari tetapi bertanggal hari itu (mis. bayar utang ke owner dari brankas jam 20.50 sesudah
tutup 18.05, owner mengembalikan kasbon ke rekening sesudah tutup) dilewati `saldoKantong` (ia hanya membaca catatan bertanggal SESUDAH patokan), lalu hilang dari
buku tempat itu begitu tutup berikutnya menulis titik baru. Laci sudah aman sejak 39b UU38-1 (gerakan kas sesudah tutup masuk "laci seharusnya").
- **Satu aturan susulan** `ugSusulan(t)` (uang-logika; `ugJamPasang`): gerakan kas mesin (aturan `ugSesudahTitik`) + amplop laba + pindah uang yang jamnya lewat jam
  patokan dipasang (sisihan `am-` & amankan `pd-` tutup itu sendiri tidak) → per tempat. Dipakai buku kas harian (`khSusulan` kini membungkusnya), tutup hari, dan
  Catat isi tempat. Patokan yang dipasang lewat tengah malam tetap tanpa susulan (aturan lama).
- **Tutup hari** (`rumusLaci` / `susunTutup`): laci seharusnya = saldoKantong + susulan LACI (kini termasuk pindah & amplop sesudah tutup — baris kertas "· dicatat
  sesudah tutup", Σ baris = seharusnya); `kasTotal` + susulan semua tempat; isi rekening / amplop / brankas tutup ini (kasFisik* & titik) + susulan tempat itu
  (Σ fisik − seharusnya = selisih laci tetap). Tutup ulang hari yang sama ikut catatan sesudah tutup pertama.
- **Catat isi brankas menurut hitungan** (Uang › Pindah uang, `hitungTitikTempat('brankas', …)` / `susunTitikBrankas`; Catat isi rekening = pembungkus yang sama):
  pengaturan/titikKas bertanggal kemarin (tempat yang dicatat = angka diketik − gerakan tempat itu hari ini) atau patokan hari ini ditulis ulang; tempat lain =
  hitungan + catatan susulan patokan lama (dulu ikut hilang). Patokan, bukan laba.
- Titik yang sudah tersimpan TIDAK diubah: tambalan berlaku untuk tutup / catat isi berikutnya. Uji `alat-uji/uji_brankas_susulan.py` (kotak pasir angka contoh pola dua
  kasus nyata, kontrol, asap cadangan toko: daftar patokan yang dulu kehilangan catatan).
- **Tutup buku 31 Des** (owner 26 Nov 2026, "Terima + tambal 31 Des"): satu pintu `ugSaldoDenganSusulan(sampai, t)` (uang-logika) = saldoKantong dari patokan
  lampau + `ugSusulan(t)`. `titikTahun` kini membawa `diubahPada` patokannya (titik kas / dokumen tutup hari), jadi `barisBuku` (12 baris, berita acara, titik kas
  31 Des yang ditulis saat kunci) membawa uang yang dicatat sesudah tutup hari 31 Des. `barisBuku` tanpa patokan (patokan "hari ini" saat kunci, potret
  harian) juga memakai susulan titik kas sekarang — tanpa itu pemeriksaan ulang sesudah kunci menyebut "Uang di laci TIDAK SAMA" (gladi pintu 27 Nov 2026). Kas akhir bulan Laporan (`lpKasAkhirBulan`, juga potret Desember saat kunci)
  dan uang pada tanggal lampau (`lpKasPadaTanggal`, Pondasi) memakai aturan yang sama. Berita acara / titik lama tanpa `diubahPada` = angka lama persis; titik
  31 Des yang ditulis tutup buku dipasang Januari = tanpa susulan (catatan bertanggal ≤ 31 Des yang masuk sesudah kunci tetap lewat daftar susulan tutup buku
  A9). Batalkan tutup buku mengembalikan titik lama dengan `diubahPada` baru (HP lain wajib mengambilnya — `ambilTitikKas` memilih yang terbaru) DAN jam pasang
  aslinya di `dipasangPada`; `ugPasangDari(t)` = dipasangPada || diubahPada dipakai `ugSesudahTitik` / `ugJamPasang`, jadi susulannya tidak hilang di
  percobaan berikutnya. Tanpa rules baru, ritual tidak berubah. Uji: blok TS `alat-uji/uji_tutup_buku_bertahap.py` (+ 5 jangkar kontrol).
- **Salinan patokan tutup hari & jejak koreksi patokan** (paket A, 2 Des 2026 — UK-11, uang-kas-T1): semua pembaca salinan `tutupHari.titik` (buku kas harian
  `khPatokan`, `lpKasAkhirBulan`, `lpKasPadaTanggal`, `titikTahun`, jurnal lewat `khPatokan`) memakai SATU pembantu `wtPatokanDariTutup(dok)` (waktu-tutup-logika):
  jam pasang = tanggal + jam tutup (`wtSaatTutup`; tutup sebelum jam 12 siang = dini hari berikutnya), BUKAN `diubahPada` — dokumen yang ditulis ulang sesudahnya
  (penjelasan selisih, koreksi batal) dicap ulang `diubahPada`-nya dan dulu menghapus catatan susulan malam itu. `khPatokan` mengurutkan (tanggal, jam pasang);
  seri = patokan kas sekarang menang. Batal / pulih catatan BRANKAS · REKENING · AMPLOP lewat `wtSusunKoreksi` kini juga menulis jejak awet
  `aturanToko/koreksiPatokan` `{ daftar: [{ id, arah, tanggalDok, jamDok, ubah, pada }] }` (owner saja; dilewati riwayat setelan) di kiriman yang sama;
  `wtPatokanDariTutup` menambahkan Δ ke salinan yang memuat catatan itu DAN dipasang sebelum koreksinya — dulu Buku kas harian menyebut brankas "beda +n" sehari
  sesudah patokan terkoreksi. Catat isi brankas / rekening menulis `titik.dihitungPada[tempat]` (tutup hari: `laci` = malam itu; dibawa ke titik & salinannya):
  tempat yang dihitung fisik SESUDAH catatan itu tidak digeser (patokan sekarang tidak dikoreksi, disebut di kabar; salinan sesudah hitungan tetap). Batas:
  `aturanToko` hanya terbaca owner, jadi di tablet buku uang membaca salinan lama apa adanya; koreksi patokan dari Barang masuk (uang kembali & potongan pemasok,
  `stok-catat-logika`) BELUM menulis jejak ini (pola sama, di luar butir ini); jejak batal 27 Nov (sebelum paket ini) tidak ditulis mundur — pertanyaan owner.
  Uji: `uji_kas_rekening` (UK-11 & T1), `uji_riwayat_uang` (T1), `uji_brankas_susulan` (penanda), `uji_laporan_baru` & `uji_tutup_buku_bertahap` (TS8).
- **Isi tempat uang SEKARANG** (perburuan bug 2 Des 2026, uang-kas-T2): `ugIsiSekarang()` (uang-logika) = `ugSaldoDenganSusulan()` = titik kas sekarang + gerakan
  sesudahnya + catatan susulan titik itu. Dipakai SEMUA pemeriksaan "cukup" (uang keluar, bayar tagihan, pindah uang, rutin, setor ke bank, kasbon / upah / bonus
  karyawan, kas owner, Bon pemasok › Bayar, Barang masuk dibayar sebagian) dan tampilan isi tiap tempat (hero Uang, Pindah uang, Dasbor, Menu "uang toko di mana" —
  angkanya kini jumlah rinciannya, kas minimum, dasbor publik, buku rekening cocok rekening). Dulu `saldoKantong()`: sesudah Tutup hari mengamankan laci (laci 0),
  laci yang diisi lagi dari brankas malam itu tetap Rp0 → uang keluar dari laci ditolak "Laci cuma Rp0" sampai tutup berikutnya; uang keluar sesudah tutup tidak
  mengurangi. `saldoKantong()` TIDAK diubah (identitas total = kas mesin; `cocok`/`mesin` tetap miliknya). Pengecualian yang tetap `saldoKantong`: cocok kas mesin
  buku kas harian (`khBukuHari`) dan Catat isi tempat (`hitungTitikTempat`, menambah susulan sendiri). Uji: blok T2 `alat-uji/uji_brankas_susulan.py`.

## Paket sisa sensus — B94 · B68 · A74 · B35 · A47 · A121 (owner 27 Nov 2026, "Gua mau kelar semuanya"; cabang `claude/paket-kecil-sensus-23eb85`; tanpa rules baru, mesin beku tidak diubah)

Enam butir terakhir sensus ulang 26 Nov yang owner minta dikerjakan sebelum beku 15 Des 2026. Dijaga `alat-uji/uji_sisa_sensus.py` (kotak pasir angka contoh + statis +
`--kontrol` + asap cadangan toko; angka rupiah toko tidak dicetak). Tidak ada pintu tulis baru: dua setelan baru menumpang dokumen owner yang sudah ada.

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** bunga modal stok **6 % setahun** (angka contoh brief riset A121) sampai owner menggantinya · "bakal telat" =
**2 dari 3 bon terakhir lunas lewat jatuh tempo** · susut dibebankan ke **yang jaga di rentang itu** (laporan saja, upah tidak dipotong) · PPh final = **pos sendiri**,
laba bersih & titik impas TETAP angka mesin.

- **B94 · satu saringan Dasbor** (`dasbor-logika.js` `dbSaring` · `DB_IKUT_SARING` · `DB_SARING_TETAP`; pita di atas kisi `dasbor-kisi.js` `htmlSaring`, pilihan
  diingat perangkat dengan kunci kartu Periode yang SAMA). Tujuh pilihan `DB_PERIODE`. Kelompok yang ikut: Hari ini (omzet, laba kotor, nota, retur, cara bayar & per
  jenis rentang itu — `lpRekapRentang`, pembanding periode sebelumnya = kartu Periode; uang toko sebelum periode), Bulan ini & Pemicu, Margin (bulan) + nota terbesar,
  HPP lewat & modal tertahan (rentang), Mutu (merek & susut per bulan), Pelanggan usaha, Pembelian. Kartu bulanan memakai satu bulan: Bulan lalu = bulan lalu,
  selain itu bulan tanggal akhir (lintas bulan disebut). TETAP sekarang & diberi cap "sekarang · tidak ikut saringan": uang per tempat, stok & wadah, piutang & utang,
  pondasi, target harian, kas minimum, siklus uang; tren & enam bulan punya rentang sendiri; angka "hari ini" (jam segini) tetap hari ini. Angka widget yang ikut
  berganti nama periodenya (`wgNama`). Saringan Hari ini = Dasbor PERSIS seperti dulu (kunci ingatan & angka sama). Headline tetap ringkas hari ini. Pilihan yang
  ditolak (tanggal belum terjadi) = Dasbor Hari ini + kalimat tolak. Ringkasan menyusun ulang lewat jalur `mintaRentang` yang sama (`saringKini`).
- **B68 · pembelian** (`susut-harga-logika.js` `shNilaiKedatangan` · `shPembelian` · `shTrenBeli`): kedatangan = Σ harga beras di nota pemasok + bongkar; lahir buku =
  bukan kedatangan; stok awal / saldo pembuka = dicatat, bukan belanja; bon = `batchDiutang`. `shHppPeriode` memakai `shNilaiKedatangan` yang sama → batang bulan =
  "+ Pembelian" HPP periode. Kartu Dasbor **Pembelian** (`kBeli`, pita Hari · Minggu · Bulan, bon di bawah / dibayar langsung di atas, angka periode saringan) ada di
  katalog "+ Tambah kartu" — bawaan Dasbor tetap kartu lama (keputusan 26 Nov); angka `pembelian` juga di katalog.
- **A74 · susut per penjaga** (`shSusutPenjaga`): tiap baris susut & selisih stok (beras, kemasan, kantong & bahan; baris yang sama dengan Laporan) dibagi ke yang
  masuk kerja (`absenKaryawan`, 1 / ½) SESUDAH hitungan sebelumnya barang itu sampai hari hitungan — cocok persis ikut jadi batas, rework karantina tidak; belum pernah
  dihitung = sejak catatan pertama; tanpa hari kerja tercatat = kelompok sendiri. Σ = susut Laporan persis. Laporan › Laba › Susut (3 bulan) & Pondasi › Organisasi (30 hari).
- **B35 · perkiraan telat bayar** (`bon-logika.js` `pnKebiasaanBayar` · `pnPerkiraanTelat`, `PN_TELAT_TIGA`/`PN_TELAT_MIN`): 3 bon terakhir yang lunas lewat PEMBAYARAN
  (bukan hapus buku / retur / saldo awal / bayar di meja), jatuh tempo = aturan piutang per nota (faktur → jatuh temponya; selain itu tanggal + tempo kartu, kosong =
  "waktunya ditagih"). Hanya bon BELUM jatuh tempo yang diperkirakan; yang sudah lewat & pelanggan tanpa riwayat disebut. Pelanggan › Bon › Jatuh tempo + Dasbor Piutang.
- **A47 · PPh final pos anggaran** (`kpi-laba-logika.js` `klPph`; anggaran di `aturanToko/kendaliBiaya.anggaran.pph`, `ID_ANGGARAN_PAJAK` — BUKAN `ID_ANGGARAN`): perkiraan
  = `pjTahun` bulan itu; bulan berjalan dibanding jatah sampai hari ke-N + perkiraan sebulan, lampu ambang kendali biaya; sisihkan = perkiraan − setoran masa itu.
  Laporan › Biaya (kartu + baris Atur) & Dasbor Bulan ini ("Pos sisihan · di luar biaya & laba bersih"). Σ biaya, laba bersih, titik impas tidak berubah (uji).
  Tarif pajak belum diatur (cadangan 25 Nov) → "belum bisa diperkirakan — tekan Pakai aturan di Laporan › Pajak".
- **A121 · modal tertahan di stok** (`klModalTertahan`; setelan `aturanToko/kpiLaba.bungaModalPersen`, `KL_BUNGA_BAWAAN` 6, 0 = mati, kosong = bawaan — Menu › Toko ini ›
  Target & ambang): rata-rata nilai stok harian (beras karung = cara nilai `umNilaiRata`/GMROI + kemasan, buku minus = 0) × bunga × hari ÷ 365; rentang > 62 hari
  disampel 62 titik (disebut). Bukan uang keluar, tidak memotong laba bersih. Dasbor › Margin & target (bawaan bulan ini) + angka `modalTertahan`.

## Tanggal janji (owner 27 Nov 2026, sensus ulang 26 Nov: B55 B58 B60 B61 B65; cabang `claude/paket-tanggal-janji-ca7d1c`; RULES v24, mesin beku tidak diubah)

Sebab: sistem tidak pernah menyimpan KAPAN barang dijanjikan datang (dari pemasok) atau sampai (ke pelanggan), jadi operasi gudang terlambat (B55), rata-rata
keterlambatan (B58), pesanan terpenuhi utuh / sebagian (B60), antar tepat waktu (B61), dan % pemasok tepat waktu (B65) tidak bisa dihitung.
Keputusan owner (satu AskUserQuestion, memori `tanggal-janji-keputusan`): janji pemasok **owner + Penjaga laci dari tablet** (rules v24) · janji antar = **tanggal kirim
pesanan + isian "dijanjikan sampai" di Bayar › Antar** · toleransi telat bawaan **0 hari** (setelan owner, terpisah pemasok & antar) · utuh = **jumlah karung /
barang lengkap** (kurang timbang per karung tidak membuat "sebagian" — sudah dicatat di klaim Barang masuk).
- **Logika**: `baru/js/layar/janji-logika.js` (tanpa DOM, awalan `jn`) — satu sumber untuk Dasbor, Tugas gudang, Pondasi, Belanja, dan Barang masuk tablet.
  Ikut otomatis di bundel uji (`bundel_baru.JN_MODUL`).
- **Di mana janji dicatat**:
  - pesanan ke pemasok (`pesananPemasok`): kolom `janjiTanggal` + `janjiRiwayat` [{ tanggal, pada, oleh }] (≤ 30). Owner memilih saat kirim WA di Harga › Belanja
    (belum tahu · hari ini · besok · lusa · tanggal; WA mendapat baris "Mohon dikirim …"), atau "isi janji" / "geser janji" di daftar Pesanan ke pemasok.
    Penjaga laci: kartu "Pesanan ke pemasok yang menunggu · janji datang" di Barang masuk tablet (`jnSusunJanjiPemasok`; kolom janji saja).
  - pesanan pelanggan: `tanggalKirim` yang sudah ada sejak B4 (label kini "Tanggal kirim · dijanjikan ke pemesan"). Ubahan tanggal kirim mencatat `kirimDari` →
    `kirimKe` di baris riwayat ubahnya (`riwayatStatus` sudah kolom ubah Penjaga laci rules v11 — tanpa rules baru).
  - surat jalan: `janjiTanggal` ditulis saat surat jalan lahir (`ajJanjiAntar`: isian Antar > tanggal kirim pesanan yang diikat > hari itu; rules v10
    `stafBuatSJ` tidak membatasi kolom baru).
- **Pilihan Claude (belum ditanyakan owner)**: janji yang DIHITUNG = janji PERTAMA (`jnJanjiDariUrutan`): dibetulkan di hari yang sama = salah ketik; digeser hari
  lain = geser (tercatat & disebut, telatnya tetap dihitung; geser yang dibetulkan lagi di hari yang sama = satu geser). Tanpa janji = "belum ada tanggal janji",
  disebut jumlahnya, TIDAK dianggap tepat. Telat = tanggal datang / sampai − janji pertama; tepat = telat ≤ toleransi; rata-rata keterlambatan = rata-rata hari telat
  semua yang berjanji & sudah datang (lebih cepat = 0), terlama disebut. Gagal antar = tidak tepat. Jendela 30 / 90 (bawaan) / 180 hari menurut tanggal dibuat;
  daftar lewat janji tanpa jendela.
- **Datang & isi (B60)**: pemasok — "datang" = aturan Belanja (`bpPesananDatang`); karung yang memenuhi pesanan = kedatangan pemasok itu di hari datangnya, sesudah
  pesanan, yang belum dipakai pesanan lain (tertua dulu; dua trip sehari dijumlah). Ditandai datang tanpa Barang masuk / kedatangan diarsip = isi "tidak terukur".
  Pelanggan — baris katalog pesanan vs baris nota yang berlaku (karung merek & berat, kemasan nama & ukuran, literan merek / wadah); kiriman = surat jalan (tidak
  batal, nota tidak dibatalkan; sampai = diterima) + pesanan tanpa surat jalan (sampai = diantar / jadi nota, yang lebih dulu).
- **Layar**: Dasbor › Margin & target — baris "Tepat janji · pemasok / antar" (lembar rinci + lewat janji) · Stok › Tugas gudang — baris "Lewat janji datang /
  antar" (B55) · Laporan › Pondasi — kartu "Tepat janji" (jendela, lewat janji, kalimat dua arah, per pemasok, Atur toleransi `aturanToko/janji`) · Harga ›
  Belanja · Barang masuk tablet · Bayar › Antar (isian "Dijanjikan sampai") · Jual › Pesanan (label + "LEWAT JANJI n hari").
- **Rules v24** (`firestore.rules`, pembanding `firestore.rules.v23`, uji `docs/uji-rules-v24.md`, model 19 kasus ★I, Wajib owner ★I1–★I3): blok `pesananPemasok`
  dipecah — read + `staf(['ben'])`, update + `stafJanjiPemasok(['ben'])` (status tersimpan menunggu, `janjiTanggal` YYYY-MM-DD, `janjiRiwayat` daftar ≤ 30,
  `affectedKeys` janji + atribusi, `diubahOlehUid` = penulis); buat & hapus owner. `akses.js`: `BACA_BEN_JANJI`, `KOLOM_JANJI_PEMASOK`, `UBAH_STAF.pesananPemasok`,
  `janjiPemasokSah`, tindakan kedatangan. **Owner menerbitkan v24 di Console SEBELUM merge**; kalau terbalik, pendengar pesanan pemasok di tablet ditolak server
  (Sistem › Perangkat) dan janji dari tablet ditolak — Belanja, janji antar, dan hitungan tetap jalan.
- Uji: `alat-uji/uji_tanggal_janji.py` (kotak pasir + Belanja + statis + kontrol + asap cadangan toko), `periksa_rules.py` (v24 = v23 + blok & fungsi, kontrol),
  `uji_rules_emulator.py` bagian V24, `peta_akses.py --kiriman` bagian 12 (janji dari tablet = 2 access call).

## Paket P2 · rapor bulanan, target & anggaran lengkap (owner 27 Nov 2026, sensus ulang 27 Nov: A109 A110 A111 A136 B4 B26 B110 B112 B124; TANPA rules baru, mesin beku tidak diubah)

Keputusan owner (satu AskUserQuestion, memori `p2-rapor-bulanan-keputusan`): semua pos target dipakai (kg terjual & laba kotor · HPP/kg & margin kotor % · piutang
akhir bulan · karcis belum dirinci) **+ usulan lain yang masuk akal** (omzet, laba bersih, potongan & tawar %) · anggaran **sama tiap bulan, boleh diberi angka khusus
per bulan** · arus kas **dua-duanya** (kartu arus kas + saklar Laba | Kas di rapor) · kartu rapor di Dasbor **owner tambah sendiri** (katalog, bukan bawaan).
- **Logika baca**: `baru/js/layar/rapor-bulan-logika.js` (tanpa DOM, awalan `rb`, ikut otomatis di bundel uji `bundel_baru.RB_MODUL`). Tidak ada rumus uang baru —
  `rbBulan` memanggil `kendaliBulan`, `titikImpas`, `pjPotonganBulan`, `intiBulan`, `susutRentang`, `klModalTertahan`, `hitungPiutang` (sisa > 0 = neraca).
  `rbRapor(key, kini, 'laba' | 'kas')` = lembar KPI / scorecard (ini · bulan lalu · % ubah · target · lampu; bulan berjalan: angka yang menumpuk dibanding lewat
  PERKIRAAN SEBULAN linear — cara Peta biaya; rasio & posisi dibanding langsung; karcis & siklus uang = posisi sekarang). `rbAnggaranAktual` = semua pos (biaya per
  jenis Peta biaya, PPh, pos target) + sebab & tindakan. `rbPecahSelisih` (A111) = volume · harga jual · harga beli, Σ = laba kotor − anggaran PERSIS; harga jual
  anggaran = batas HPP/kg ÷ (1 − target margin); susut (kuantitas) = anggaran susut Peta biaya − susut, di bawah laba kotor. `rbKotorBersih` (B4) = kotor → potongan
  nota → tawar → retur → bersih (= omzet mesin) + per hari. `rbArusKas` (B26) = `intiBulan` + rincian `hitungArusKasInti`. `rbAmbangDasbor` (B110 B124) = lampu target
  untuk angka kartu lama. `rbDrafAcuanTarget` = isi FORMULIR target dari median ≤ 3 bulan selesai (tidak menimpa ketikan, tidak menyimpan).
  Perputaran (disetahunkan) & hari stok = `klStokRp` dan lama piutang = `pnDsoPada` (akhir bulan / hari ini) — fungsi paket P1 (#232), SATU rumus dengan Dasbor;
  hari stok berlampu dari target Stok › Umur (pas = hijau, tipis / diam = kuning).
- **Setelan** (`kendali-biaya-logika.js`, owner, `aturanToko` tanpa rules): `aturanToko/anggaranBulan` = `target` umum (`AB_TARGET`, 0 = mati) + `perBulan['YYYY-MM']`
  { anggaran (biaya per jenis & PPh), target } — kosong = ikut umum, 0 = mati bulan itu, ≤ 12 bulan ke depan, 24 bulan terbaru disimpan. `aturKendaliBulan(key)`
  dipakai `kendaliBulan` (Peta biaya & PPh bulan itu memakai angka khusus; kata kunci & ambang tetap umum). `targetBulan(key)`, `kbLampuTarget` (min: hijau ≥ target ·
  amber ≥ target − ambang % · merah; maks: kebalikannya; pos `jalan` bulan berjalan dibanding jatah sampai hari ke-N; ambang = ambang lampu kendali, bawaan 10 %).
  `susunAturSemua` = SIMPAN Atur Biaya satu ketukan (kendaliBiaya apa adanya + anggaranBulan hanya bila berubah). `aturanToko/anggaranCatatan` = sebab & tindakan per
  pos per bulan (`susunCatatanPos`, ≤ 200 huruf, dua-duanya kosong = hapus, bulan depan ditolak). Laba bersih, Σ biaya, titik impas TIDAK berubah oleh target (uji).
- **Sumber tambahan**: `pajak-logika.js` `pjPotonganHarian` (baris & rumus `pjPotonganBulan`, Σ hari = bulan) · `laporan-logika.js` `lpHariBulan` (omzet, uang retur,
  nota per hari satu lintasan — aturan `hariTerakhir`; Σ = omzet mesin; menggantikan 30× mesin laba supaya Laporan › Bulanan tetap ringan, uji_layar_mulus).
- **Layar**: Laporan › Bulanan — Lembar KPI bulanan (saklar Laba | Kas), Penjualan kotor & bersih (+ hari yang ada potongan / semua hari), Arus kas · Laporan ›
  Biaya — Anggaran vs aktual semua pos (ketuk = sebab & tindakan), Pecahan selisih laba kotor, Atur (+ Target bulanan, Angka khusus bulan yang dilihat, acuan
  terukur) · Dasbor — kartu **Rapor bulan** (`kRapor`, saklar Laba | Kas, diingat per perangkat) & **Arus kas bulan ini** (`kArusKas`), angka `penjualanKotor` &
  `kasBulan` (katalog, ikut saringan bulan); lampu target owner di kartu lama Hari ini (laba kotor hari ini: target sebulan ÷ hari, laju jam; karcis), Margin & target
  (margin kotor), Piutang — dan widget `marginBulan` / `piutangTotal` / `karcis` / `labaKotorHari` (`wgTempelAmbang`). Tanpa target = tampilan seperti dulu.
  lintas-beda-hitung-T2 (4 Des 2026): rincian baris laba bersih bulan berjalan (Rapor bulan, Laba & Kas) = dua baris — "<bulan> (gaji & tagihan sebulan penuh)"
  (`iniTeks`, angka kendaliBulan) dan "Sampai hari ini" (`sampaiTeks` = `labaSampai` titik impas); dulu angka sebulan penuh berlabel "(sampai hari ini)". Angka tetap.
- Uji: `alat-uji/uji_rapor_bulan.py` (kotak pasir + statis + kontrol + asap cadangan toko). Riwayat setelan menamai dua dokumen baru.

## Paket P1 · KPI per kg, per minggu & deret bulanan — A3 · A112 · A113 · A114 · A115 · A116 · A130 · B6 · B7 · B133 (owner 27 Nov 2026, sensus ulang 27 Nov; tanpa rules baru, mesin beku tidak diubah)

Paket pertama dari delapan sisa sensus ulang 27 Nov ("Gua mau kelar semuanya"). Dijaga `alat-uji/uji_kpi_kg.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan
toko; angka rupiah toko tidak dicetak). Tidak ada pintu tulis baru: target hari stok menumpang dokumen owner yang sudah ada (`aturanToko/stokUmur`, `susunAturUmur`).

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** target hari stok toko **7–14 hari** (bawaan, dekat keadaan toko Sep–Nov) sampai owner menggantinya · Dasbor:
**untung per kg = baris tetap di kartu Margin & target**, angka & kartu baru lainnya hanya lewat "+ Tambah kartu" (susunan bawaan Dasbor tidak berubah).

- **Per kg terwujud (A3 · A112 · A130).** `laporan-logika` `lpMerekKosong`/`lpNotaKeMerek`/`lpKumpulMerek` kini menghitung `kgHitung` (kg nota yang modalnya tercatat);
  `lpJadiMerek` → `marginKg` · `hppKg` · `jualKg` (÷ `kgHitung`, aturan yang SAMA dengan Laporan › Biaya `pemicuBiaya` marginKg — uji: Okt per merek = Biaya) dan `omzetSemua`
  (nota bermodal + tanpa modal − uang retur). Target = `lpTargetKg` (setelan Harga › Atur `targetPerKg`; belum diketik = rata-rata untung katalog karung); `lpStatusKg` di bawah =
  TEGAS < target. `lpRingkasKg` = se-toko + merek di bawah target. Laporan › Laba › Per merek: untung & HPP per kg tiap merek, cip "untung/kg di bawah target", ringkasan
  `kgMerek`; urut `LP_URUT_MEREK` + **omzet Rp** & **untung/kg**.
- **Terlaris rentang bebas (B7)** `lpTerlaris(dari, sampai, n)`: merek urut omzet penuh, N teratas + sisa + di luar merek; penjaga `lpJagaRentang` = Σ kelompok = omzet & laba
  kotor mesin (`lpHariRentang`) persis sampai rupiah. Dasbor kartu **Terlaris** (katalog) mengikuti saringan (bawaan = bulan ini; "Pilih tanggal" = rentang bebas).
- **Tren per merek per minggu (B6 · B133)** `lpMerekMinggu(awal, kini, n)`: minggu Senin–Minggu; minggu BERJALAN dibanding minggu lalu SAMPAI HARI YANG SAMA; merek yang minggu
  ini tidak laku tetap tampil ("tidak laku minggu ini"); deret n minggu omzet per merek & per kg se-toko. Laporan › Mingguan kartu **Per merek · minggu** (batang mini 8 minggu)
  + Dasbor kartu **Tren per merek · mingguan** (katalog, 4 minggu). Ketepatan kirim pemasok (bagian B133 = B65, paket tanggal janji #231) disambung sebagai angka Dasbor
  **Tepat janji pemasok** (`tepatJanji`, katalog) yang membaca `kpi.janji` (`jnRingkas`) apa adanya — bukan rumus baru.
- **Stok dalam rupiah (A114 · A115)** `kpi-laba-logika` `klStokRp(kini, dari, sampai)`: nilai stok rata-rata = `klModalTertahan` (beras karung + kemasan, angka yang SAMA dengan
  modal tertahan), modal terjual = `merekRentang` semua.hpp; perputaran = HPP ÷ nilai stok, disetahunkan × 365 ÷ hari; hari stok = nilai stok ÷ HPP per hari; target
  `umAtur().targetHariMin/targetHariMaks` (`UM_ATUR_BAWAAN` 7 / 14, bawah > atas ditolak; Stok › Umur & putaran › Atur): tipis · pas · diam. Deret `klStokRpMinggu` (deret bulanan `klStokRpBulan` dibuang 3 Des 2026 — tak dipakai layar). Laporan › Mingguan kartu **Stok & piutang · per minggu** (pita target) + angka Dasbor `hariStok` · `putaranStok`.
- **Deret bulanan (A113)** `klDeretBulan(kini, n, nMerek)`: margin kotor / usaha / bersih % (`klMarginBulan` apa adanya) + grosir/ecer, untung · HPP · jual per kg, perputaran
  & hari stok, + untung per kg per merek per bulan (kg bermodal terbanyak). Laporan › Laba kartu **Deret 6 bulan** (ketuk bulan = buka bulannya). Angka Dasbor `marginKg`
  dari `klKgBulan(key)` (bulan saringan; baris tetap di kartu Margin & target via `dbKpi` `kg`).
- **Lama piutang (A116)** `bon-logika` `pnDso(kini, n)` / `pnDsoPada(t)`: piutang berjalan (Σ sisa > 0 buku bon mesin `hitungPiutang(t)` — lebih bayar tidak mengurangi) ÷
  penjualan bon per hari `PN_DSO_HARI` 30 hari (baris nota Kredit di buku bon dikurangi uang yang dibayar di meja saat beli — PBP-5; saldo awal bukan penjualan; jendela dipendekkan bila catatan toko / tahun buku baru mulai — disebut);
  tren akhir tiap Minggu + hari ini, berdampingan dengan rata-rata hari bon tertagih (`tertagihBon`). Laporan › Mingguan + angka Dasbor `dso`.
- **Dasbor:** kelompok tambahan `kg` (`dbKg`, ikut `DB_IKUT_SARING`, `DB_TAMBAHAN`, `DB_PANAS`); `dbTambahan` kini meneruskan saringan (`H.saring`) — kelompok yang tidak
  ikut saringan tetap mengabaikannya. Saringan Hari ini = Dasbor lama persis (uji).

## Paket P3 · Dasbor & peringatan, sisa kecil (owner 27 Nov 2026 — sensus ulang A4 B44 B48 B67 B97 B98 B104 B129)

Paket ketiga dari delapan sisa sensus ulang 27 Nov. Dijaga `alat-uji/uji_dasbor_p3.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka rupiah
toko tidak dicetak). Tidak ada pintu tulis baru: setelan menumpang dokumen owner yang sudah ada (`aturanToko/pengingat`, `aturanToko/stokUmur`); Dasbor tetap baca saja.

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** yang berbunyi di lonceng (owner saja) = biaya lewat anggaran · susut beras merah · modal per kg lewat batas · harga di
bawah minimum, + "kalau lu ada usulan, tambahkan asal masuk akal" → ditambah **untung per kg di bawah target** & **kas di bawah ambang minimum** · cetak Dasbor **A4 tegak** ·
tren tahunan = **12 batang bulanan + tombol geser** · tombol aksi di kartu = **buka lembar catatnya** di layar asal.

- **Peringatan uang → Pengingat & lonceng (A4).** Modul baru `peringatan-logika.js` (awalan `pw`): `pwSumberPengingat(kini)` menyusun baris sumber pengingat dari fungsi
  layar lain APA ADANYA — `kendaliBulan` lampu merah (+ PPh final `klPph` merah) · `shDasborSusut(merekBulan).merah` · `ckHppLewat` 30 hari terakhir (`PW_HPP_HARI`, jatuh =
  tanggal kedatangan) · `shRingkasHarga.bawah` (+ satu baris "N harga lain") · `klKgBulan.bawah` (target owner > 0) · `klKasMinimum` (ambang > 0). id stabil per bulan & hal
  (Selesai berlaku sampai keadaannya berganti); kas satu per hari. Satu sumber galat → `tidakTerbaca`, yang lain jalan. Diingat per hari & versi data. `sistem-logika`: enam
  jenis baru di `SS_JENIS_PENGINGAT` (nama SAMA dengan `PW_JENIS`), bawaan nyala · ke Owner · hari 0 (dijaga 0–7), sumbernya HANYA lewat `lokal.peringatan`
  (`SS_JENIS_PERINGATAN`; jenis asing ditolak) — sistem-logika tidak mengimpor modul ini. `app.js` `sumberPeringatan()` = owner saja; ikut `lokal` Menu & lonceng;
  `LC_JENIS` + enam jenis. Kartu **Bulan ini** memuat DAFTAR `peringatanBiaya` (Laporan › Biaya) apa adanya (`dbBulanIni.peringatan`); angka katalog **Peringatan uang (lonceng)**.
- **Modal diam & umur stok dalam rupiah (B48).** `kpi-laba-logika` `klModalDiam(kini)`: nilai = rumus modal tertahan A121 (`klNilaiStokHari` kini juga mengembalikan nilai per
  buku `kunci`); lambat laku = `umBarang` (Stok › Umur & putaran); lapisan = FIFO kedatangan yang tersisa (wadah campuran: umur rata-rata) → ≤ ambang umur · sampai **batas stok
  lama** · lebih tua · tanpa tanggal · kemasan (umur tidak dilacak). PENJAGA Σ lapisan = nilai stok hari ini (`menutup`). Setelan baru `UM_ATUR_BAWAAN.umurTuaHari` (bawaan 60,
  harus > ambang umur; Stok › Umur & putaran › Atur). Dasbor › Mutu usaha: "Lambat laku · N barang · Rp X modal diam" + baris **Umur stok dalam rupiah**; angka katalog **Modal diam**.
- **Pesanan pemasok menunggu (B67) & kartu Pembelian (B44).** `gudang-logika` `gdPesananPemasok(d)`: jumlah, karung, kg, perkiraan Rp (kolom `rp`/`kg` dokumen pesanan; tanpa
  harga disebut), per pemasok + janji terdekat. Baris Tugas gudang `pesanPemasok` membawa kg & Rp; `dbBeli.pesanan` (kartu Pembelian: pesanan menunggu + kabar barang masuk
  dari tablet yang menunggu) — satu sumber. Angka katalog **Pesanan pemasok menunggu**.
- **Nota "jual dulu, tandai" (B129).** Baris Tugas gudang baru `tembus` = `notaTembusBelumCocok` (jual-logika, sumber pita Jual) — tampil di Stok › Tugas gudang & Dasbor ›
  Stok › Gudang; tuntas sendiri saat cocokkan bertanggal ≥ notanya. Angka katalog **Nota "jual dulu, tandai"**.
- **Urut daftar (B97).** `DB_URUT` / `dbUrutkan` / `dbUrutPilih`: stok (hampir habis · terbanyak · nama), piutang (paling mendesak · terbesar · nama), utang pemasok (jatuh
  tempo · terbesar · nama), biaya (urutan pos · terbesar · lampu dulu). Pilihan pertama = urutan lama; diingat per perangkat (`miqbal_baru_dasbor_urut`).
- **Tren tahunan & geser (B98).** `DB_RENTANG` + Tahun (12 batang bulanan); `dbTren('bulan@2')` = mundur 2 jendela (14 hari · 8 minggu · 6 bulan · 12 bulan, maks
  `DB_GESER_MAKS`); batang "berjalan" hanya yang memuat hari ini; `bisaMundur` berhenti di catatan pertama. Geser tidak diingat (buka Dasbor = jendela terbaru).
- **Cetak Dasbor (B104).** Tombol **Cetak** di kepala Dasbor: kartu yang sedang tampil disalin ke `#cetakDokumen` (pola kertas berkop Laporan) dengan kepala `dbCetak` (kop =
  `identitasUsaha`, saringan, saat cetak, cap data); tombol, pita urut & geser tidak ikut; mode terang selama dialog; `@page dasbor` A4 tegak dua kolom (`ringkasan.css`).
  Aplikasi tablet ditolak berkalimat (tidak punya dialog cetak).
- **Tombol aksi (B44).** Hari ini: Tutup hari · Catat uang keluar · Pindah uang (· Rinci karcis) · Bulan ini: Catat biaya · Atur anggaran · Stok: Catat barang masuk · Cocokkan ·
  Daftar belanja · Piutang & utang: Terima bayar bon · Bayar bon pemasok · Pembelian: Catat barang masuk · Pesan ke pemasok · Wadah: Isi ulang & cek. Tiap tombol = tujuan
  `keTujuan` yang sama dengan Menu (izin, peran & sidik jari layar asal tetap berlaku).

## Paket P5 · Stok, gudang & produksi — A20 · A43 · A50 · A56 · A70 · A92 · A125 · A127 · B51 · B72 (owner 27 Nov 2026, sensus ulang 27 Nov; tanpa rules baru, mesin beku tidak diubah)

Dijaga `alat-uji/uji_stok_p5.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka rupiah toko tidak dicetak). Logika baca baru di
`baru/js/layar/stok-pantau-logika.js` (awalan `sg`, tanpa DOM; ikut otomatis di bundel uji lewat `bundel_baru.SG_MODUL`) dan modul daun
`baru/js/layar/kelas-het-logika.js` (awalan `kh`, ikut otomatis bila `stok-adukan-logika` dibundel). Satu-satunya pintu tulis baru = setelan owner
`aturanToko/opnameKejutan` (`susunAturKejutan`); kolom tambahan menumpang dokumen yang sudah ditulis owner / staf tanpa daftar kolom (`penyesuaianStok`,
`penyesuaianKemasan`, `produksiKemasan`) dan hanya ditulis bila diisi.

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** batas simpan kedua **120 hari** (bawaan) · bahan berkelas HET lebih rendah dari label hasil (oplos) **DITAHAN**:
akun staf tidak bisa menyimpan, owner dua ketukan + alasan · opname **didampingi + kejutan** (bawaan 2× sebulan, 3 merek, pengingat owner saja) · rencana beli bulanan
**dibangun sekarang tanpa musim** (musim tetap janji ±Agustus 2027).

- **Kartu stok per merek (A56)** `sgGerak(sampai)` / `sgKartuStok(kunci, dari, sampai, rinci)`: gerak buku karung PERSIS aturan `hitungStokKarungPerMerk` — kedatangan (baris
  bukan bal, `hitungHppMerkDalamBatch`: harga beli/kg + modal/kg dengan bongkar), nota karung · repack · literan, adukan & pindah buku (`sumberList` / `kgDipakai`),
  retur utuh, hitungan gudang / timbang tutup hari / penyesuaian (`selisihKg`), adukan jadi karung utuh ke `merkTujuan`. Nota, adukan, retur & cocokkan hanya memotong
  buku yang LAHIR dari kedatangan (buku yang lahir dari adukan jadi karung tidak dipotong notanya — urutan mesin). Dijumlah per gram; sisa berjalan terakhir = buku
  mesin (`menutup`; beda ≤ 0,01 kg = pembulatan, disebut). Stok › Gudang › **Kartu stok** (owner): 7 / 30 / 90 hari / semua, "per nota" (bawaan: nota satu jalur
  sehari digabung). Asap cadangan 25 Nov: 131 buku semua menutup.
- **Barang masuk hari itu (A125)** `sgMasukHari(iso)`: kedatangan bertanggal itu (buku lahir / stok awal / saldo pembuka bukan kedatangan) + timbang & mutu per
  kedatangan (`tmKedatangan`); penjaga = `rekapTimbangMutu` hari yang sama. Laporan › Harian kartu **Barang masuk**, baris rekap & teks WA (`teksRekapHari(R, kop, masuk)`
  — tanpa `masuk` teks lama persis), Dasbor kartu **Barang masuk hari ini** (katalog).
- **Hitung karung mingguan (A127) + didampingi (A70)** `sgHitungMinggu(awal, kini)`: hitungan tumpukan Cocokkan (`sgHitungTumpukan`: bukan timbang tutup hari, bukan wadah,
  bukan rework) Senin–Minggu per merek — buku vs dihitung, selisih kg & karung, siapa menghitung, didampingi, hama; merek berisi yang belum dihitung; opname kejutan
  minggu itu. Laporan › Mingguan kartu **Hitung karung vs kartu stok**. Cocokkan: isian **Dihitung oleh / Didampingi** (boleh kosong, orang yang sama ditolak, ≤ 40 huruf,
  pilihan cepat = nama hitungan sebelumnya `ccCalonOrang`) → kolom `dihitungOleh` / `didampingi` di tiap dokumen beras & kemasan kiriman itu (`ccBacaCatat`;
  `susunSimpanCocok(…, catat)` argumen ketujuh). Riwayat hitungan menyebutnya.
- **Batas simpan kedua + hama (A43)** `stok-logika`: `UM_ATUR_BAWAAN.batasSimpanHari` 120 (2–730, wajib > ambang lambat laku; setelan `aturanToko/stokUmur` yang
  sama), `umBarang` → `lewatSimpan` & `kgLewat` (lapisan FIFO yang umurnya lewat; wadah campuran = isinya), `umRingkas.lewatSimpan`, kartu kelima **Mana yang lewat batas
  simpan?** (merah). Hama per tumpukan: Cocokkan › Tumpukan gudang pilihan `UM_HAMA` (tidak ada · kutu · ngengat · tikus · hama lain) → kolom `hama`; `umHama()` = hitungan
  tumpukan terbaru yang mencatat hama. Tugas gudang: + **Stok lewat batas simpan** & **Tumpukan berhama** (14 baris bersama nota "jual dulu, tandai" P3, `uji_gudang_label_patuh` ikut diperbarui),
  Dasbor › Mutu usaha baris umur menyebut lewat batas simpan; angka katalog `lewatSimpan`. Cadangan 25 Nov: belum ada stok yang lewat 120 hari (tertua 68 hari).
  Beda dengan **stok lama** P3 (`umurTuaHari`, bawaan 60 hari): itu batas lapisan rupiah modal diam di Dasbor; batas simpan = tanda merah kedua untuk barangnya.
- **Opname kejutan (A92)** `sgKejutanAtur` / `susunAturKejutan` / `sgKejutanTanggal` / `sgKejutanMerek` / `sgKejutanRentang` / `sgSumberPengingat`: owner menyalakan sekali
  (Stok › Tugas gudang, kartu hanya untuk owner); perangkat owner membuat BENIH rahasia (`crypto.getRandomValues`) → tiap bulan `kaliSebulan` (1–31) tanggal & tiap tanggal `nMerek` (1–50)
  merek berisi (buku sampai kemarin) diundi TETAP dari benih (kocok Fisher–Yates `sgKocok` di atas FNV-1a `sgAcak`: tanpa kembar, tanpa menulis tiap bulan). Batasnya penjaga salah
  ketik saja (owner 27 Nov: "gak boleh lebih?"). Staf tidak bisa membaca `aturanToko/opnameKejutan` (rules
  aturanToko read = daftar id, dijaga statis). Selesai = merek itu dihitung di Cocokkan tumpukan sampai `SG_KEJUTAN_TENGGANG` 2 hari sesudahnya, selain itu terlewat.
  Pengingat jenis `kejutan` (Sistem › Pengingat, bawaan ke Owner saja) lewat `lokal.gudang`, sumbernya ditambah app.js HANYA untuk akun owner; ikut lonceng.
  Simpan ulang mempertahankan benih (undian tidak berubah); "undi ulang" = benih baru. Pengingat opname rutin tiap N hari tetap jalan.
- **Rencana beli bulan depan (A20)** `sgRencanaBeli(kini)`: pemakaian per merek (nota + adukan + pindah ke karung belakang / wadah − retur utuh; pindah buku ke MEREK lain dan
  selisih cocokkan bukan pemakaian) ÷ hari tercatat 3 bulan selesai terakhir; bulan terakhir berubah tajam (< ½ / > 2× rata-rata) = laju bulan terakhir; tanpa pemakaian
  bulan terakhir & bulan ini = berhenti dipakai (tidak diramal, disebut). Beli = laju × hari bulan depan + cadangan (batas bawah hari stok P1, bawaan 7 hari) − perkiraan sisa
  awal bulan depan, dibulatkan ke karung penuh; rupiah = perkiraan × harga beli terakhir. Tanpa musim (kalimatnya tampil). Harga › Belanja kartu **Rencana beli <bulan>**.
  **SBW-1 (8 Des 2026)**: nama IR64 berganti tiap kiriman, jadi berhenti dipakai = JUGA buku habis (≤ 0,004 kg) & tak ada beras KELUAR (terjual / diaduk / dipindah ke
  wadah) `JENDELA_LAJU_HARI` (14) hari terakhir — angka yang sama dengan tanda 'lama' varian & laju Gudang, bukan angka baru. Nama tanpa pemakaian di
  bulan acuan yang sudah dipakai bulan ini = arah `baru`, laju = pemakaian bulan ini ÷ hari berjalan. Karung yang dibuka ke belakang wadah lalu DIKEMBALIKAN ke tumpukan (baris
  kartu `karung` ber-`dari` buku karung belakang / wadah) mengurangi pemakaian. Retur pembeli & karung kembali bukan tanda "masih dipakai".
  **Rencana beli per KELAS (keputusan owner 9 Des 2026)**: patokan belanja owner = HARGA, bukan merek — nama merek / varian dari pemasok berganti tiap kiriman, jadi
  ramalan per nama menyarankan nama yang tidak akan datang lagi. Tiap buku dikelompokkan `kmKelasMerk` (nama wadah, kelas tanpa wadah, peta owner, tebakan — tebakan
  dipakai & DITANDAI di rincian); buku per ukuran ("Merek 25 kg") ikut kelas induknya tetapi jadi baris SENDIRI (karung 25 & 50 kg datang & dibeli terpisah) — kecuali
  yang sudah DIGABUNG balik ke induknya (`ukuranDigabung`): pemakaiannya ikut baris induk (kelas, atau nama induk bila tanpa kelas), kedatangannya tidak menentukan
  berat & patokan induk. Nama tanpa kelas berupa buku ukuran dibulatkan dengan karung ukurannya & "pilih kelas induknya (X) ›" membuka lembar induk. Pemakaian
  kelas = Σ SEMUA anggota (nama yang bukunya sudah habis / berganti tetap ikut — pemakaian kelas bersambung), sisa = Σ sisa buku anggota; laju / arah / butuh /
  cadangan / kurang = rumus yang sama di tingkat kelas (`hitung`, satu rumus untuk kelas & nama). Aturan 14 hari SBW-1 hanya untuk NAMA tanpa kelas; kelas berhenti =
  bulan selesai terakhir & bulan ini tanpa pemakaian. Karung = berat yang PALING SERING datang di kelas itu dalam bulan acuan s.d. hari ini (seri → yang terakhir;
  `sgBeratLazim`), disebut bila bukan 50 kg. Patokan harga = harga beli terakhir kelas (kedatangan nyata terbaru — riwayatModal anggota, kedatangan yang sama dengan
  `kmHargaLaluKelas`; stok awal / saldo pembuka bukan patokan — kecuali kelas / nama tanpa kedatangan nyata sama sekali: "harga stok awal …" / "modal saldo pembuka 1 Jan
  — bukan harga beli: kedatangan <tahun> sudah diarsip tutup buku"; kedatangan yang membawa beberapa nama sekelas = rata-rata tertimbang kg, disebut "rata-rata N baris")
  per kg & per karung + tanggal, nama asal, pemasok, ▲▼ rata-rata vs rata-rata kedatangan SEBELUMNYA + pemasok lain; baris
  ukuran = kedatangan buku ukurannya (tanpa kedatangan sendiri → harga kelas induk). Rupiah = karung × berat × patokan. Nama yang belum punya kelas (atau owner
  memilih tanpa kelas) tetap per nama di bagian "Belum punya kelas" + "pilih kelas ›" / "Petakan kelasnya di Katalog › Kelas mutu ›". Kalimat
  "Rencana beli <Bulan>: N karung · X kg · ±Rp… (K kelas + M nama)" — K = kelas UNIK (kelas yang juga dibeli karung per ukuran disebut di judul "N juga karung 25 kg").
  Bentuk kembalian diperluas (`daftar` = baris kelas lalu nama, `kelas`, `nama`, `tanpaKelas`, `total.kelas/barisKelas/ukuranTeks/nama`, `patokan.nBaris/baris/
  saldoPembuka`, `petakanKe`; field lama tetap), diingat per versi data & hari; riwayatModal membaca baris kedatangan dari satu lintasan per versi
  (`hpKedatanganPerMerk`, stok-hpp-logika) — rencana tidak memanggil kmHargaLaluKelas / kmRiwayatKelas / kmAnggota. Kartu: baris kelas dilipat bawaan (juga sesudah
  "tutup rincian", pindah keluarga, ke Kelas mutu), ketuk = rincian (anggota dipakai bulan acuan & bulan ini, buku ada / habis / sudah digabung, tebakan, 3 baris
  kedatangan terakhir — kg terbesar dulu, pemasok lain); baris masuk bergiliran & rincian meluncur, diam bila "kurangi gerakan" / saklar Animasi.
  Dijaga `alat-uji/uji_rencana_kelas.py` (logika + kartu harga.js ASLI di jsc + statis + kontrol + asap cadangan).
- **Stok yang dipesan (B51)** `sgPesananRp(kini)`: pesanan pelanggan belum jadi nota (`pesananBelumTuntas`) ber-baris katalog × modal di buku (karung `hppTerakhirPerKg`,
  kemasan `hppRataRataPerUnit` = nilai neraca), sisa & kurang; pesanan tanpa barang katalog disebut. Tugas gudang baris pesanan + angka katalog `pesananRp`.
  "Dipegang" keranjang / struk parkir tetap per perangkat (bukan pesanan).
- **Produksi per bulan + rencana produksi (B72)** `sgProduksiBulan(key)` / `sgProduksiDeret` / `sgRencanaProduksi`: angka bulan = `kemasRentang` (Laporan › Pondasi, satu
  aturan baris pengemasan) + per adukan susut % · kantong · upah · sampel isi · oplos · lebih berat; penjaga Σ per adukan = kemasRentang. Rencana produksi = "aduk N unit"
  yang SAMA dengan Stok › Gudang (laju 14 hari × `HARI_TARGET` − sisa) untuk kemasan yang diaduk sendiri 90 hari terakhir, bahan = campuran adukan terakhir hasil itu
  (kg bahan memperhitungkan susutnya), kantong & sisanya — dihitung, tidak disimpan. Stok › tab **Produksi**; Dasbor kartu **Produksi bulan ini** (katalog).
- **Adukan: isi sesuai label, tanpa oplos (A50)** `stok-adukan-logika`: per baris hasil **timbang sampel** (kantong + berat seluruh, boleh kosong; sebagian / di luar 50–150 %
  ditolak) → rata-rata per kantong, KURANG ISI bila < ukuran − 0,005 kg (ditandai, tetap tersimpan) → kolom `sampelIsi {unit, kg}`; hasil **lebih berat** dari bahan (berapa pun,
  juga di bawah 15 %) ditandai; **kelas** `khCekAdukan` (bahan: peta HET owner atas satuan pemetaan merek = aturan `hetUnit`, kemasan dibongkar: kelas label; hasil: kelas
  mutu Atur label bila diisi, selain itu peta HET nama hasil). Bahan lebih rendah dari label = OPLOS: staf (`batasHasil` > 0) DITAHAN, owner ketuk dua kali + alasan ≥ 5 huruf
  → dokumen pertama `oplos {teks, alasan}`. Premium dikemas medium tidak ditandai; belum dipetakan disebut. `jenisProduksi` diekspor untuk Produksi.
- Dasbor: kelompok tambahan `gudang5` (`dbGudang5`, tidak ikut saringan) — widget `kMasukHari`, `kProduksi`, `pesananRp`, `lewatSimpan` hanya lewat "+ Tambah kartu"
  (susunan bawaan tidak berubah, dijaga uji).
- Belum dicoba di data asli (cadangan baca saja): menulis setelan opname kejutan, Cocokkan dengan pendamping & hama, adukan bersampel / oplos dari tablet staf.

## Paket P6 · Rutinitas, tutup hari & halaman staf (owner 27 Nov 2026 — sensus ulang A82 A119 A143 B116)

Paket keenam dari delapan sisa sensus ulang 27 Nov. Dijaga `alat-uji/uji_rutin_staf.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka rupiah
toko tidak dicetak). **Butuh rules v25** (= v24 + dokumen `aturanToko/rutin` terbaca Penjaga laci & karyawan + koleksi `rutinCek` + fungsi `stafCekRutin`; salinan
`firestore.rules.v24`, `docs/uji-rules-v25.md` kasus ★O, `periksa_rules.py` & `uji_rules_emulator.py` bagian V25) — owner menerbitkan di Console SEBELUM merge.

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** halaman tugas staf **sama untuk semua** (Penjaga laci & karyawan, termasuk janji bayar & sisa bon) · alarm selisih
laci berulang bawaan **3 malam berturut-turut / 4 dari 7 malam** (setelan owner) · daftar rutin dicentang **owner + Ben + karyawan** (→ rules v25) · alasan selisih bebas
**owner + catatan dari tablet** (tablet tetap hitung buta).

- **Daftar centang rutin (A143).** Modul baru `rutin-logika.js` (awalan `rn`). Butir = `aturanToko/rutin` (owner) atau `RN_BAWAAN` (30 butir disusun Claude dari ritual yang
  sudah ada + yang lazim — sumber 30 butir dokumen riset owner tidak ada di repo). Putaran: harian = tanggal · mingguan = tanggal **Senin** · bulanan = `YYYY-MM`; jatuh
  mingguan pada `hari` 1–7, bulanan pada tanggal 1–28 (0 = akhir bulan). Lewat = sudah jatuh & belum dicentang (jatuh sebelum `RN_MULAI` 27 Nov tidak ditagih). Untuk siapa:
  `semua` (Penjaga laci & karyawan), `penjaga`, `owner` (owner melihat & boleh mencentang semuanya). Centang = SATU dokumen `rutinCek` { id, tanggal, jam, butir, periode,
  catatan } + atribusi (`susunCentangRutin`; dua centang bersamaan = yang PERTAMA dihitung); batal = owner hapus (`susunBatalRutin`). Butir **otomatis** tidak dicentang
  tangan — terbaca dari layarnya: hitungan laci tablet (persetujuan `hitungLaci` hari itu, yang ditolak tidak), tutup hari (`tutupHari`), cek wadah (`wbCekHari`), karcis
  hari ini (`daftarKarcis`), cek mingguan gudang (`gdCekGudang` ≥ Senin), cadangan (`cadanganCatatan`, owner), opname (`gdOpname`), cek aturan bulanan (kalender kepatuhan,
  kelompok `aturan`); yang tidak terbaca akun itu disebut "owner", tidak dihitung. Tempat: kartu **Rutin** di Menu akun staf; owner **Menu › Toko ini › Rutin** (Hari ini ·
  Siapa mencentang 14 hari · Atur daftar ≤ 40 butir); Dasbor › Mutu usaha baris **Rutin hari ini** (x dari y · lewat · harian manual yang terlewat kemarin, `rnDasbor`).
- **Alarm & tren selisih laci (A119).** Modul baru `laci-logika.js` (awalan `lh`), baca saja dari cache (Dasbor tidak memuat tutup-hari-logika): selisih tiap malam = dokumen
  `tutupHari` apa adanya (bentuk `bacaTutup`), batas maaf = `aturanToko/tutupHari.maafSelisih`. Alarm = malam tutup berturut-turut yang lewat batas ≥ N, ATAU ≥ M dari W malam
  terakhir — bawaan 3 / 4 / 7 (`LH_BAWAAN`; setelan owner `aturanToko/selisihLaci` lewat Uang › Tutup hari › Atur, kiriman yang sama dengan `susunAturTutup` — penyusun itu
  tidak diubah); malam > 30 hari tidak ikut alarm. "Malam" = hari yang DITUTUP. Kartu baru **Selisih laci** di Uang › Tutup hari (semua tata letak, di samping "Malam-malam
  sebelumnya"): pita alarm, batang 7 / 30 malam (lebih ke atas, kurang ke bawah, dimaafkan abu), per orang yang menghitung (tablet = nama Penjaga laci), malam yang belum
  dijelaskan + yang sudah. Pengingat & lonceng OWNER saja: jenis `laci` & `jelaskan` (`SS_JENIS_LACI`; `lhSumberPengingat` diteruskan `app.js` lewat `lokal.peringatan`,
  sistem-logika tidak mengimpornya). Dasbor › Hari ini: baris **Selisih laci** + 7 titik malam (`lhDasbor`).
- **Alasan bebas, catatan tablet & cari besok (A82).** Lembar Tutup hari: isian "atau tulis alasan sendiri" (120 huruf, tersimpan di `alasanSelisih` apa adanya) + pilihan
  **"Belum ketemu — cari besok"** (`LH_CARI`; alasan bawaan lama "Belum tahu — dicari besok" ikut). Malam itu ditagih pengingat `jelaskan` mulai besok sampai owner menulis
  penjelasan susulan di kartu Selisih laci (`susunJelaskanLaci`: dokumen `tutupHari` malam itu ditulis ulang apa adanya + `penjelasan { teks, tanggal, jam }`, riwayat tidak
  bertambah; terdaftar di `peta_akses` OWNER_JALUR). Tablet: isian **Catatan untuk owner** (160 huruf) di kartu Tutup hari — ikut dokumen hitungan (`catatan`; rules v16
  `stafHitungLaci` tidak membatasi kolom), tampil di pita hitungan owner, dibawa "Pakai hitungan ini" (`hitungCatatan`) ke `tutupHari.dariTablet.catatan`. Tablet tetap tanpa
  angka seharusnya / selisih.
- **Halaman tugas staf (B116).** Modul baru `tugas-staf-logika.js` (awalan `ts`, baca saja) + panel `rutin-panel.js`: kartu **Tugas hari ini** PALING ATAS Menu akun staf —
  rutin yang belum · wadah literan perlu diisi + cek saat tutup · pesanan dikirim hari ini / besok + antar di jalan / gagal · janji bayar hari ini / lewat (nama + sisa bon) ·
  karcis belum dirinci · barang titipan belum diambil; tiap baris membuka layar staf yang sesuai; tombol **MULAI JUALAN ›**. Semua sumbernya sudah di daftar baca staf (+ v25).
  `app.js`: staf (Penjaga laci / karyawan) yang baru masuk MENDARAT di Menu (halaman tugas) — **sekali per orang per hari** (masuk lagi sesudah kunci 5 menit tetap ke layar
  terakhir).
- **Akses & data.** `akses.js`: `DOK_STAF_RUTIN`, `BACA_RUTIN` (disambung `pendengarPeran` untuk ben & karyawan), `BUAT_STAF.rutinCek`, `CEK_RUTIN_KOLOM` + `cekRutinSah` di
  `periksaKiriman`. `koleksi.js`: `rutinCek` kelas tetap. `bundel_baru.py`: `LH_MODUL` / `RN_MODUL` ikut otomatis. `index.html`: modulepreload 4 modul baru.
- **Belum dicoba di data asli:** centang dari tablet (butuh v25 terbit), alarm & pengingat di HP owner, mendarat di halaman tugas di CPad, cetak slip hitungan laci dengan catatan.

## Paket P7 · Pelanggan & HET — A15 · A108 · A132 · B18 (owner 27 Nov 2026, sensus ulang 27 Nov; tanpa rules baru, mesin beku tidak diubah)

Dijaga `alat-uji/uji_pelanggan_het_p7.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka rupiah toko tidak dicetak). Logika baru tanpa DOM:
`baru/js/layar/het-jual-logika.js` (awalan `hj`, baca saja), `baru/js/layar/usul-bon-logika.js` (awalan `ul`), `baru/js/layar/halaman-pelanggan-logika.js` (awalan `hn`,
baca saja), + `pgOrangBulan` di `laba-pelanggan-logika.js` dan `fkHentiBon` / `fkHentiBonTeks` di `faktur-logika.js`. Pintu tulis baru (owner saja, koleksi tidak
bertanggal): kartu `pelangganCatatan` lewat "Pakai usul" / "Buka lagi" (rules: ubah kartu = owner) dan setelan `aturanToko/usulBon` (staf tidak membacanya — daftar baca
aturanToko staf tidak berubah, dijaga statis).

**Keputusan owner (satu AskUserQuestion 27 Nov 2026):** harga nota / nego di atas HET **cuma ditandai** (nota tetap tersimpan siapa pun yang mencatat) · usul batas bon
memakai **aturan bawaan** (lihat 3 bulan · naik 25 % bila 3 bon terakhir tepat waktu & pernah ≥ 80 % batas · turun 25 % bila 2 dari 3 telat · henti bila lewat stop bon /
macet) · usul HENTI yang dipakai = **bon baru ditahan** sampai owner membuka lagi · halaman pelanggan **owner lengkap, staf tanpa laba**.

- **HET di nota (A15)** `hjNilaiBaris(p)`: harga per kg = harga satuan yang dibayar (keranjang `hargaSatuan`; nota tersimpan `hargaAsliSatuan + negoSelisih` — sesudah
  harga pelanggan usaha / grosir / nego, sebelum potongan nota) ÷ kg satuannya (karung = berat label, kemasan = ukuran, literan = `rasioPakai` nota, repack = per kg); kemasan
  berbonus = unit yang dibayar. Merek = nama baris katalognya (kemasan = nama produk, literan wadah = nama WADAH, buku per ukuran `Merek 25 kg` = merek induknya, `petaUkuran`).
  Penilaian = `hetNilai(perKg, hetAtur().peta[hetUnit(merek).unit])` — SATU rumus dengan Harga › HET & Dasbor (tidak ada angka HET di modul ini, dijaga statis).
  Wadah yang dijual & barang pengganti retur tidak dinilai; nota nominal kasir darurat & nota lama tanpa harga satuan = "tidak bisa dinilai" (disebut). Jual › Bayar
  (`hjKeranjang`) dan lembar nego (`hjSatuHarga`) menampilkan tandanya **di akun owner saja** — akun staf tidak membaca `aturanToko/het` (rules), di perangkat staf semuanya akan
  terbaca "belum dipetakan"; nota staf tetap dinilai di rekap mingguan (owner). Tidak ada kolom baru di nota: tanda = penilaian ulang dengan setelan HET yang berlaku.
- **Rekap HET per minggu (A132)** `hjMinggu(awal)` (Senin–Minggu, diingat per versi data) & `hjRiwayat(iso, 8)`: baris nota beras minggu itu — literan wadah campuran yang
  dipecah per merek asal (`takaranId`) = satu baris — Σ di atas · sama/di bawah · belum dipetakan · bukan beras HET · tidak bisa dinilai = semua baris; kg & rupiah di atas HET
  (Σ selisih per kg × kg dibayar), jumlah nota, per merek. Peta kelas kosong = keadaan "belum" ("BUKAN berarti patuh"). Laporan › Mingguan kartu **Kepatuhan HET** + riwayat 8
  minggu (ketuk = pindah minggu). Cadangan 25 Nov: peta kelas HET toko KOSONG → semua minggu "belum dipetakan" (16 kelas/merek dijual minggu terakhir).
  **TUGAS OWNER: petakan kelas di Harga › HET** — tanpa itu tanda Bayar, rekap mingguan, alarm dekat HET, dan oplos P5 tidak pernah menyala.
- **Usul batas bon bulanan (A108)** `ulDaftar(kini)` / `ulAtur` / `ulSusunAtur` / `ulSusunPakai` / `ulSusunBuka`: orang yang ber-bon dalam periode, masih punya sisa, berbatas
  owner, atau sedang dihentikan. Batas = yang berlaku di kasir (`fkInfoKredit`: angka owner / 2× rata belanja bulanan). Riwayat bayar = 3 bon terakhir yang lunas lewat
  pembayaran (`pnKebiasaanBayar`, satu rumus dengan "diperkirakan telat" B35); pemakaian = sisa bon tertinggi sejak awal periode (`ulPuncak`, urutan waktu buku bon mesin; uang yang dibayar di meja saat beli mendahului notanya — PBP-4) ÷
  batas. Urutan putusan: dihentikan → HENTI (`fkStopBon` / status macet `semuaBon`) → TURUN (≥ 2 dari 3 telat) → NAIK (3 lunas, 0 telat, pakai ≥ ambang) → TETAP (riwayat
  < 3 disebut). Naik dibulatkan ke ATAS, turun ke BAWAH (paling rendah satu langkah). Setelan `aturanToko/usulBon` (bulan 1–12, naik 1–200 %, ambang 1–100 %, turun 1–90 %,
  langkah Rp1.000–Rp1.000.000), bawaan disebut "bawaan". Pelanggan › Bon › tab **Usul batas** (owner): "Pakai usul" = kartu `batasKredit` baru (atas batas rumus = jadi angka
  owner, yang juga meloloskan syarat bon baru — disebut) atau `bonDihentikan { tanggal, jam, alasan }` + jejak `usulBon { bulan, jenis, dari, ke, … }`; usul yang sama
  tidak bisa dipakai dua kali sebulan. **Henti**: `kunciKr1` (jual-logika) menolak bon baru sebelum batas & syarat (`fkHentiBon`); pintu owner yang sudah ada tetap (owner
  membuka sekali / persetujuan owner atas permintaan bon staf). "Buka lagi" dari tab Usul atau halaman pelanggan menghapus `bonDihentikan` (`hentiDibuka` mencatat kapan).
- **Halaman pelanggan (B18)** `hnHalaman(kini, kunci, nama, { laba })`: bagian di atas kartu orang (Pelanggan › Kenali › ketuk nama; tautan "halaman pelanggan" di lembar bon):
  nota terakhir (per nota, tanggal · isi · total · cara bayar · faktur), belanja 12 bulan per bulan (batang) & per tahun (tahun tutup buku = ringkasan tutup buku, Σ nota tanpa
  potongan retur, disebut), pesanan belum jadi nota (`pesananBelumTuntas` mesin) + uang muka + order rutin aktif, bon (sisa, nota terbuka & lewat jatuh tempo, batas & sumbernya,
  kebiasaan bayar, faktur terbuka, stop / henti), usul batas bulan ini (owner). Belanja & laba per bulan = `pgOrangBulan` — aturan baris `pelangganBulan` apa adanya (retur ikut
  nama di nota asalnya); uji membandingkan tiap pembeli tiap bulan dengan Laporan › Laba › Per pelanggan (kotak pasir & cadangan toko). Laba kotor 1 / 3 / 12 bulan HANYA
  untuk owner: untuk staf `hnHalaman(…, { laba: false })` tidak mengembalikan angka laba sama sekali.
- Belum dicoba di data asli (cadangan baca saja): menulis "Pakai usul" / "Buka lagi" / setelan usul bon, kasir menolak bon orang yang dihentikan, tanda HET di Bayar sesudah
  owner memetakan kelas.

## Paket P8 · Arsip, audit & bagikan (owner 27 Nov 2026 — sensus ulang A94 B13 B81 B103)

Paket kedelapan dari delapan sisa sensus ulang 27 Nov. Dijaga `alat-uji/uji_arsip_audit_p8.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka
rupiah toko tidak dicetak). **Butuh rules v26** (= v25 + `fotoBon` create untuk Penjaga laci lewat `stafFotoNota` + koleksi `fotoTanda` (`stafTandaFoto`) + koleksi
`dasborPublik`; salinan `firestore.rules.v25`, `docs/uji-rules-v26.md` kasus ★FD, `periksa_rules.py` & `uji_rules_emulator.py` bagian V26, prosedur pulih darurat v26) —
**TERBIT 27 Nov 2026 ±16.02 WIB** sebelum merge (isi aktif = repo, sidik `6e71bf92`; Playground ★FD1–★FD2, sisanya emulator).

**Keputusan owner (dua AskUserQuestion 27 Nov 2026):** A94 foto nota **owner + tablet Penjaga laci**, foto tetap di Firestore, arsip foto **terpisah** dari cadangan berkas (unduh per
bulan) · B81 log **cari per tanggal saat dibuka**, saring orang / jenis / satu catatan, cadangan berkas membawa log **30 hari** · B13 omzet per perangkat **dibangun** · B103
tautan beku Dasbor: **owner mencentang bagian** tiap bikin (bawaan omzet & nota · kg · laba kotor), nama orang tidak pernah ikut, berlaku **1 · 7 · 30 · 90 hari (bawaan 7)**,
**owner saja** yang bikin & cabut.

- **Foto nota kedatangan (A94).** Modul baru `arsip-foto-logika.js` (awalan `af`) + panel `foto-nota-panel.js` di Stok › Barang masuk: kartu **Foto nota** untuk satu
  kedatangan (tunai ATAU bon) sesudah disimpan, dan di koreksi kedatangan (owner). Foto dikecilkan seperti foto bon pemasok (`foto-bon-logika`, ± 300 KB), disimpan di
  `fotoBon` dengan `idBon` = id kedatangan. Owner melihat / memperbesar / menghapus (dibaca saat diketuk); **Penjaga laci (tablet) hanya menambah** — rules v26: idBon wajib
  id kedatangan, kolom dibatasi, baca & hapus owner; karyawan tidak. Tiap foto ditulis bersama **TANDA** ringan `fotoTanda` (id foto, idBon, jenis tunai/bon/kas/saldoAwal,
  tanggal, byte — TANPA gambar; `afTandaDari`) dalam SATU kiriman (`firebase.js simpanFotoBon(data, tanda)`; Penjaga laci dijaga `fotoNotaSah` / `tandaFotoSah`, satu baris
  jejak kiriman); hapus foto ikut menghapus tandanya. Foto bon pemasok & nota kas kecil dari HP owner juga bertanda (app.js `AF.afTandaDari`).
  **Belum berfoto** (`afBelum`): kedatangan nyata 30 hari terakhir (bukan stok awal / lahir buku / tutup buku) tanpa tanda + nota kas kecil "nota ada" tanpa foto
  (`pengeluaranHarian.fotoNota`). Tampil di Dasbor › Mutu usaha (baris **Nota & bon belum berfoto**) dan **Menu › Toko ini › Cadangan & simpanan › Arsip foto** (daftar + tombol
  foto ›, membuka koreksi kedatangan di Stok). **Arsip foto per bulan** (`afBulan`, `afBerkasArsip`): tombol unduh membaca foto bulan itu SEKALI (`fb.bacaFotoBulan`, rentang
  tanggal foto, owner) → satu berkas HTML mandiri (foto tampil tanpa internet, nama di-escape, daftar JSON di dalamnya). Foto lama tanpa tanda didaftarkan saat bulannya
  diunduh (`afSusunTandaKurang`, ≤ 200 sekali kirim) — sampai itu kalimat "belum berfoto" menyebut kemungkinannya. Cadangan berkas TETAP tanpa foto.
- **Log aktivitas lebih dari 150 (B81).** Modul baru `jejak-cari-logika.js` (awalan `jc`, modul daun). Pendengar tetap 150 terbaru (koleksi.js tidak berubah). Menu › Toko
  ini › Perangkat & antrean › **Jejak pencatat**: kartu **Cari log hari lain** — pilih tanggal → `fb.bacaLog({ dari, sampai })` membaca log satu hari SETEMPAT (rentang `pada`
  UTC dari jam perangkat WIB, `jcRentangHari`, ≤ 3.000 tulisan; terpotong = disebut), saring orang · jenis catatan · kata (teks / id catatan), dan **riwayat ›** satu catatan
  (`fb.bacaLog({ idDok })`). Jumlah baca disebut di layar. **Cadangan berkas** membawa `logAktivitas` 30 hari terakhir + `logRentang` (`aaSertakanLog` / `jcSertakanLog`;
  gagal baca = berkas tetap jadi, gagalnya tertulis); `isiDariCadangan` memasoknya lagi saat cadangan dibuka.
- **Omzet per perangkat (B13).** Modul baru `omzet-perangkat-logika.js` (awalan `orp`, baca saja): Σ `hargaTotal` nota berlaku (`ambilPenjualan`, sama dengan omzet per lokasi)
  per kolom `perangkat` pencatat, SEBELUM retur; nota kasir darurat (`asalDarurat` / id `d-`) dikenali; nota lama tanpa nama = "tidak tercatat"; nota unik per grup. Jenis
  (Mac / komputer · tablet · HP · kasir darurat · HP kasir lama) = TEBAKAN dari nama & denyut (`perangkatStatus.aplikasi`), disebut tebakan. Kartu **Omzet per perangkat**
  (hari ini · bulan ini · bulan lalu, batang bergerak) di Menu › Toko ini › Perangkat & antrean › Perangkat.
- **Tautan beku Dasbor (B103).** Modul baru `dasbor-publik-logika.js` (awalan `dpb`) + halaman tamu `baru/dasbor-publik.html` (skrip klasik `js/dasbor-publik-halaman.js`, CSP
  & pola sama dengan `bon.html`: kode di bagian #, satu GET REST tanpa kredensial, 403/404 = "tidak berlaku"). Satu dokumen `dasborPublik/<kode 22 huruf>` (kode = `bpKodeBaru`)
  berisi angka yang DIBEKUKAN saat dibuat (tidak pernah diperbarui): per bulan (bulan ini + 3 sebelumnya) omzet & nota (`lpRekapRentang`), kg (`kbBiayaKgBulan` — sama dengan rapor bulanan & biaya per kg, LBH-6), laba kotor &
  margin / laba bersih (`klMarginBulan`); posisi stok (kg & nilai beras karung dari `daftarBarang` yang sama, nilai semua stok `neracaPada` — DB-5/LBH-8), piutang & utang pemasok (`neracaPada`), kas (`saldoKantong`) — HANYA bagian yang
  dicentang, tanpa nama orang. `sampai` = jam (Date → timestamp); rules v26 menolak get sesudahnya dan menolak tulis > 91 hari. Ditulis penulis pusat APA ADANYA (tanpa
  atribusi, seperti `bonPublik`). Kelola di **Menu › Toko ini › Cadangan & simpanan › Tautan Dasbor** (pratinjau angka, YAKIN dua ketuk, salin / WhatsApp, cabut, bersihkan yang
  lewat); Dasbor punya tombol **Bagikan** ke sana. Owner saja.
- **Akses & data.** `koleksi.js`: `fotoTanda` & `dasborPublik` kelas tetap (owner). `akses.js`: `BUAT_STAF.fotoTanda` (ben), `FOTO_STAF`, `ID_KEDATANGAN_SAH`, `FOTO_NOTA_KOLOM`,
  `TANDA_FOTO_KOLOM`, `fotoNotaSah`, `tandaFotoSah`, `bolehFotoNota`, penjaga `fotoTanda` di `periksaKiriman`. `firebase.js`: `simpanFotoBon(data, tanda)`, `hapusFotoBon` (+ tanda),
  `bacaFotoBulan`, `bacaLog`, `dasborPublik` tanpa atribusi. `menu.js`: tab Cadangan & simpanan = Cadangan · Arsip foto · Tautan Dasbor (`arsip-audit-panel.js`). `stok.js`:
  `buka('masuk', null, { koreksi })`. `bundel_baru.py`: `AF_MODUL` ikut otomatis bila Dasbor dibundel. `peta_akses.py`: kiriman tanda foto Penjaga laci diukur. `index.html`:
  modulepreload 6 modul baru.
- **Belum dicoba di data asli:** foto dari tablet CPad (butuh v26 terbit), tautan Dasbor dibuka dari HP pihak luar, unduh arsip foto bulan berfoto lama (berkas besar), baca log
  satu hari sibuk di Blaze.

## Paket P4 · Pembelian, pemasok & utang — A5 · A25 · A57 · B40 · B57 · B62 · B63 · B64 · B78 · B134 (owner 27 Nov 2026, sensus ulang 27 Nov b; tanpa rules baru, mesin beku tidak diubah)

Dijaga `alat-uji/uji_pembelian_p4.py` (kotak pasir angka contoh + statis + `--kontrol` + asap cadangan toko; angka rupiah toko tidak dicetak; jam uji dibekukan termasuk
`new Date()` karena umur bon mesin beku memakai jam perangkat). Logika baru tanpa DOM: `baru/js/layar/pembelian-logika.js` (awalan `pb`), dipakai `dasbor-logika.js`
(kelompok tambahan `beli4`), `dasbor.js` (empat kartu), `harga.js` (Bon pemasok) dan `stok.js` (Barang masuk). Pintu tulis baru = setelan owner saja di `aturanToko`
(koleksi tidak bertanggal): kolom `catatStok.tarifBongkar` (dokumen yang sudah dibaca tablet — kolom lain catatStok disalin utuh, juga oleh `susunAturCatat`) dan dokumen
`umurUtang` (staf tidak membacanya — daftar baca aturanToko staf tidak berubah, dijaga statis). Uang, stok, bon, dan `biayaBongkar` kedatangan TIDAK ditulis paket ini.

**Keputusan owner (AskUserQuestion 27 Nov 2026):** kuli bongkar = orang pasar (bukan dari pemasok, bukan karyawan) → **satu tarif toko per karung, sama untuk semua kuli**
(karung 50 kg & 25 kg boleh beda), dicek otomatis dan **cuma ditandai** · upah **borongan tidak perlu** (`SATUAN_UPAH` tetap hari · minggu · bulan; mesin beku memang tidak
membaca satuan upah — hanya total gaji yang dibayar) · kelompok umur utang **bawaan ≤ 7 · 8–30 · 1–3 bln · > 3 bln** + lewat tempo berapa lama · buku pembelian & beban gudang
**"Dasbor aja"**.

**Keputusan yang diambil sendiri:** per pemasok / rata-rata / jumlah pesanan (B62 B134 B63 B64) ikut Dasbor (sebelah kartu Pembelian B68) · bulan berjalan dibanding bulan
lalu **sampai tanggal yang sama** (bulan lalu penuh tetap disebut) · rata-rata per pesanan = perkiraan rupiah pesanan saat dibuat ÷ pesanan yang tidak batal · tarif berlaku
**sejak tanggalnya** (kedatangan lama dicek dengan tarif di harinya) · ongkos kirim bukan upah bongkar · kedatangan tablet yang upahnya masih titipan tidak ditandai ·
piutang yang sudah lewat jatuh tempo **tidak dihitung** sebagai uang masuk · beban gudang memakai tanggal janji **terakhir** (sesudah digeser) · empat kartu Dasbor baru
**tidak masuk bawaan** (owner memasangnya lewat Dasbor › Atur › + Tambah kartu › Kartu Dasbor).

- **Tarif bongkar kuli (A25)** `pbTarifDaftar` / `pbTarifPada(berat, iso)` / `pbTarifKini` / `pbSusunTarif` / `pbCekBongkar(baris, bongkar, tanggal)` / `pbCekKedatangan(b)`:
  `catatStok.tarifBongkar = [{ mulai, berat, rp }]`; tarif satu ukuran pada satu tanggal = entri yang mulai paling akhir ≤ tanggal itu. Upah menurut tarif = Σ karung ×
  tarif ukurannya (baris bal, kemasan jadi & yang ditolak tidak dihitung). Keadaan: cocok · lebih · kurang · belum diisi · sebagian (ada ukuran tanpa tarif — tidak dicek) ·
  tarif belum ditulis · titipan tablet. Stok › Barang masuk (owner & tablet Penjaga laci) menampilkan tandanya di bawah "Upah bongkar" + "pakai Rp… ›" (mengisi kolom);
  kedatangan tetap boleh disimpan. Owner menulis tarif di Barang masuk › "Atur tarif bongkar kuli per karung" (ukuran = isi karung yang bisa dipilih + ukuran yang pernah
  bertarif; kosong = tidak diubah; 0 = tanpa upah; maks Rp100.000/karung = penjaga salah ketik; tanggal & ukuran sama = diganti). Cadangan 25 Nov: tarif BELUM ditulis →
  semua kedatangan "tidak dicek". **TUGAS OWNER: tulis tarif per karung** supaya Barang masuk & Buku pembelian mulai mengecek.
- **Buku pembelian (A57 · B63)** `pbBukuPembelian(dari, sampai, kini)`: semua kedatangan di rentang (bon + dibayar langsung; stok awal / saldo pembuka = "dicatat", bukan belanja;
  lahir buku dilewati) — rupiah per kedatangan = `shNilaiKedatangan` (aturan yang sama dengan kartu Pembelian & "+ Pembelian" HPP periode), Σ dicek = `shPembelian`. Status bayar
  SEKARANG per kedatangan dari sisa bon mesin (`hitungUtangPemasok`): dibayar langsung · bon LUNAS · bon sisa Rp. Ringkas: total, jumlah, rata-rata per kedatangan, bon & sisa,
  langsung, kg & karung, upah bongkar yang beda tarif, pesanan dibuat di rentang & rata-rata per pesanan. Dasbor kartu **Buku pembelian** (ikut saringan Dasbor; bawaan = bulan
  ini s.d. hari ini; 80 baris terbaru digambar, jumlah tetap seluruh rentang).
- **Per pemasok (B62 · B134 · B63 · B64)** `pbPemasokBulan(key, kini)`: per pemasok Rp · kg · kedatangan · rata-rata bulan itu vs bulan sebelumnya (berjalan: s.d. tanggal yang
  sama), % ubah, baru / tidak beli; pesanan ke pemasok yang DIBUAT bulan itu: datang · menunggu · batal (status sekarang = `pesananSemua` Belanja) + rata-rata per pesanan. Σ per
  pemasok dicek = `shPembelian` bulan ini & bulan lalu. Dasbor kartu **Pembelian per pemasok** (bulan = bulan kartu bulanan saringan).
- **Umur utang (B40 · B78)** `pbUmurUtang(kini)` / `pbAturUmur` / `pbSusunAturUmur`: sisa bon SEKARANG (`susunBon` Bon pemasok, mesin yang sama) per pemasok dipecah (1) umur sejak
  barang datang (bon bergulir = sejak kedatangan terakhir; label = `kelompokUmur` piutang) + "tanpa tanggal", (2) belum jatuh tempo · lewat 1–7 · 8–30 · > 30 hari · tempo belum
  disepakati, + lewat paling lama & bon tertua. Σ tiap pecahan = sisa (dicek per pemasok). Setelan `aturanToko/umurUtang { umurBatas: [3], lewatBatas: [2] }` (owner; kosong =
  bawaan). Harga & Pemasok › Bon pemasok kartu **Umur utang per pemasok** (+ "ubah kelompok") & Dasbor kartu **Umur utang pemasok** (sekarang, tidak ikut saringan).
- **Piutang di garis jatuh tempo (A5)** `pbGarisPiutang(B, kini)`: garis Jatuh tempo Bon pemasok + piutang per nota (`pnNota` — aturan jatuh tempo Pelanggan: tanggal nota + tempo
  kartu pelanggan, faktur = jatuh temponya) yang jatuh tempo hari ini s.d. bon bertempo terakhir (paling sedikit 7 hari) sebagai **uang masuk kalau dibayar tepat waktu**.
  Bon & penanda lama tidak diubah urutannya (fungsi tidak menyentuh `B.garis`); hari yang sama = bon dulu (hati-hati). Penanda kedua "uang toko + piutang … pun habis di
  sini" memakai kas + piutang yang sudah masuk menurut tanggal. Piutang lewat jatuh tempo disebut di bawah "hari ini", tidak dihitung. Saklar "piutang ikut garis" (bawaan
  nyala; mati = garis lama persis). Ketuk baris piutang = Pelanggan › Bon orang itu.
- **Beban gudang 7 hari (B57)** `pbBebanGudang(kini)`: hari ini + 6 hari: MASUK = pesanan ke pemasok yang masih ditunggu (`jnPemasokSemua`, tanggal janji terakhir) — kedatangan,
  kg, karung, perkiraan Rp; KELUAR = laju pakai beras karung (`hitungLajuPakai` lintas arsip, jendela Belanja) + pesanan pelanggan terjadwal jalur karung (`poKebutuhan`); isi
  gudang akhir hari = beras karung buku sekarang (wadah literan tidak ikut) + masuk − keluar; hari pertama yang minus disebut. Lewat janji · tanpa tanggal janji · janji di luar
  7 hari disebut terpisah. Dasbor kartu **Beban gudang 7 hari** (perkiraan, sekarang).
- Asap cadangan 25 Nov (simulasi, baca saja): buku bulan berjalan & bulan lalu menutup ke kartu Pembelian, per pemasok menutup, umur utang menutup (belum ada bon lewat tempo),
  garis membawa piutang yang jatuh tempo (yang lewat disebut), beban gudang menyebut beras karung diperkirakan habis dalam 7 hari (belum ada pesanan pemasok yang ditunggu).
- Belum dicoba di data asli (cadangan baca saja): menulis tarif bongkar & kelompok umur utang dari layar, tanda tarif di tablet Penjaga laci sesudah owner menulis tarif,
  empat kartu Dasbor di perangkat owner sesudah dipasang.

## Tanda terima 2 lembar berlogo (28 Nov 2026)
Owner 28 Nov 2026 (kata-katanya): "Fitur cetak catatan barang masuk hapus. Maksud gua cetak catatan cukup bisa di cetak lewat dokumen. Sedangkan cetak 2 lembar … ada
catatannya yang di tulis/catat di barang masuk … Sekalian struk cetak 2 lembar buat jauh lebih rapi dan lebih profesional termasuk adakan logo."
- **Tombol cetak catatan terpisah DIHAPUS** dari kartu tanda terima (`catatanKartu`, aksi `tbmCatatan` / `tbmCatatanWa`, `tbmGarisCatatan`). Surat berkop tetap di
  Laporan › Dokumen › Dokumen kecil › Catatan untuk pemasok (`cpIsiSurat`). Kartu tanda terima kini cukup menyebut "Catatan untuk pemasok · N baris — ikut tercetak".
- **Catatan ikut di KEDUA lembar** (pemasok & toko) dan teks WhatsApp tanda terima, sesudah pembayaran & sebelum tanda tangan. Isinya `tbmCatatan(cpIsiSurat(id))`
  (terima-barang-logika.js): kelompok surat yang DITULIS toko — catatan toko, ditolak saat datang, sudah dibukukan (minus), catatan bebas, permintaan toko. Kelompok "yang
  tertulis di nota" (harga per kg) tidak ikut (aturan 4 tanda terima); kedatangan tanpa catatan tersimpan (`S.ada` false, cuma usul dari timbang) = tanpa bagian catatan.
- **Gaya gambar berlogo**: tiap baris `tbmGaris` bertanda `jenis` 'tt…' → `stModelTandaTerima` (inti/struk-model.js, murni) → `gambarTandaTerima` (inti/struk-kanvas.js):
  pita guilloché, logo toko (`gambarLogoToko`, ikut setelan struk "Sertakan logo"), M.IQBAL Cinzel, TANDA TERIMA BARANG + Nº, pita LEMBAR PEMASOK / LEMBAR TOKO, isian
  bertitik (datang, dari), tabel barang (kg nota besar, "15 karung × 50 kg", hasil timbang), JUMLAH, NILAI NOTA bergaris ganda, pembayaran (titik-titik tulis tangan bila
  tidak terbaca), kotak CATATAN UNTUK PEMASOK, dua tanda tangan bergaris, nama terang supir (lembar toko), kalimat kaki. Pelajaran cetak CPad dipakai: semua teks lewat
  `isiHuruf` (gores tepi `stTebalHuruf`), tanpa Jost 400. Isi & angka = baris teks yang sama (tidak ada angka baru).
- Cetak: printer tablet / jaringan memakai gaya setelan perangkat (`prAtur().gaya`, bawaan gambar); **Bluetooth tetap teks** (kiriman gambar besar lewat Bluetooth sering
  hilang). Dialog cetak HP / Mac gaya gambar = gambar lembar yang sama, satu halaman per lembar (`#cetakStruk.gambar`, jual.css).
- Alat uji: `uji_terima_barang.py` (176, kontrol 57). Belum dicoba: cetak di NT320 asli dari CPad.

## Harga beli per kelas + varian & terlaris per varian (28 Nov 2026)
Owner 28 Nov 2026 (kata-katanya): "tambahkan Harga beli per merek mutu karena saat ini merek itu sering berubah-ubah. Agar ketahuan mana yang naik harga dari pemasok dan
mana yang paling laris terjual … Grand, Royal, Signature itu nama merek yang ada di sistem yang gua namai sendiri (varian merek), bukan dari pemasok." Keputusan owner
(AskUserQuestion 28 Nov): kelompok = **KELAS + VARIAN** — cadangan 25 Nov: Royal ada di IR64 Apex (AJ/55/Ikan Mas Rp14.500) & IR42 Select (Pamanukan/SB Rp16.200–16.300).
- **Kunci** `kmKunciVarian(nama)` (kelas-merek-logika): varian = bagian sesudah " · " TERAKHIR ("AJ · Royal" → Royal); kelas = `kmKelasMerk` → "IR64 Apex · Royal". Buku per
  ukuran ikut induk (`petaUkuran`); nama tanpa varian = dirinya; varian tanpa kelas = "tanpa kelas · …" (disebut supaya dipetakan di Harga › Katalog › Kelas mutu).
- **Riwayat** `kmRiwayatVarian()`: nama dari buku stok karung, kedatangan dari `riwayatModal` (nyata saja — stok awal / fondasi & buku lahir 0 kg tidak ikut). Satu
  kedatangan × satu kelompok = satu garis (kg dijumlah, harga rata-rata tertimbang). ▲▼= dibanding garis SEBELUMNYA di kelompok yang sama, pemasok mana pun.
- **Rentang** `kmHargaVarian(dari, sampai)`: perubahan = harga terakhir di rentang vs kedatangan terakhir SEBELUM rentang; daftar naik terbesar; jumlah kedatangan = mobil unik.
- **Laporan › Harga beli** (tab baru sesudah Kuartal; `lpHargaBeli`, `lpRentangHargaBeli`, `lpKartuKelas`): rentang Bulan ini · Bulan lalu · 3 · 6 bulan · Semua; kartu
  "Naik dari pemasok"; daftar per kelas + varian (Terlaris · Naik terbesar · Nama; ketuk = riwayat 12 kedatangan + nama buku yang terjual); kartu Per kelas mutu (sama dengan
  Stok › HPP). Jualan = `merekRentang` digulung `lpGabungMerek` (jualan literan / wadah sudah ke merek asal lewat `lpMerekBuku`); penjaga Σ kelompok + di luar varian = omzet
  & laba kotor mesin (`lpJagaRentang`). Tanpa rumus uang baru.
- **Barang masuk** (owner & tablet): tanda "Varian ▲ naik Rp… dari IR64 Apex · Royal terakhir (… · merek pemasok · tanggal · pemasok)" (`kmBandingVarian`, kelas baris dipakai
  untuk merek baru). Cuma tanda, tidak memblokir simpan.
- Alat uji: `uji_harga_varian.py` (23 lulus, kontrol 14). Tanpa rules baru, mesin beku tidak disentuh.

## Tablet saat owner pergi (28 Nov 2026, rules v27 + fungsi server)
Owner 28 Nov 2026: penjaga laci "bisa liat nota dari pemasok dan foto nota atas izin gua melalui hak izin akses melalui peran dan hak yang bisa gua atur di akun owner.
Termasuk mencatat, mengatur, ubah harga jika gua izinkan dari notifikasi. Semua atas persetujuan gua." + daftar belanja, usul harga jual; kabar ke HP (buka / ganti jaga
/ tutup, stok habis & jual murah, tablet putus / nyangkut); foto bukti HANYA saat owner minta; absen jaga; tugas dari owner. Tidak ada yang langsung berubah dari tablet.
- **Hak tablet per peran** (Menu › Toko ini › Peran & persetujuan › Orang di tablet): `sistem-logika` `SS_HAK_TABLET` di `aturanToko/peran.hakTablet` (bawaan semua MATI);
  layar menyaring per ORANG yang jaga (`ssHakTablet(peran, id)`). Foto nota dibuka SERVER per akun: `aksesAkun.hakFotoNota` (rules v27 `stafHak`) — ditulis bersama
  saklar, ikut akun baru / pindah peran (`susunDaftarkan`, `susunUbahAkun`), dibawa `keadaanAkun`; `bacaFotoBon` menerima akun bertanda.
- **Harga & Pemasok di tablet** (`harga.js` `gambarStaf`, `app.js` `bolehLayarIni`): Harga jual (ketuk = usul `hargaJual`), Nota pemasok (+ foto bila hak), Harga beli per
  kelas + varian 90 hari (rupiah hanya dengan hak harga beli), Belanja (`hitungBelanja`; kirim = usul `belanja`). Owner Setujui usul harga jual = `harga-logika`
  `susunTerbitSatu` (dokumen katalog sama dengan terbit owner; DI BAWAH modal ditolak); daftar belanja disetujui muncul di Harga › Belanja (kartu "Dari tablet").
- **Kabar toko dari tablet** (`kabar-baru-logika` `kbKabarToko`, dipanggil `app.js` sesudah nota BARU akun itu): habis (stok buku ≤ 0,5 kg) · perlu dipesan (kelompok awas
  Belanja) · di bawah modal (harga baris < `hppTotalSaatJual`). Satu kabar per barang per jenis per hari; saklar owner di `aturanToko/peran.kabarTablet`.
  SL-7 (4 Des 2026): buku yang sudah MINUS ditulis apa adanya ("… buku MINUS 12,4 kg sesudah nota … — perlu dicocokkan (Stok › Cocokkan)"), tidak dijepit jadi
  "sisa 0 kg"; jenis & id tetap `habis` (minus sepele ≥ −0,05 kg = pembulatan, tetap "HABIS … sisa 0 kg").
  SL-6 (4 Des 2026): owner menandainya dibaca TANPA balasan = tablet diam (`kbDibacaDiam`, aturan yang sama dengan push server `pesanPutus`): tidak berbunyi,
  angka lonceng tidak naik, barisnya tetap tampil "dibaca owner". Dengan balasan tetap berbunyi; jawaban tugas tetap berbunyi (server masih mengirim push-nya).
- **Kabar dari server** (`functions/jaga.js`, `functions/index.js`): `kabarJaga` (jagaLog dibuat → "Toko dibuka" / "Ganti jaga"), `periksaToko` tiap 15 menit 06.00–23.45
  WIB (belum dibuka lewat jam buka + telat · belum ditutup lewat jam tutup · tablet berdenyut lalu diam > menit putus · ditolak server · antrean menunggu dua pemeriksaan).
  Sekali sehari per kejadian (`notifStatus/{tanggal}`, ditulis fungsi saja); tablet berdenyut lagi = putus berikutnya dikabarkan lagi. ARS-5 (4 Des 2026): yang dicatat
  hanya kabar yang SAMPAI ke HP owner (`tandaiTerkirim`, hasil kirim per kabar) — tanpa token owner / Google gagal = dinilai ulang 15 menit lagi. Kabar hitungan laci menyebut omzet
  kotor & jumlah nota hari itu. Setelan: `aturanToko/kabarToko` (bawaan `SS_ATUR_BAWAAN.kabarToko` = `ATUR_BAWAAN` functions/jaga.js — dijaga uji).
- **Absen jaga** (`app.js` `catatJaga`): satu `jagaLog` tiap PIN / sidik jari berhasil (akun staf, Firestore saja). Rekap 7 hari di Uang › Orang & upah (`jaga-logika`
  `jgRekapOrang`): "sampai" = jam orang berikutnya masuk; jaga terakhir = "tutup" (tidak ditebak); tanpa PIN ≠ tidak masuk. Hanya tampil, upah tidak berubah.
- **Tugas & foto bukti**: owner kirim dari lonceng › Obrolan (Pesan · Tugas · Tugas + wajib foto, `kbSusunTugasOwner`) atau Uang › titipan menunggu › "Minta foto"
  (tugas menunjuk titipan). Tablet: kartu "Tugas dari owner" di Menu (`tugas-owner-panel.js`) — Selesai + catatan, foto dikecilkan (`fbnKecilkan`) → `fotoBukti` (bentuk
  `buktiSah`) lalu persetujuan `tugasSelesai`; owner membuka foto di papan Persetujuan ("lihat foto", `bacaFotoBukti`, owner saja). Tugas owner tidak tampil di papan.
- Rules v27 (`docs/uji-rules-v27.md`, ★ wajib owner): owner TERBITKAN dulu di Console, baru merge, lalu Cloud Shell `git pull && bash functions/pasang.sh`.
- Alat uji: `uji_tablet_pergi.py` (52 lulus, kontrol 28/28) + jangkar alat uji lama yang ikut berubah. Mesin beku tidak disentuh.

## Serah terima laci saat ganti jaga + Belanja tablet per harga (28 Nov 2026)
Keputusan owner (ditanya di depan): orang yang DATANG menghitung, sebelum mulai jaga · WAJIB · per pecahan seperti Tutup hari · Belanja tablet per harga, harga per kg
selalu tampil (total rupiah tetap ikut hak harga beli).
- **Pemicu** (`app.js` `cekSerahLaci`, `serah-laci-logika` `slSesudahPin`): sesudah PIN / sidik jari, bila di tablet ini sudah ada orang LAIN yang jaga hari itu. Orang
  pertama hari itu & orang yang sama masuk lagi tidak menghitung. Disimpan per perangkat (`SL_KUNCI_TERAKHIR`, `SL_KUNCI_WAJIB`); kemarin = gugur. Akun owner & mode
  cadangan tidak pernah.
- **Wajib**: selama belum terkirim, `pindah()` menahan layar lain di Menu; kartu serah terima PALING ATAS Menu tablet (`serah-laci-panel.js`), di atas Tugas hari ini.
- **Hitung buta** (`slHitung` = pecahan & receh setelan Tutup hari): tablet tidak pernah menampilkan seharusnya / selisih. Kiriman = persetujuan `kabarToko` jenis
  `serahLaci` (rules v27 `stafUsulTablet` — tanpa rules baru): hitung, lembar, receh, dari → ke, jam.
- **Owner** (papan Persetujuan, `slSelisih`): seharusnya pada jam serah = isi laci pada jam itu (`khLaciPada`, kas-rekening-logika — paket A UK-6: patokan yang
  DIPASANG paling akhir sebelum jam itu + catatan laci sampai jam itu, jam catatan dari dokumen asalnya; sisihan & amankan tutup X terjadi saat tutup X
  sebenarnya) → LEBIH / KURANG / PAS + jaga siapa; sama sebelum tutup, sesudah tutup, dan sesudah patokan kas maju (dulu "Seharusnya Rp0 · LEBIH" / "titik kas
  belum disetel"). Ditandai dibaca (boleh dibalas). Push HP: "Serah terima laci · <yang datang>".
- **Belanja tablet** (`harga.js` `gambarStafBelanja`): sama dengan daftar belanja owner — per pemasok, satu baris per HARGA beli terakhir (`blKelompokHarga` label
  "beras Rp…/kg"), merek seharga jadi keterangan; + − / saran lewat `ubahKelompok` / `ketukKelompok`; usul ke owner menyebut baris harganya.
- **Tutup hari tablet rapi**: baris hitung per pecahan, timbang cepat & cek wadah (tiga tombol sebaris) di Menu tablet memakai gaya yang sama dengan Uang ›
  Tutup hari (`menu.css` `.layar-menu .th-*`, `.cw-*`); tiap bagian dipisah garis. Dulu gayanya hanya ada di layar Uang.
- Alat uji: `uji_serah_laci.py` (27 lulus, kontrol 16/16).

## Paket A + B + C · perburuan bug 2 Des 2026 (cabang perbaikan/paket-abc)
Perburuan bug seluruh kode main 427387f menghasilkan paket A (tutup hari lewat tengah malam & koreksi selisih laci), B (ketukan ganda), C (titipan tablet,
barang masuk, hak tablet). Keputusan owner ditanya di depan. Mesin beku tidak disentuh (sidik beku2 91/91). Pada cadangan data toko 2 Des, laba bersih tiap bulan
Agu–Des, neraca, dan selisih laci per malam November SAMA dengan main — tambalan mengubah kejadian ke depan; data lama yang sudah salah dibetulkan terpisah.

**Paket A — waktu tutup & koreksi selisih**
- `layar/waktu-tutup-logika.js` = MODUL DAUN (impor hanya data/toko.js, inti/format.js, mesin/pembantu.js — dijaga `periksa_impor.py`; impor balik = impor
  melingkar yang membuat aplikasi gagal terbuka). Satu jawaban untuk: kapan sebuah penutupan SEBENARNYA terjadi (`wtSaatTutup`: dari tanggal + jam dokumen — tutup
  sebelum jam 12 siang menutup hari kemarin — BUKAN `diubahPada` yang dicap ulang tiap tulis); selisih satu malam (`wtSelisihMalam` = dokumen + riwayat tutup
  ulang, dipakai laba, alarm, buku kas, jurnal, Pondasi); jam catatan kas dari dokumen asalnya (`wtJamGerak`); penutupan mana yang memuat sebuah catatan
  (`wtPenutupanMemuat`, termasuk jendela hitungan tablet); satu penyusun koreksi (`wtSusunKoreksi`) untuk batal nota, karcis (batal / rinci / perbaiki / urungkan
  sesudah tutup), batal & pulih catatan uang.
- Dokumen tutup sistem lama sebelum `WT_AWAL` (21 Agu 2026) tidak dibetulkan. Penutupan yang ditulis sebelum paket ini memakai aturan susulan lama (penanda
  `aturanSusulan` di dokumen baru).
- Patokan kas (`pengaturan/titikKas`): `dipasangPada` (jam pasang asli, ikut saat dikoreksi — `wtTitikKoreksi`) & `dihitungPada`. Jejak koreksi patokan yang awet
  di `aturanToko/koreksiPatokan` (owner saja; koreksi potongan pemasok belum ikut).
- Serah laci: laci seharusnya pada jam serah tidak lagi bergantung patokan sekarang (`khLaciPada`). Jurnal ikut catatan susulan. Rekap WA & Cetak tutup hari disusun
  dari dokumen tersimpan (`tdHitungDariDok`). Amankan dari tablet tidak bisa terbalik; tutup ulang tidak menghapus timbang.
- BATAS: dua perangkat / antrean tanpa internet yang menutup hari yang sama bisa saling menimpa dokumen `tutupHari` (writeBatch set). Tutup lewat 00.00 dengan
  catatan sesudah 00.00 = keputusan owner "tanya tiap kali" — dibangun di K31 (bab berikut).

**Paket B — ketukan ganda**
- Penahan di `inti/dom.js` `delegasi`: kunci = nama aksi + data-* (tanpa data-aksi / enter / ketik); selama janji penangan sebuah kunci belum selesai, ketukan /
  Enter berkunci sama ditahan (peristiwa `aksi-ditahan` → kabar sebentar di `app.js`). Lepas pada hasil apa pun / galat; katup `BATAS_TAHAN_MS` 60 detik bertanda.
  Ketikan & penangan sinkron tidak pernah ditahan.
- ATURAN: penangan yang menulis WAJIB mengembalikan janjinya (`periksa_ketuk_ganda.py`; pengecualian chip / sering / pilihPelanggan / enterPelanggan).
- `KABAR_MENYIMPAN` ("Sedang menyimpan…", data/toko.js) dipasang sebelum await di semua penolong tulis (Stok, Uang, Harga, Pelanggan, Menu, Laporan, Jual, panel
  Pesanan & Antar) — hanya bila ada yang ditulis; pita di dalam lembar Jual / Antar / Pesanan ikut menggambarnya (di HP lembar menutupi kotak kabar atas).
- Gaji: bonus / upah kedua di hari yang sama tidak menimpa baris pertama (`upKunciBaris`, kunci berakhiran " · HH:MM").
- BATAS: hanya layar yang memakai delegasi; hanya satu perangkat; hilang bila dimuat ulang di dalam jendela ±1,5 detik (draf tersimpan bisa disimpan lagi). Jalur
  di luar delegasi (lonceng.js, kasir-darurat-nominal.html, dasbor.js) belum dijaga. Tombol baca (lihat foto / bukti) ikut tertahan selama memuat. Owner & toko:
  sesudah SIMPAN lembar tertutup, kartu bukti + batalkan 90 detik tampil (patch `aksiO`, dulu kunci lembar lain).

**Paket C — titipan tablet, barang masuk, hak tablet**
- "Setujui semua yang kecil" (`susunSetujuiKecil`) menyusun putusan BERURUTAN dari yang tertua lewat `susunBerantai` (data/toko.js): tiap langkah melihat dokumen
  langkah sebelumnya (`denganCacheSementara`), `satukanDokumen` menyisakan satu dokumen per koleksi|id. Dulu upah bongkar + ongkos kirim satu kedatangan saling
  menimpa, dua bayar bon pemasok sama-sama lolos melebihi sisa. Balapan dua perangkat (HP memutus satu, Mac menyetujui sekaligus) tetap ada.
- Modal kemasan jadi = `tpModalPerKemasan` (dipakai Barang masuk & persetujuan titipan bongkar/ongkir). `tpBongkarMenunggu`: koreksi kedatangan menolak mengetik
  upah bongkar yang masih titipan menunggu (+ pita di lembar koreksi) dan menolak draf basi (`biayaBongkarAwal`).
- Hapus kedatangan yang upah bongkar titipannya SUDAH disetujui (keputusan owner "campuran"): kedatangan biasa ditolak (koreksi isi; dobel → nolkan upah dulu);
  kedatangan berkemasan jadi boleh dihapus dan kiriman yang sama menulis uang keluar `hk-<id kedatangan>` bertanggal datang dari laci (biaya toko).
- Hak tablet = SATU gerbang `hakTabletAkun` (akses-layar.js → `ssHakTabletAkun`). Foto nota: `fnBolehLihat` = owner atau `aksesAkun.hakFotoNota` (sama dengan
  rules v27 & `bacaFotoBon`); hapus tetap owner. Hak 'Lihat harga beli & modal' (keputusan owner: SEMUA rupiah beli ditutup): tablet tanpa hak melihat '··' di
  rupiah modal / harga beli layar Stok (opsi `lihatModal` di susunGudang, gudang-logika, daftarKarantina; `rpModal` di stok.js) dan daftar titipannya tanpa
  "(lalu Rp…)" (`tpTanpaHargaLalu`). Ketikan tablet sendiri tetap tampil. Gembok tampilan — rules tetap membuka batchMasuk ke tablet.
- Usul harga dari tablet ditolak bila harga sudah berubah sejak usul dibuat; kirim daftar belanja tablet & geser janji pesanan pemasok dari tablet tidak galat lagi;
  kabar omzet fungsi server memakai rumus nota yang sama dengan aplikasi (berlaku sesudah owner memasang ulang fungsi: `functions/pasang.sh`).
- Alat uji baru: `uji_modal_tablet.py` (layar Stok asli sebagai tablet, tangkap semua rupiah; kontrol 7/7). Uji ketukan ganda ujung ke ujung: `uji_ketuk_ganda.py`.

## K31 · tutup hari lewat tengah malam: uang & beras hari baru dipisah (owner 2 Des 2026, "TANYA TIAP KALI"; cabang wip/abc-k31-k34)
Perburuan bug TH-1 + TH-T1. Kejadian toko (data toko cadangan 2 Des): tutup 24 Nov dilakukan 25 Nov ±04.29; laci yang dihitung sudah memuat catatan 25 Nov
03.35–04.17 (jual, bayar bon, kasbon) → malam 24 Nov tercatat LEBIH +1.377.500, malam 25 Nov KURANG — uangnya dihitung di laci 24 Nov DAN ikut "seharusnya" 25 Nov.
Timbang pagi sesudah ada jualan hari baru = penyesuaian stok palsu.
- **Pertanyaan (owner, Uang › Tutup hari, blok laci):** tutup lewat 00.00 (`lewatMalam`) dan ada uang laci bertanggal hari kalender SESUDAH hari yang ditutup yang
  tercatat sampai laci dihitung (`tdHariBaru`: gerakan kas mesin tempat laci, jam dari dokumen asal `ugJamGerak`, + amplop / pindah yang menyentuh laci; satu nota =
  satu catatan; baris tanpa jam tidak ikut, disebut) — atau beras terjual sesudah 00.00 pada merek yang sudah ditimbang. Dua pilihan WAJIB (`D.hariBaru`):
  **SEKARANG** → laci hari yang ditutup `laciBuku` = laci dihitung − uang hari baru; selisih, `kasFisikLaci`, laci dibawa ke besok & titik kas memakai `laciBuku`
  (catatan itu tidak dobel di laci seharusnya hari berikutnya); saran amankan & batas sisihan tetap dari uang FISIK (patokan laci bisa minus — jujur di buku: uang
  hari baru sudah ikut dipindah ke brankas). **SEBELUM 00.00** → seperti dulu. Belum memilih: langkah laci & TUTUP ditolak berkalimat. Uang hari baru MINUS
  (lebih banyak keluar dari laci — data toko cadangan 2 Des: 4 dari 9 malam) berkalimat searah: "sudah keluar dari laci", "malam … KURANG dan besok LEBIH",
  "Dihitung SEKARANG — sesudah Rp… keluar", rekap "uang hari baru keluar laci +Rp…" (sanggahan K31). Jam laci dihitung =
  pecahan terakhir diketik (`D.laciSaat`), selain itu saat tutup. Tutup sebelum 00.00: tidak ada yang ditanya maupun dikurangkan (byte-sama, `--banding 7a43e76`).
- **Tablet:** hitungan laci bertanggal tulis sesudah hari yang ditutup (`hitungTgl` > hari itu) → otomatis seperti SEKARANG, batasnya jam hitungan, tanpa
  bertanya. Kiriman tablet tidak berubah; lembar tablet menyebut "X kg terjual sesudah 00.00" di timbang cepat.
- **Tutup ulang** sesudah tutup yang terjadi lewat 00.00 (`hbUlang`: jam tutup terakhir malam itu < 12 siang): patokannya dipasang sesudah 00.00, jadi
  hitungan laci sekarang pasti sesudah 00.00 dan hanya SEKARANG yang benar (SEBELUM = malam itu LEBIH, besok KURANG — juga membatalkan pemisahan tutup
  pertama) → otomatis SEKARANG tanpa bertanya, pita "Tutup ulang: malam ini sudah ditutup jam …", jejak `hariBaru.otomatis = 'ulang'`. Tutup pertama sebelum
  00.00 lalu tutup ulang lewat 00.00: tetap ditanya (hitungannya bisa sebelum 00.00). Sanggahan K31.
- **Beras:** pilihan SEKARANG / tablet → kg merek itu yang terjual sesudah 00.00 sampai jam timbang (`D.timbangSaat[merk]` saat kg diketik / Cocok; tablet: jam
  hitungan) dikurangkan dari PEMBANDING timbang (`tdKgHariBaru`), bukan dari buku. Hanya jualan — barang masuk / adukan pagi itu tidak (batas).
  Tombol **Cocok** = "sama dengan catatan", bukan angka beku: ditandai `D.timbangCocok[merk]`; ketukan pilihan (`tdPilihHariBaru`) menggeser angka Cocok ke
  catatan pembanding yang baru (dulu Cocok sebelum memilih → penyesuaian stok palsu ± kg hari baru). Angka yang diketik tetap. Sanggahan K31.
- **Jejak:** `tutupHari.hariBaru = { pilih: sekarang | sebelum | tablet, net, n, tanggal, jam, id[], kg? }` (SEBELUM: net 0, id [], yang tercatat di `diabaikan`);
  baris timbang membawa `hariBaru` kg. Rekap WA / Cetak (juga dari dokumen, `tdHitungDariDok`): "uang hari baru di laci −Rp… (00.00–jam, n catatan)", "Tinggal di
  laci … (tanpa uang hari baru)", "di laci sebenarnya". Lembar tertutup: laci dihitung (fisik) + "Uang hari baru dipisah".
- **Koreksi (`wtSusunKoreksi`, `wtHariBaruMemuat`) — keputusan owner:** catatan yang id-nya ada di `hariBaru.id` (batal nota & karcis & Riwayat uang mengirim
  `ids`) bila dibatalkan / dipulihkan TIDAK menggeser malam itu: dokumen tutup malam itu tidak ditulis sama sekali (selisih, laci, laci dibawa tetap), kalimat
  akibat menyebutnya ("ikut dipisah sebagai uang hari baru … selisih laci malam itu tetap …"); hari catatan itu dicari seperti biasa (penutupan yang memuatnya
  digeser, atau tutup berikutnya menghitungnya sendiri). Batal + catat ulang (uangnya memang ada) = dua malam tetap benar; nota hantu (uangnya tidak pernah ada)
  = malam itu tetap kurang, besok lebih sebesar itu. (K31 pertama sempat membetulkan malam itu tanpa keputusan owner — sanggahan K31: salah untuk batal + catat
  ulang, ditolak bila bulan malam itu sudah dikunci, salah di rantai tutup ulang & karcis dua langkah; dikembalikan.) Tagihan & slip upah (baris mesin tanpa
  id) tidak masuk `hariBaru.id` — angkanya mengikuti aturan yang sama, hanya kalimat "ikut dipisah" yang tidak muncul.
- BATAS: catatan bertanggal hari baru yang baru tercatat SESUDAH tutup (antrean / perangkat lain) tidak ikut dikurangkan — malam itu LEBIH, besok KURANG seperti
  dulu; catatan yang dibatalkan sebelum tutup lalu dipulihkan sesudahnya ikut hari berikutnya.
- Asap cadangan 2 Des: 34 malam ditutup lewat 00.00, 9 di antaranya akan ditanya (24 Nov 04:29: 5 catatan +1.394.500 sampai jam tutup; 27 Nov 08:50: 25 catatan
  +2.429.500). Uji: `alat-uji/uji_tutup_lewat_malam.py` (+ `--kontrol`, `--banding REV`) — kotak pasir, layar Uang asli di jsc, statis.

## K32 · catatan yang terlambat diketik bisa ditandai "ini terjadi sebelum dihitung" (owner 2 Des 2026; cabang wip/abc-k31-k34)
Perburuan bug TH-3 (tutup-hari-tablet-staf). Kejadian: tablet menghitung laci (mis. 21:00), lalu ada catatan laci yang DIKETIK sesudah jam hitung padahal
kejadiannya sebelum dihitung (uangnya sudah di laci saat dihitung) → lembar owner menambahkannya lagi ke "laci sekarang" (hitungan + catatan sesudah jam hitung)
→ LEBIH palsu sebesar itu (uang keluar yang terlambat diketik → KURANG palsu).
- **Daftar & tombol (owner SAJA, Uang › Tutup hari, pita hitungan tablet yang dipakai — `daftarSesudahHitung`, `data-k="hlt-sesudah"`):** tiap catatan
  "tercatat sesudah dihitung" satu baris (jam · jenis · rupiah bertanda; satu nota banyak baris = satu baris) dengan tombol "ini terjadi sebelum dihitung" (aksi
  `tdSesudahKeluar`, SINKRON — hanya mengubah draf `D.sesudahKeluar` [id baris], tidak menulis). Ketuk lagi = dibatalkan. Akun bukan owner: daftar tidak
  digambar dan ketukannya ditolak berkalimat (tablet tidak melihat tombol ini; lembar tablet `tutup-tablet-panel` tidak berubah).
- **Angka:** `tdSesudahHitung` kini juga mengembalikan `daftar` [{ id, ids, jenis, jam, rp, baris }] (masuk / keluar / net / n tidak berubah — dipakai serah
  laci). `tdSesudahDipakai(iso, D)` = itu dikurangi baris yang ditandai (net & n), dipakai `hitungTutup` untuk "laci sekarang". Id yang tidak ada lagi di daftar
  diabaikan; Pakai hitungan lain / Lepas mengosongkan tanda (`hlTerapkan`, `hlLepas`).
- **Jejak:** `tutupHari.dariTablet.dikeluarkan = [{ id, ids: [id dokumen], n (rupiah bertanda), jam, jenis }]` (hanya ditulis bila ada yang ditandai;
  `dariTablet.sesudah` = net SESUDAH dikurangi). Rekap WA / Cetak (juga dari dokumen): "ditandai sebelum dihitung +Rp… tidak ditambah (n catatan)"; lembar
  tertutup: `data-k="st-dikeluarkan"`.
- **Koreksi (`wtPenutupanMemuat` (v), `wtSusunKoreksi`):** catatan yang ditandai dianggap SUDAH termuat hitungan — bila dibatalkan / dipulihkan sesudah tutup,
  selisih malam itu yang digeser (seperti catatan sebelum hitungan), bukan laci yang dibawa ke besok; kalimat akibat menyebut tandanya (`out.ditandai`). Hasil
  akhirnya sama dengan jalur tanpa tanda (selisih, laci saat ditutup, laci dibawa, patokan).
- **Akur dengan K31:** tanda K32 hanya ada pada catatan bertanggal hari yang ditutup (jendela hitungan tablet yang ditulis di hari itu); uang hari baru K31
  hanya catatan bertanggal sesudahnya — satu catatan tidak bisa ada di kedua daftar penutupan yang sama. Bila satu id ada di `hariBaru.id` malam D DAN di
  `dikeluarkan` malam D+1, keduanya berlaku sendiri-sendiri: malam D tetap (K31, tidak ditulis), malam D+1 yang digeser (K32).
- **Id tetap baris mesin (sanggahan K32):** tagihan bulanan & gaji adalah baris mesin ber-id 0 (pembantu `daftarGerakanKas`). `wtIdGerak` (waktu-tutup-logika)
  memberinya id TETAP — tagihan `bb|<bulan>|<pos>` (`wtIdTagihan`), gaji = id slip upah berkunci sama pada tanggal bayarnya (tanpa slip: `bb|<bulan>|gaji:<kunci>`)
  — dipakai `tdSesudahHitung` sebagai kunci baris DAN `ids`. Riwayat uang mengirim id yang sama saat batal / pulih (`ruKepalaPos` ids [wtIdTagihan]; slip: id
  slip), jadi tagihan / gaji yang ditandai lalu dibatalkan sesudah tutup menggeser selisih malam itu (contoh kotak pasir 19 Sep: PAS → KURANG Rp100.000), laci
  dihitung, laci dibawa, `dariTablet.sesudah` & patokan tetap, malam berikutnya PAS. (Dulu tercatat BATAS: tanda tidak cocok, dibaca seperti jendela tablet —
  `kasFisikLaci` tercatat berubah padahal hitungannya tetap, dan KURANG palsu pindah ke Penjaga laci malam berikutnya.) Id tetap ini TIDAK masuk `hariBaru.id`
  (K31 tidak berubah), jadi untuk tagihan & gaji hanya aturan K32 yang bisa berlaku.
- **Dicocokkan per id:** `wtDikeluarkan` hanya mengenali catatan yang id-nya ditandai; catatan lain di jendela yang sama tetap dilewati (laci dibawa yang
  dibetulkan). Tombol mengirim KUNCI BARIS daftar (kunci nota `grupNota`, bukan id dokumen baris nota).
- Asap cadangan 2 Des: 2 malam ditutup dari hitungan tablet, keduanya tanpa catatan "tercatat sesudah dihitung" (tidak ada data lama yang berubah).
  Uji: `alat-uji/uji_sebelum_dihitung.py` (+ `--kontrol`) — kotak pasir (termasuk CM campuran ditandai / tidak, TG tagihan, GJ gaji: batal & pulih sesudah
  tutup), layar Uang asli di jsc (owner & akun tablet; nota berbentuk data toko: dua baris, id angka, grupNota ≠ id, id tombol dibaca dari HTML), statis.

## K33 · isian "tinggal di laci malam ini" di langkah Amankan laci (owner 2 Des 2026; cabang wip/abc-k31-k34)
Perburuan bug TH-7 (tutup-hari-tablet-staf). Kejadian: uang yang dipindah ke brankas selalu = hitungan − sisihan − setelan kembalian
(`aturanToko/tutupHari.kembalian`); owner kadang meninggalkan jumlah lain di laci malam itu — satu-satunya jalan dulu mengubah SETELAN (dibaca tablet juga).
Cadangan data toko 2 Des: setelan terakhir disimpan 2 Des 05:34; laci yang dibawa ke besok pada 55 dari 56 malam sistem baru yang mengamankan laci berbeda
dari setelan sekarang (angkanya berganti-ganti malam ke malam).
- **Keputusan owner:** ISIAN PER MALAM di blok Amankan laci (lembar owner, `uang.js`, `data-k="td-tinggal"`, aksi ketik `tdTinggal`): "Tinggal di laci malam
  ini", kosong = setelan kembalian (petunjuknya menyebut angka setelan), hanya berlaku malam itu (draf per hari; malam berikutnya kosong lagi). Setelan
  kembalian TIDAK ditulis / diubah / disarankan; hitungan tablet (`hlHitung`) tetap memakai setelan.
- **Angka (`hitungTutup`):** `amankanN = max(0, hitungKini − sisihBaru − (isian ?? A.kembalian))` — dari uang FISIK (`hitungKini`, sama dengan saran amankan K31):
  isian = isi laci sebenarnya sesudah tutup; buku laci dibawa (`laciAkhir`) = isian − uang hari baru bila dipisah (K31 SEKARANG; rekap "di laci sebenarnya" =
  isian). Tidak berlaku bila uangnya sudah dipindah di tablet (`amankanTetap`, K16/K25): isian (juga yang salah) diabaikan, isiannya tidak digambar.
  `H.tinggal` (yang dipakai), `tinggalDiminta` (isian sah), `tinggalDipakai` (isian sah DAN Amankan memindah uang), `tolakTinggal`.
- **Ditolak berkalimat (`tdTinggalBaca`):** bukan angka ("hanya angka rupiah bulat"), minus ("tidak boleh minus — isi 0 bila laci dikosongkan"), lebih dari
  uang di laci ("… lebih dari uang yang ada di laci (Rp… sesudah disisihkan Rp…)", hanya sesudah laci dihitung). Bentuk boleh: 190000 / 190.000 / Rp 190.000 /
  190.000,- / 190.000,00; 0 boleh (laci dikosongkan). Kalimatnya tampil di bawah isian, menolak langkah Amankan, dan menahan Tutup selama Amankan beres.
  Isian berubah sesudah Amankan ditandai = langkah itu dibuka lagi (uang yang dipindah ikut berubah).
- **Jejak:** `tutupHari.tinggalDiminta` (hanya bila `tinggalDipakai`); rekap WA / Cetak (juga dari dokumen): "  tinggal di laci malam ini  Rp… (isian owner,
  bukan setelan kembalian)"; kabar tutup "laci ditinggal Rp… (malam ini saja)"; lembar tertutup `data-k="st-tinggal"`. Isian kosong / Amankan dilewati /
  dari tablet: tidak ada kolom baru — keluaran byte-sama dengan sebelum K33 (`uji_tinggal_laci.py --banding 2889513`).
- Uji: `alat-uji/uji_tinggal_laci.py` (+ `--kontrol`) — kotak pasir (setelan CONTOH 500.000, hitungan 2.480.000, isian 190.000 → brankas 2.290.000, patokan laci
  190.000, kiriman tanpa aturanToko, tablet tetap 500.000; kosong byte-sama; amankanTetap; kalimat tolak; akur K31), layar Uang asli di jsc, statis.
- **Sanggahan K33 — tutup ulang malam yang sama:** isian kosong saat tutup ulang = isian tutup sebelumnya (`H.tinggalTadi` dari `R.sudah.tinggalDiminta` →
  `H.tinggalBawaan`), bukan setelan. Dulu draf baru kembali ke setelan dan menyarankan memindah lagi selisih isian − setelan ke brankas, sehingga keputusan malam
  itu terbalik. Petunjuk isian: "Kosong = isian tadi malam ini Rp… (tutup jam …)"; langkah yang tidak memindah apa pun ditolak "… yang ditinggal malam ini Rp…
  (isian tutup jam …)". Isian yang diketik tetap menang. Tidak berlaku untuk hitungan tablet yang memindah uang (`amankanTetap`, memakai setelan).
- **Jejak tetap ada sesudah tutup ulang:** tanpa pemindahan baru (`amankanBaru` 0) tetapi uang malam ini sudah diamankan (`amankanLama > 0`), `tinggalDipakai` =
  isian tutup sebelumnya, jadi `tutupHari.tinggalDiminta`, rekap, rekap dari dokumen, kabar, dan lembar tertutup tetap menyebutnya (dulu hanya tersisa di
  `riwayat[0]`). Isian 0 diperiksa sebagai angka (`!== null`), bukan truthy.
- **Isian ditolak:** blok Amankan menulis "Dipindah ke brankas —" dan "belum bisa dihitung: betulkan isian tinggal di laci dulu, atau kosongkan", bukan rencana
  dari isian yang ditolak atau dari setelan.
- Uji tambahan: blok F (tutup ulang), G (hitungan tablet TIDAK dipindah + catatan tunai sesudah jam hitung: dipindah & batas "lebih" dari laci SEKARANG), D6b–D7b
  (isian 0 di rekap / kabar / dokumen; tanpa jejak bila tidak ada yang dipindah), layar L3b / L4b / L8–L11; kontrol 43 kerusakan.

## K34 · pengingat diselesaikan owner saja; tablet Penjaga laci membaca keadaannya (owner 2 Des 2026; cabang wip/abc-k31-k34; RULES v28)
Perburuan bug SL-4 (sistem-lonceng). Kejadian: tablet yang membuka Menu › Toko ini › Pengingat (pintu "Buka" di lonceng) melihat kotak catatan + SELESAI / tunda /
kirim WA dan tab Aturan dengan saklar & penerima — semuanya menulis `pengingat` / `aturanToko` yang rules-nya owner saja, jadi tiap ketukan DITOLAK server. Pengingat
yang sudah dibereskan owner tidak hilang di tablet: tablet tidak boleh membaca koleksi `pengingat`, jadi keadaannya (selesai / ditunda) tidak pernah sampai.
- **Keputusan owner:** OWNER SAJA yang menyelesaikan / menunda. `sistem-logika` `ssPengingatOwner(akun)` (owner; tanpa akun = owner seperti layar Menu lain),
  kalimat `SS_PENGINGAT_OWNER` ("Pengingat ini diselesaikan atau ditunda owner. Kalau sudah beres, kabari owner lewat Obrolan di lonceng.") dan
  `SS_PENGINGAT_ATUR_OWNER`.
- **Layar (`menu.js` `gambarPengingat`, `lihat = pgBukanOwner()`):** akun bukan owner — panel pengingat terpilih menulis kalimat itu (`data-k="pg-owner"`) di tempat
  kotak catatan & tombol; kaki tab Kalender "Pengingat yang lewat diselesaikan atau ditunda owner — tablet hanya melihat." tanpa pintu Atur; tab Aturan: saklar &
  penerima tanpa `data-aksi`, pintu Atur diganti `data-k="atur-owner"`. Owner: lembar persis seperti sebelumnya. Kartu cek gudang & kalender kepatuhan (hak Penjaga
  laci, rules v19 / v22) tidak berubah.
- **Penangan:** `selesaiG` / `tundaG` / `waG` / `saklarG` / `keG` menolak bukan owner sebagai LANGKAH PERTAMA (kabar merah, tanpa `S.ssPengingat` / `S.susun…`,
  tanpa `window.open`); `bukaAtur` di lembar Pengingat juga menolak.
- **Rules v28** (`docs/uji-rules-v28.md`): `match /pengingat` read `owner() || staf(['ben'])` (Penjaga laci saja, karyawan tidak), write owner. `akses.js`
  `BACA_BEN_PENGINGAT = ['pengingat']`, dipasang `pendengarPeran` untuk ben saja. Owner MENERBITKAN v28 di Console SEBELUM kode ini tayang (tanpa v28 pendengarnya
  ditolak: Jual di tablet Penjaga laci memasang pita merah "koleksi ditolak server: pengingat" tiap dibuka sampai v28 terbit & tablet dimuat ulang — bukan
  kerusakan penjualan, nota tetap tercatat; juga disebut di Perangkat & antrean). Catatan: rules tidak bisa menyaring per dokumen — Penjaga laci ikut bisa membaca isi pengingat owner (pajak, peringatan
  uang); tablet tidak menggambar pengingat yang tidak ia hitung sendiri.
- Uji: `uji_menu_baru.py` (logika: penyelesai = owner, pendengar ben ada / karyawan tidak, keadaan terbaca = hilang dari daftar; LAYAR ASLI Menu di jsc sebagai
  tablet / karyawan / owner — L1–L9; statis penolak langkah pertama; kontrol 69/69), `periksa_rules.py` (bentuk v28, model ★PG, pasal baca Penjaga laci = akses.js
  BACA_BEN*; kontrol), `uji_rules_emulator.py` KONTROL_V28 (+ model di `--periksa`). Mesin beku tidak disentuh.
- **Sanggahan K34 (3 Des 2026), empat temuan terbukti di kotak pasir & dibetulkan:**
  - *Petunjuk uang hilang di tablet.* Kalimat tablet menyuruh "kabari owner", padahal tablet sendiri mencatat bayaran bon pelanggan (`BUAT_STAF.piutangMutasi`);
    sebelum K34 kaki tab menulis "bayar pelanggan di Pelanggan → Bon". Kalau tablet menurut kalimat baru lalu menaruh tunai di laci tanpa mencatatnya, piutang
    orang itu tetap dan laci malam itu lebih sebesar bayarannya (kotak pasir: janji bayar Rp1.380.000). Kini `sistem-logika` `ssPengingatKalimatLihat(p, akun)`:
    pengingat uang pelanggan (`SS_PENGINGAT_UANG_PELANGGAN` = janji bayar, faktur, hari tagih) → `SS_PENGINGAT_BAYAR_PELANGGAN` ("Kalau pelanggan sudah bayar, catat
    dulu bayarannya di Pelanggan → Bon. Pengingatnya diselesaikan atau ditunda owner — kabari owner lewat Obrolan di lonceng."); jenis lain tetap `SS_PENGINGAT_OWNER`.
  - *Kaki tab Kalender bilang "tablet hanya melihat"* padahal Penjaga laci menyimpan cek gudang & kalender kepatuhan di lembar yang sama. Kini
    `ssPengingatKakiLihat(akun)` menurut hak akun (`BUAT_STAF.cekGudang` / `kepatuhanCek` / `piutangMutasi`): Penjaga laci "Cek timbangan & gudang dan kalender
    kepatuhan diisi di sini — pilih barisnya. Pengingat lain diselesaikan atau ditunda owner. Bayaran pelanggan tetap dicatat di Pelanggan → Bon."; karyawan tanpa
    kalimat cek gudang / kepatuhan.
  - *Tab Aturan tolak diam:* 27 saklar & 54 pil penerima tampak bisa diketuk (cursor pointer) tetapi ketukannya diam, kalimat "diatur owner" baru ada sesudah baris
    ke-27. Kini kalimatnya (`data-k="atur-owner"`, pita) di ATAS daftar, baris bertanda `pg-aturan lihat`, dan `menu.css` mengunci saklar & pil (`cursor: default;
    pointer-events: none; opacity: 0.55`). Owner: HTML lembar (kalender, janji / bon / cek gudang terpilih, tab Aturan) tetap byte-sama dengan K34.
  - *Dokumen v28 mengecilkan akibat* — lihat butir Rules v28 di atas (pita merah Jual). `docs/uji-rules-v28.md`, kepala `firestore.rules` (sidik di
    `docs/prosedur-pulih-darurat.md` ikut), pesan commit.
  - Uji: `uji_menu_baru.py` L1a2 L1b L1c L3c L4b L10 (cek gudang lewat 23 Sep disimpan tablet) + logika kalimat per jenis & akun + statis `menu.css`; kontrol
    +13 (82/82). `periksa_rules.py` `periksa_v28_pita`: kepala rules & docs menyebut pita `koleksi ditolak server: pengingat` persis seperti `app.js` statusTeks yang
    digambar `jual.js`; kontrol +5.
- **sistem-lonceng-T1 (sisa bug 4 Des 2026; keputusan owner 4 Des: "salinan kecil tanpa rules"):** Aturan pengingat owner (saklar, siapa yang diingatkan, hari
  sebelum) dulu tidak berlaku di tablet — rules tidak memberi staf `aturanToko/pengingat`, `ssAtur('pengingat')` di tablet jatuh ke bawaan, jadi lonceng tablet tetap
  berbunyi untuk jenis yang owner matikan dan untuk Penjaga laci yang owner cabut dari penerima (mis. kemasan dekat "baik dipakai sebelum"). Kini `susunAturSistem('pengingat')` mengirim DUA
  dokumen dalam satu kiriman: dokumen pengingat + `aturanToko/peran` (sudah dibaca tablet) dengan kolom `pengingatTablet` = `ssSalinanPengingatTablet` — jenis
  `SS_PENGINGAT_TABLET` saja: nyala, siapa, hari sebelum, selang opname & cek gudang (`SS_PENGINGAT_SALINAN_SELANG`); jenis khusus owner (pajak, setor, rekening,
  peringatan uang, laci, kejutan) & tunda tidak ikut, tanpa rupiah. `ssAtur('pengingat')` tanpa dokumen pengingat (tablet) membaca salinan itu (disaring lagi);
  `gudang-logika` `gdAturPengingat` (Rutin tablet: cek gudang & opname) membaca salinan yang sama, jadi tetap satu sumber dengan lonceng.
  `susunAturSistem('peran')` (dokumen DITIMPA utuh) selalu membawa salinannya, disusun ulang dari aturan pengingat yang terbaca di perangkat owner — dokumen Peran
  lama tanpa salinan ikut terisi pada simpan Peran berikutnya. Setelan Peran yang ditolak = Aturan pengingat tidak disimpan setengah (sebabnya disebut). Riwayat
  setelan (`data/riwayat-setelan.js` `RSD_ABAI`) tidak mencatat salinan itu sebagai perubahan Peran. Tanpa rules baru, mesin beku tidak disentuh. **Owner:**
  sekali sesudah tayang buka Menu › Toko ini › Pengingat › Aturan › Atur lalu SIMPAN (tanpa mengubah apa pun) supaya salinan tertulis; sampai itu tablet tetap
  memakai bawaan seperti dulu. Uji: `uji_menu_baru.py` (kemasan mati & Penjaga laci dicabut → lonceng Penjaga laci di tablet diam; salinan kecil; simpan Peran membawa salinan;
  Peran ditolak; salinan kotor disaring; L9b satu kiriman dua dokumen; asap data toko) + 7 kontrol; `uji_riwayat_setelan.py` + 1 kontrol;
  `uji_gudang_label_patuh.py` (selang dari salinan = ssAtur) + 1 kontrol.
  - **Betulkan (tinjauan 9 Des 2026):** tiap simpan Aturan pengingat (juga saklar jenis khusus owner seperti pajak) dulu menimpa `aturanToko/peran` utuh, dan
    pencatat riwayat membandingkan nilai dengan JSON apa adanya — peta yang kembali dari server berurutan kunci lain dari susunan penyusun, jadi `hak.*`,
    `hakTablet.*`, `operator.*` tercatat "berubah" di tiap simpan (baris "Peran & persetujuan" palsu; ±11 simpan menggeser riwayat Peran yang asli keluar dari 30
    entri). Kini (1) `rsdBeda` membandingkan nilai dengan JSON berkunci DIURUTKAN (`rsdJ` kanonik — di cabang gabungan paket 8 Des satu pembanding dengan data-lapisan T1; urutan isi daftar tetap dihitung) — juga menghapus baris palsu
    pada simpan Peran biasa; (2) `susunAturSistem('pengingat')` menulis Peran HANYA bila salinan yang tersimpan beda dengan salinan baru (`ssSalinanPengingatSama`,
    kunci diurutkan) atau belum ada. Tinggal satu hal sekali jalan: simpan Peran PERTAMA sesudah kolom bawaan baru ada (mis. naik cepat, serah laci) mencatat
    kolom itu muncul (kosong → nilai bawaan) — sama seperti simpan Peran biasa. Uji: `uji_menu_baru.py` (kotak pasir: salinan sama → pajak / hari pajak /
    simpan ulang = dokumen pengingat saja, kemasan dimatikan = Peran ikut tanpa riwayat palsu, perubahan hak sungguhan tetap tercatat; asap data toko: tanpa kolom
    lama palsu, sesudah kembali dari server pajak = pengingat saja, simpan ulang Peran = 0 entri) + 4 kontrol; `uji_riwayat_setelan.py` (urutan kunci beda = tanpa
    entri, urutan daftar tetap dihitung; asap menyimpan ulang tiap setelan dengan urutan kunci terbalik) + 2 kontrol.

## Tinjauan gabungan K31–K34 & tinjauan ulang K29 (3 Des 2026; cabang wip/abc-k31-k34)
Temuan tinjauan dibuktikan dulu di kotak pasir (angka CONTOH), lalu dibetulkan + uji + kontrol. Mesin beku tidak disentuh (sidik beku2 91/91).

**K31 temuan 1 (sedang) — owner menimbang SENDIRI di atas hitungan tablet sesudah 00.00 → penyesuaian stok palsu.** Kotak pasir DATA_A (`uji_tutup_lewat_malam`):
tablet menghitung laci 24 Nov 21:00 (atau 25 Nov 02:35), owner memakai hitungan itu, menimbang Angsa sendiri 25 Nov 04:20 sesudah jual Angsa 50 kg 03:35, tutup
04:29 → penyesuaian stok Angsa −50 kg bertanggal 24 Nov, rekap "kurang 50 kg (masuk susut)", buku Angsa akhir 25 Nov 629,6 kg padahal karungnya 679,6 kg (terpotong
dua kali). Sebab: `kgHB` memilih jam menurut JENIS HITUNGAN LACI (tablet sebelum 00.00 = tidak dikurangkan; sesudah 00.00 = jam hitungan tablet), bukan jam timbang.
- Kini jam timbang mengikuti SIAPA yang menimbang: angka yang diketik / di-Cocok-kan owner di draf (`D.timbangSaat`, `tdJamTimbang`) memakai jamnya sendiri; jam
  hitungan tablet hanya untuk angka timbang KIRIMAN tablet (`kgKiriman`). Lembar owner tanpa tablet: tidak berubah (`--banding 7a43e76` byte-sama).
- Beras yang ditimbang owner di atas hitungan tablet dan sudah terjual sesudah 00.00 sebelum ditimbang DITANYA — mengikuti keputusan owner 2 Des "tanya tiap kali"
  (sama dengan lembar owner): kartu "Lewat tengah malam — kapan beras ditimbang?" di blok Timbang (`blokKgTablet`, `data-k="k5-hari-baru-kg"`), "Ditimbang
  SEKARANG" / "Ditimbang SEBELUM 00.00" (aksi `tdHariBaru` yang sama, `D.hariBaru`). Tutup ditolak berkalimat sampai dipilih; langkah laci TIDAK (laci dari tablet).
  Uang laci tetap aturan tablet K31. Cocok ikut pilihan (`tdPilihHariBaru`). Tutup ULANG sesudah tutup lewat 00.00 = otomatis SEKARANG (`kgUlang`, alasan hbUlang).
  Kartu uang "kapan laci dihitung" tidak tampil di lembar tablet tanpa uang hari baru.
- "Pakai hitungan ini" (`hlTerapkan`) mengosongkan `timbangCocok`, `timbangSaat` & `hariBaru` lembar owner: angka timbang diganti angka tablet, dan pilihan
  SEKARANG milik hitungan laci owner tidak boleh diam-diam menjawab pertanyaan beras.
- Jejak `tutupHari.hariBaru` (juga untuk hitungan tablet sebelum 00.00: pilih '', net 0, n 0, id []) + `kgPilih`, `kgOwner [{ merk, kg, saat }]`, `kgOtomatis:
  'ulang'`; baris timbang membawa `hariBaru` kg seperti dulu.
- KEPUTUSAN OWNER BELUM DITANYA (tinjauan menyebutnya): beras timbangan owner di lembar tablet DITANYA (yang dipasang, ikut "tanya tiap kali") atau otomatis
  SEKARANG. BATAS: angka timbang KIRIMAN tablet yang diketik ulang owner tetap dibanding catatan SAAT tablet menimbang (`timbangSistem`, TH-6) dikurangi jualan
  sesudah 00.00 sampai jam timbang owner — jualan antara jam timbang tablet dan 00.00 tidak ikut.

**K31 temuan 2 (rendah) — Lepas hitungan tablet.** `hlLepas` kini ikut mengosongkan `timbangCocok`, `timbangSaat`, `hariBaru`; `tdPilihHariBaru` menggeser angka
Cocok hanya bila merek itu masih berisi angka timbang (`ugKosong`). Dulu Cocok → Pakai → Lepas → SEKARANG mengisi lagi Angsa 685,1 kg: dokumen `timbang` berisi
angka yang tidak pernah diisi, rekap "Timbang cepat · semua cocok" padahal langkah Timbang dilewati.
- Uji: `uji_tutup_lewat_malam.py` TB1–TB9, CL1–CL3, layar asli L7/L7b (hitungan tablet 29 Nov 21:00 dipakai 30 Nov 04:29, owner MENGETIK timbang lewat aksi asli),
  statis kartu; kontrol +14 (tiga kontrol lama diperbarui ke bentuk baru — kerusakan yang sama; juga dua kontrol `uji_tutup_tablet` TH-6 & dua
  `uji_sebelum_dihitung` yang menunjuk ujung patch `hlTerapkan` / `hlLepas`). Kelima belas pemeriksaan baru gagal pada kode sebelum perbaikan.

**K31 temuan 3 (rendah) — dua tagihan / dua upah semenit tergabung di daftar uang hari baru.** Kotak pasir DATA_A: tagihan listrik Rp150.000 + internet Rp100.000
dibayar dari laci 25 Nov 03:00 → satu baris "Biaya bulanan −250.000", 4 catatan (rekap "(00.00–04:25, 4 catatan)", `hariBaru.n` 4); dua upah Rp300.000 02:00 →
satu baris −600.000. Jumlah rupiah benar; hitungan catatan & daftar owner salah. Kini `tdHariBaru` memakai id tetap `wtIdGerak` sebagai kunci baris (sama dengan
`tdSesudahHitung` K32; label hanya bila id tetap tidak dikenali) → 5 catatan, dua baris. `hariBaru.id` tetap hanya id dokumen (keputusan K31 tidak berubah).
Asap cadangan 2 Des: 9 malam yang akan ditanya — jumlah catatannya sama dengan sebelum perbaikan. Uji: HB2, HB3 + kontrol.

**K29 (tinjauan ulang) — hapus kedatangan ber-upah titipan.** Kotak pasir `uji_masuk_tablet` (RODA CONTOH 19 Sep):
- *Temuan 4 — kalimat bagian titipan.* Titipan upah bongkar Rp70.000 disetujui, owner lalu menambah bongkar lewat koreksi jadi Rp120.000 → penolakan hapus berbunyi
  "Rp120.000 dari titipan tablet yang sudah disetujui". Kini bagian titipan = Σ nominal persetujuan berstatus disetujui yang id-nya di `bongkarTitipan` (paling
  banyak `biayaBongkar`): "Rp70.000 dari titipan tablet yang sudah disetujui (+ Rp50.000 diketik di kedatangan ini, bukan titipan)"; kabar & kalimat ketukan
  pertama kedatangan berkemasan: "Rp70.000 (Rp50.000 titipan tablet + Rp20.000 diketik di kedatangan ini)". Uang keluar `hk-` tetap seluruh `biayaBongkar` (yang
  dibaca mesin sebagai uang keluar). Persetujuan tidak terbaca → seluruhnya disebut titipan (seperti dulu). Data toko cadangan 2 Des: satu-satunya kedatangan
  bertitipan (28 Nov, Rp235.000 = 170.000 ongkos kirim + 65.000 upah bongkar, keduanya titipan disetujui) — kalimatnya tidak berubah.
- *Temuan 5 — jam uang keluar `hk-` tidak dijaga uji.* Kasus baru: kedatangan berkemasan 15 Sep 09:30 di HARI PATOKAN KAS (dipasang 21:00), dihapus 22:00 sesudah
  tutup → `hk-bk15` berjam 09:30, laci seharusnya 19 Sep & catatan susulan laci SAMA sebelum dan sesudah. Kontrol "jam hk- = jam hapus" kini BERBUNYI (dulu
  lolos: laci seharusnya −Rp70.000, tutup berikutnya LEBIH palsu Rp70.000). Kodenya sudah benar; yang ditambah penjaganya.
- *Temuan 6 — konfirmasi dua ketukan.* `susunHapusKedatangan` mengembalikan `yakin`: kalimat ketukan pertama yang menyebut uang keluar `hk-` ("… akan dicatat
  jadi uang keluar 19 Sep 2026 (biaya toko — laba hari itu turun Rp…)") dan titipan yang masih menunggu ("AWAS: 1 titipan … (Rp…)"). Lembar Stok `mHapus` memakainya
  (dulu selalu "Ketuk sekali lagi … stok & modal dihitung ulang", akibatnya baru tampil sesudah tersimpan).
- Uji: `uji_masuk_tablet.py` K29-4 (biasa & berkemasan campuran), K29-5, K29-6 + statis `stok.js`; kontrol +6.

## Paket varian (owner 3 Des 2026) — patokan belanja = HARGA, bukan merek
- **Barang masuk › pilihan varian** (`ckSaranVarian` → `ckIsiSaran`, stok-catat-logika.js): tiap varian membawa mutu, kelas, harga beli TERAKHIR (`kmHargaLaluMerk`:
  tanggal & pemasok; varian yang lahir dari buku lain → modal per kg bukunya, ditandai) dan tanda **lama** (0 kg & laju pakai 14 hari = 0, sama dengan Dasbor).
  Varian lama dilipat ke satu baris kecil. Berlaku di pita "sudah dicatat sebagai …" (nama tanpa buku) dan "punya varian … yang mana?" (nama berbuku).
- **Merek baru berkelas** (`ckMutuDiKelas`): mutu yang sudah dipakai di kelas itu + harga beli terakhir (kmRiwayatVarian), termurah dulu; satu ketukan
  (`mPilihMutu`) → baris jadi "<merek> · <mutu>", kelas tetap → Laporan › Harga beli membandingkannya dengan kelompok kelas + mutu yang sama.
- **Laporan › Harga beli** punya urut **Harga beli** (`LP_HB_URUT`): harga beli terakhir termurah dulu, kelompok tanpa harga beli paling bawah.
- Nama varian lama TIDAK diganti (buku, nota, riwayat aman). Tablet staf belum diubah (harga beli tidak ditampilkan ke staf).
- Dijaga `alat-uji/uji_harga_varian.py` (+ kontrol) & `uji_varian_merek.py`.

## Sisa buku karung ke wadah literan (owner 8 Des 2026, butir 3c)
- **Masalahnya:** merek yang bukunya tinggal kurang dari satu karung (chip "habis", panel "cocokkan dulu sebelum diarsipkan") tidak bisa diarsipkan, dan
  isi ulang wadah menolaknya ("kurang") karena `wbDokBukaKB` selalu membuka n × berat karung.
- **Logika** `sisa-buku-logika.js` (awalan `sbk`): `sbkSisa` (syarat: buku > 0 dan < berat satu karung, SELURUHNYA di tumpukan gudang, tidak dipegang keranjang /
  nota parkir — `kgDipegangMerk` di jual-logika, bukan merek literan langsung; `kurangSatu` = memang sisa tapi tertahan → layar menyebut sebabnya), `sbkPintu`
  (wadah AKTIF; taruh = slot deretan KOSONG dan sisa > 0,5 kg; tuang = tidak melewati batas menggunung), `sbkSusun` (satu kiriman):
  - **taruh di belakang W**: [cocokkan?] + lahir buku `Karung belakang W · M` + pindah buku M → buku itu (`bukaKarung`, `sisaBuku`) + catatan `karung`
    berkolom `kg` = sisa dan `penuhKg` = berat karungnya (digambar sebagian; karung bekasnya seukuran karung — `karungBelakang` & `wbKarungBekasKiriman`);
  - **tuang ke W**: [cocokkan?] + `takar` bertakaran `sisa` dengan sumber TANPA nama kolam (`merk: ''`, `merkAsal: M` — kolam karung lama bernama M tidak ikut
    turun) + pindah buku M → `Wadah W` (`takarId`, `sisaBuku`) + **karung bekas +1** seukuran karungnya (karungnya kosong saat itu juga — sama dengan
    karung sisa yang ditaruh di deretan lalu dituang habis; `wbKarungBekasKiriman`: karungId = id catatan takar, tanpa kolam, catatan "Karung sisa M dituang
    habis langsung ke wadah W"; akun bukan-owner = titipan `sisaTuang` di catatan takar). Kabar tidak menyebut "laba tidak berubah" bila karung bekas itu
    bernilai di buku (ikut laba sebagai selisih stok).
  Hasil timbang boleh diketik ulang: selisihnya lewat COCOKKAN tumpukan yang sudah ada (`susunSimpanCocok`: alasan di atas batas, ketukan kedua aneh / stok
  bertambah / baru saja dicocokkan diteruskan ke layar; akun bukan-owner ditolak — pindahkan sebesar buku). Modal ikut dari buku SESUDAH cocokkan (FIFO).
  Sesudahnya buku M = 0 → panel habis menawarkan Arsipkan. Mesin beku, pembantu & rules tidak disentuh.
- **Layar** (blok `blokSisaBuku` di `wadah-panel.js`; tiga pintu): panel habis Jual (`sisaPanelHabis`: pilih wadah → taruh / tuang → timbang → simpan),
  slot kosong "?" di Stok › Wadah literan (`blokSisaSlot` + `sbkCalonSlot`: "Atau taruh SISA BUKU di sini" — sisa ≤ 0,5 kg TIDAK jadi chip karena taruhnya pasti
  ditolak, cukup disebut "terlalu kecil untuk ditaruh di deretan — tuang langsung ke wadahnya"; batasnya satu dengan penyusun, `sbkKecilDitaruh`; pita kabarnya
  `pitaKabarSisa`), isi ulang tiga ketukan (merek bersisa
  ditawarkan "sisa X kg · kurang dari 1 karung"; langkah 2 = takaran "sisa X kg · semua" menyala sebagai bawaan → TUANG SISA, tapi 1 karung / ½ / kg TETAP ada
  untuk karung baru yang belum dicatat masuk → pita TANDAI UNTUK DICOCOKKAN, putaran 39 d). jual.js & stok.js tinggal memanggil pintunya.
  Riwayat barang & Papan Kapur menyebut "Sisa buku M … ditaruh di belakang wadah W / dituang langsung ke wadah W".
- Dijaga `alat-uji/uji_sisa_buku.py` (+ kontrol): logika di kotak pasir; panel wadah, pintu Jual & pintu Stok DIJALANKAN di jsc (`h` murni string) dan logikanya
  dirusak di kontrol; jual.js & stok.js dijaga jangkar KABEL (impor + pemanggilan pintu; impor yang hilang juga `periksa_impor.py`).

## Paket 8 Des 2026 bagian A — kantong literan bebas & bonus bebas (keputusan owner 5 Des 2026)
- **Kantong literan** (tombol kantong di baris literan → lembar Kantong): tanpa memilih = aturan lama PERSIS (mesin beku `tentukanKemasanLiteran`, gratis,
  `stokBahanLiteran` pakai id+1). Kasir boleh memilih paper bag 5/10 L, kantong kemasan dari SEMUA merek yang bukunya berisi, atau karung bekas; lembar bebas.
  GRATIS → melekat di baris literan (`kemasanLiteran`, `jumlahKemasanLiteranDipakai`, `biayaKemasanLiteran` masuk `hppTotalSaatJual`) + tanda `kantongDipilih`;
  buku dipotong di koleksinya sendiri (`koleksiKantongLiteran`: kantong kemasan → `stokBahanKemasan`). DIJUAL → baris `jenis 'wadah'` sendiri (harga katalog
  `hargaWadah`, omzet), terikat di keranjang lewat kolom layar `kantongUntuk`. `kantongPilih` = kolom layar (tidak ditulis). Batal nota / tarik balik rincian /
  batal karcis mencabut dokumen kantong dari koleksi yang sama.
- **Bonus bebas** (lembar Bonus; ketuk cepat "+1 bonus" kemasan tetap): kemasan `bonusUnit` n · literan `bonusLiter` (L) · karung `bonusKarung` (karung) ATAU
  `bonusLiter` + `bonusKg` (liter dari kolam merek yang sama). Jumlah fisik (`jumlahUnit` / `jumlahLiter` / `jumlahKarung`, `totalKg`) = bayar + bonus → stok &
  modal ikut, uang = harga × yang dibayar. Rumus satu `format.js bonusBaris` (bayar & bonus; liter di karung = pecahan karung) dipakai jatah nego, penjaga kiriman
  (per takaran wadah utuh, `gabungTakaranKirim`), Buku Nego, HET, struk. Bonus staf tetap jatah nego; minta owner membawa `bonus` (banyak) + `bonusSatuan`;
  nota memutus ulang bonus "jatah" dengan modal pasti. Nota karung berbonus tidak diretur lewat nota (seperti kemasan berbonus) — retur ketik tangan.
- Struk: "10 L × 13.500" (yang dibayar) + "+2 L bonus (gratis)" + "Kantong Kembang 10 kg (gratis)"; kantong otomatis tidak ditulis. Riwayat ikut menyebutnya
  (`rwTeksBaris` memanggil `stBonus` / `stKantongTeks` struk-logika — Beranda juga). Bundel uji jsc: riwayat-logika menarik struk-logika (`bundel_baru.py` ST_PEMAKAI).
- Dijaga `alat-uji/uji_kantong_bonus_bebas.py` (+ `--kontrol`, logika + layar asli di jsc). Mesin beku & rules tidak berubah.

## B16 · Penawaran harga (owner 4 Des 2026, "Bikin yang sederhana"; cabang `fitur/b16-penawaran`; RULES v29, mesin beku tidak diubah)
Penawaran (quotation) per pelanggan — terutama pelanggan usaha — dari KATALOG + HARGA pembeli itu, menumpang form Pesanan (B4). OWNER SAJA.
- **Membuat:** Jual › lembar Pesanan › form pesanan (isi nama & barang seperti pesanan biasa) → tombol kedua **"simpan sebagai penawaran"** di sebelah CATAT
  PESANAN (hanya digambar untuk owner; tidak ada di form ubah pesanan / dari jadwal rutin / dari penawaran). `penawaran-logika.js` `pwSusun`: nama & ≥ 1 barang
  wajib, barang tanpa harga ditolak DENGAN namanya. Harga = harga pembeli itu saat itu (`ctx.hargaBaris` = `bangunBaris` Jual: eceran / tingkat / khusus) —
  **dibekukan** per baris (`hargaSatuan`, `subtotal`, `hargaEceranSatuan` pembanding), `total`, `tingkat { id, nama } | null`. Setelan harga yang berubah sesudahnya
  tidak mengubah penawaran.
- **Nomor** `Q<yy>-<kode perangkat>-<n>` (kode = `fkKodePerangkat` faktur, urut 4 angka per perangkat per tahun, tidak pernah dipakai ulang) — dua perangkat
  tidak bentrok tanpa internet.
- **Masa berlaku** = setelan owner `berlakuPenawaranHari` di dokumen `aturanToko/pelanggan` (sama dengan hari pengingat order rutin; Pelanggan › Atur, kotak
  "Penawaran harga berlaku (hari)", bawaan 7, 1–60; `pesanan-logika` `poBerlakuPenawaran` / `poBacaAtur(teks, teksBerlaku)`). `berlakuSampai` = tanggal + hari
  (hari terakhir masih berlaku). **Lewat masa berlaku** (status dibuat / terkirim, hari > berlakuSampai) dihitung saat dibaca (`pwKeadaan`), tidak ditulis; kartu
  menulisnya merah. Penawaran yang lewat tetap boleh ditandai diterima — kabarnya mengingatkan untuk memeriksa harga.
- **Status** (`pwSusunStatus`, transisi sah saja): dibuat → terkirim → diterima | ditolak | batal; diterima → batal; ditolak / batal / jadi pesanan = akhir.
  **Kirim WA** (`pwTeksWa`: kop toko dari setelan struk, PENAWARAN HARGA, nomor, untuk, tiap baris "2 karung X 50 kg × Rp… = Rp…", TOTAL, berlaku sampai,
  catatan; `wa.me` ke nomor kartu pelanggan kalau ada — `tkWaNomor`, kalau tidak WhatsApp menanyakan tujuannya) dan **Cetak** (`pwGarisCetak` bentuk tanda terima
  `tt*` → printer gaya gambar & dialog cetak menggambarnya berlogo, pola slip titipan; `pwTeksCetak` untuk printer gaya teks) — yang PERTAMA menandai TERKIRIM
  (`pwSusunKirim`), kirim / cetak ulang tidak menulis apa pun. WA untuk yang sudah ditolak / batal / jadi pesanan ditolak; cetak arsip tetap boleh.
  **Ditolak** & **Batal** = dua ketukan (form alasan ≤ 120 huruf, lalu TANDAI DITOLAK / BATALKAN PENAWARAN; memakai `psBuka` mode pwTolak / pwBatal + `psAlasan`).
- **Jadi pesanan:** "diterima → jadikan pesanan" menandai DITERIMA lalu membuka form pesanan terisi (`pwDrafPesanan`: nama, alamat, barang, catatan "Harga sesuai
  penawaran No. … (total Rp…)", `dariPenawaran`); kartu yang sudah diterima punya "jadikan pesanan →". CATAT PESANAN menulis pesanan + penawaran **JADI PESANAN
  (`pesananId`) di KIRIMAN YANG SAMA** (`pwSimpanPesanan` di `psSimpan`; akun bukan owner ditolak). Sekali saja: yang sudah jadi pesanan / ditolak / batal tidak bisa
  dijadikan pesanan lagi. Nota pesanannya tetap memakai harga saat dicatat (jalur B4 apa adanya; harga penawaran ada di catatan pesanan).
- **Layar** (`pesanan-panel.js`, owner saja — `owner()`): bagian **Penawaran harga** di lembar Pesanan sesudah pesanan aktif: kartu aktif (dibuat / terkirim /
  diterima; nomor, isi, total, tingkat, berlaku sampai), lipatan **penawaran lalu** (jadi pesanan · ditolak · batal, 20 terbaru) dan satu baris **rekap 30 hari**
  (`pwRekap` / `pwKataRekap`: jumlah, nilai, jadi pesanan & persen — yang batal tidak dihitung — ditolak, lewat masa berlaku, teratas per pelanggan menurut jumlah
  penawaran lalu nilai jadi pesanan). Penangan `pw*` menolak akun bukan owner sebagai langkah pertama ("Penawaran diurus owner saja").
- **Data & akses:** koleksi `penawaran` (koleksi.js, kelas `tetap`; `toko.js` `ambilPenawaran`). Dokumen: `{ id, nomor, tanggal, jam, namaPelanggan, tingkat,
  alamat, catatan, tanggalKirim, noPO, baris[], total, berlakuHari, berlakuSampai, status, riwayatStatus[{ status, tanggal, jam, cara?, pesananId? }], alasan?, pesananId? }`
  (`tanggalKirim` & `noPO` boleh kosong; dokumen sebelum tinjauan B16-4 tidak punya keduanya = kosong).
  `akses.js` `KOLEKSI_OWNER_SAJA = ['penawaran']`: tidak di `BACA_STAF` / `BUAT_STAF` / `UBAH_STAF` — tablet tidak mendengarkannya, kirimannya ditolak penjaga
  (kalimat "membuat & mengubah penawaran harga (owner saja)"). Bukan uang & bukan stok: tidak ada kunci periode, tidak diarsip tutup buku.
- **Rules v29** (`docs/uji-rules-v29.md`): v28 + satu blok `match /penawaran/{id} { allow read, write: if owner(); }`, tanpa fungsi baru. Owner MENERBITKAN v29 di
  Console SEBELUM kode ini tayang — tanpa v29 pendengar `penawaran` di HP / Mac owner ditolak server: Jual owner memasang pita merah "koleksi ditolak server:
  penawaran" tiap dibuka sampai v29 terbit & aplikasi dimuat ulang (bukan kerusakan penjualan), dan simpan penawaran DITOLAK dengan kabar "… rules v29 belum
  terbit …" (`KABAR_PERMISI_PW`). Tablet tidak kena. Sidik `firestore.rules` di `docs/prosedur-pulih-darurat.md` ikut v29.
- **Uji:** `alat-uji/uji_penawaran.py` — kotak pasir jsc (susun & tolakan, harga beku, nomor, masa berlaku & lewat, setelan Atur, status sah, WA & garis cetak,
  draf & jadi pesanan sekiriman, penjaga & pendengar owner saja, aktif / lalu / rekap), LAYAR ASLI Jual › Pesanan di jsc (modul ES + delegasi asli, harness
  `uji_ketuk_ganda`: ketuk ganda, WA, diterima → form, CATAT PESANAN satu kiriman, ditolak dua ketukan, server menolak, tablet tanpa tombol / bagian), statis;
  `--kontrol` 75 kerusakan (43 logika, 24 layar, 8 statis) berbunyi semua. `periksa_rules.py` (v29: bentuk, cermin akses.js, model ★PW1–★PW15, beda v28 tepat ★PW1–★PW5; kontrol),
  `uji_rules_emulator.py` V29 (+ model di `--periksa`), `uji_akses_baru.py` (owner saja + 2 kontrol). CI bagian 2.
- **Belum:** pratinjau tampilan ke owner (tidak ada peramban di sesi pembuatnya — pakai tangkapan layar sebelum digabung); kop / logo cetak memakai setelan struk.
- **Tinjauan (9 Des 2026):**
  - **B16-1** Kirim WA memakai pola `bukaWa` (jual.js): jendela WhatsApp yang **ditahan peramban** (`window.open` → null) TIDAK menandai TERKIRIM —
    kabar "WhatsApp ditahan peramban — penawaran No. … BELUM ditandai terkirim …". Dulu tetap ditandai (status bohong).
    **Betulkan (tinjauan kedua):** "BELUM ditandai terkirim" hanya untuk penawaran yang memang akan ditandai (masih DIBUAT); yang sudah terkirim / diterima
    cukup "WhatsApp ditahan peramban — izinkan jendela baru …" (dulu kalimatnya dipasang tanpa syarat — kabar bohong).
  - **B16-2** Cetak: `cetak()` panel selalu mengembalikan janji `{ ok, kabar, awas }`; TERKIRIM ditulis **sesudah** cetakan jalan (printer tablet
    tercetak, atau dialog cetak peramban terbuka). Printer gagal / masih mencetak / hasil tak dikabari / halaman tanpa tempat cetak = BELUM terkirim
    (kabar menyebutnya). Penangan `pwCetak` mengembalikan janji itu → penahan ketukan ganda `dom.js` menahan ketukan kedua selama mencetak.
    **Betulkan (tinjauan kedua):** tulisan TERKIRIM disusun ULANG dari cache sesudah printer selesai (`pwSusunKirim(pwAmbil(id), 'cetak', …)`). Penahan
    berkunci `pwCetak|id`, jadi ditolak / batal / diterima di kartu yang sama tetap bisa diketuk selama mencetak — susunan saat ketukan dulu menimpanya
    kembali ke TERKIRIM (riwayat & alasan hilang). Status yang sudah bukan DIBUAT = tidak ada tulisan.
  - **B16-3** Pendengar `penawaran` **ditolak server** (v29 belum terbit, atau terbit sesudah aplikasi dibuka): `app.js` `koleksiDitolak` (statusFb.ditolak)
    → `jual.js` ctx `ditolak` → panel `pwTerbaca()`. Bagian Penawaran harga memasang pita `PW_KABAR_TAK_TERBACA` (bukan "Belum ada penawaran aktif"), form
    pesanan menyebut penawaran belum bisa disimpan, dan `pwSusun(…, { terbaca: false })` MENOLAK sebelum menulis — nomor lama tidak terbaca, jadi nomor baru
    bisa kembar (Q..-0001 lagi). Selama ditolak, katalog harga kasir juga tidak terbit otomatis (`kkBolehTerbit`) — terbitkan v29 dulu.
  - **B16-4** Isian form pesanan tidak lagi HILANG diam-diam saat "simpan sebagai penawaran": **tanggal kirim** & **No. PO** ikut penawaran (diperiksa seperti
    pesanan: tanggal rusak / sudah lewat dan PO > 30 huruf ditolak), tampil di kartu ("rencana kirim …" · "PO …"), di teks WA ("No. PO:", "Rencana kirim:"),
    di gambar & teks cetak, dan kembali ke form pesanan saat penawaran dijadikan pesanan (`pwDrafPesanan`). Centang **"ulangi sebagai order rutin"** membuat
    simpan penawaran DITOLAK beralasan (penawaran tidak membawa jadwal; jadwalnya dipasang waktu dijadikan pesanan) — dulu jadwalnya dibuang tanpa kabar.
    Rules tidak berubah (blok penawaran tidak membatasi kolom).
    **Betulkan (tinjauan kedua):** jadwal rutin yang dipasang di form pesanan-dari-penawaran TIDAK membawa awalan "Harga sesuai penawaran No. … (total …)"
    (`pwCatatanJadwal`, dipakai `pwSimpanPesanan` pada dokumen `orderRutin` di kiriman yang sama) — awalan itu hanya untuk pesanan pertama. Dulu ikut ke SETIAP
    pesanan dari jadwal itu (`poDrafDariJadwal`), lama sesudah masa berlaku penawaran lewat, padahal notanya memakai harga saat dicatat. Catatan penawaran &
    ketikan owner tetap ikut jadwal. Form (`ps-f-rutin-penawaran`) dan kabar simpan menyebutnya. Harga penawaran yang berlaku untuk order rutin = keputusan owner
    (belum ada; sekarang tidak ada harga penawaran yang dipakai nota).
  - **B16-5** Catatan penawaran yang panjang tidak lagi terpotong DIAM-DIAM saat dijadikan pesanan: catatan pesanan paling panjang 120 huruf dan awalan
    "Harga sesuai penawaran No. … (total …)" sudah memakai ±60 huruf. `pwCatatanTakMuat(draf)` → catatan penawaran yang belum ada utuh di catatan form;
    form pesanan menulisnya (keterangan peringatan `ps-f-catatan-pw`) sampai owner meringkas catatan sehingga isinya ikut. Data & rules tidak berubah.

## Rules v29 GABUNGAN (paket 8 Des 2026, cabang `perbaikan/paket-8-des-gabung`) — satu kali terbit
- `firestore.rules` v29 = `firestore.rules.v28` + **tepat tiga potongan**, sisanya sama huruf demi huruf (dijaga `alat-uji/periksa_rules.py`, yang mencabut
  baliknya v29 → v28):
  - **(v29-1) B16** blok `penawaran` — `allow read, write: if owner();` (owner saja; tablet tidak mendengarnya, `akses.js` `KOLEKSI_OWNER_SAJA`).
  - **(v29-2) KD-2** karcis kasir@ hanya bentuk karcis HP penjaga: fungsi `hariNilai`, `besokWib`, `kasirBuatJual` (tepat sebelum `stafJejak`) + baris create
    penjualan `(owner() && tglBaru) || (kasir() && kasirBuatJual() && tglBaru) || …` — disalin PERSIS (komentar ikut) dari `alat-uji/uji_rules_kasir_karcis.py`
    (`POTONGAN_FUNGSI`, `CREATE_V29`); `periksa_rules.py` mengimpor potongan itu dan menuntut salinan huruf demi huruf di berkas mentah.
  - **(v29-3) B1** baca `pengaturan`: `id in ['tempatSimpan', 'jenisBeras']` untuk `staf(['ben', 'karyawan'])` (= `akses.js` `DOK_STAF`; rak Jual tablet per
    jenis beras). Tulis tetap owner.
- Kasus server: `docs/uji-rules-v29.md` (★PW1–15, ★KD1–13, ★JB1–7; Wajib owner ★PW1, ★PW2, ★KD1, ★KD9). Model di `periksa_rules.py` (`KASUS_V29`,
  `BEDA_V28` = ★PW1–5, ★KD8–12, ★JB1–2) dan emulator (`uji_rules_emulator.py` bagian V29, kontrol per potongan; tanggal karcis besok / lusa / bulan depan
  digeser ke jam runner lewat `KD_GESER`). ★A1 (v7) & S-A1 kini berisi karcis berbentuk HP penjaga (`jenis`, `caraBayar`) — hasil v6/v7 sama.
- Urutan: terbitkan v29 SEBELUM kode paket 8 Des tayang (pita merah `koleksi ditolak server: penawaran` di Jual HP owner sampai terbit — bukan kerusakan
  penjualan; rak Jual tablet memakai tebakan nama jenis beras sampai terbit).
- **(v29-4) ARS-3 — commit TERPISAH** (bisa dibuang bila owner menolak): `stafMilikSendiri` (sesudah `hakDari`) + `allow get: if stafMilikSendiri(['ben',
  'karyawan'])` di `jagaLog` & `fotoBukti` — staf aktif membaca SATU absen jaga / foto bukti buatannya sendiri, jadi kiriman ulang absen yang sudah masuk tidak
  dicap "ditolak server" (kode `firebase.js` ARS-3 sudah siap). `periksa_rules.py` & emulator menerima v29 dengan atau tanpa potongan ini (kasus ★AR1–10 dan
  kontrolnya hanya berlaku bila terpasang); membalik commit ini mengembalikan v29 tiga potongan tanpa ubahan lain.

## Paket 9 Des 2026 — kantong untuk liter BONUS di baris karung (keputusan owner 9 Des 2026: "bisa keduanya")
- Baris **karung** yang diberi bonus **liter** (lembar Bonus → Bonus liter) punya tombol kantong; tombolnya hanya ada selama bonus liternya > 0 (bonus karung /
  tanpa bonus = tanpa tombol). **Bawaan = TANPA kantong toko** (liter bonusnya dituang ke wadah / karung pembeli): baris karung tanpa satu pun kolom kantong, HPP &
  dokumen nota persis seperti sebelumnya, buku kantong tidak berkurang.
- Dengan kantong toko = lembar Kantong yang SAMA dengan baris literan (`pasangKantong`, `pilihanKantongBaris`, `kantongBaris(k, liter bonus, bawaanTanpa)`):
  **Otomatis** (`KANTONG_OTOMATIS`, aturan lama mesin beku `tentukanKemasanLiteran` atas LITER BONUS — dihitung ulang tiap liter bonusnya berubah), atau pilih
  sendiri paper bag 5/10 L, kantong kemasan merek apa pun yang bukunya berisi, karung bekas, lembar bebas. GRATIS → melekat di baris karung (`kemasanLiteran`,
  `jumlahKemasanLiteranDipakai`, `biayaKemasanLiteran` masuk `hppTotalSaatJual`, tanda `kantongDipilih` — selalu, karena bawaan karung tanpa kantong), dokumen
  pakai id+1 di `koleksiKantongLiteran`. DIJUAL → baris `wadah` sendiri (harga `hargaWadah`, omzet; tanpa harga = ditolak, disarankan gratis) bertanda
  `kantongBonusLiter` (ikut nota) dan terikat lewat kolom layar `kantongUntuk`.
- Bonus liter dilepas / diganti bonus karung → pilihan kantong lepas & baris kantong dijual yang terikat dibuang (`buangKantongYatim`, juga di ganti pembeli &
  periksa keranjang pulihan bila bonus lewat jatah ikut dilepas). Kantong gratis = biaya → bonus staf diputus ulang dengan modal itu (lewat jatah = ditolak,
  jalan keluarnya disebut: dijual / tanpa kantong). Kalimat tolaknya (tinjauan 9 Des) utuh tentang KANTONGNYA — "Kantong gratis 30 × … (biaya toko Rp…)
  membuat bonus +5 L … lewat jatah — kantongnya tidak dipasang, bonusnya tetap. Berikan kantongnya dijual, atau tanpa kantong toko." (literan: "tanpa
  kantong") — bukan kalimat negoUlang "tidak berlaku lagi … minta owner … lepas bonusnya dulu" (minta owner tidak ada jalannya dari lembar Kantong). Hanya
  bila bonusnya memang masih sah tanpa kantong itu (dicek ulang); bonus yang sendiri sudah tidak sah tetap kalimat lama.
- **Persetujuan bonus hanya dengan kantong otomatis (owner 10 Des 2026: "Batasi ke otomatis", jawaban atas tinjauan 9 Des).** Persetujuan bonus owner
  (`ngSetujuBonusUntuk`) tidak melihat kantong. Akun staf di baris berbonus `disetujui` hanya boleh memakai kantong GRATIS yang biayanya tidak melebihi kantong
  otomatis (aturan lama atas liternya: liter bonus karung / liter fisik literan). Lebih mahal → hanya boleh bila bonus + kantongnya muat di jatah orangnya
  (`ngPutusBonus` memberi `jatah` lebih dulu); kalau tidak, lembar Kantong menolak kantongnya ("… disetujui owner hanya dengan kantong otomatis. Kantongnya tidak
  dipasang, bonusnya tetap. Pakai Otomatis, berikan kantongnya dijual, atau tanpa kantong"). Kantong DIJUAL & tanpa kantong selalu boleh; owner tidak dibatasi.
  Rumus satu: `kantongLewatOtomatis` (inti/format.js) dipakai `putusBonusBaris` (jual-logika) dan penjaga kiriman `bonusDalamJatah` (akses.js); patokannya kolom
  nota `biayaKantongOtomatis`, ditulis bersama `kantongDipilih` (karung: aturan lama atas liter bonus; literan: atas liter fisik). Literan TANPA bonus tetap bebas
  memilih kantong gratis (keputusan owner 5 Des: kantong boleh diberikan gratis). Uji: uji_kantong_bonus_bebas.py KB13, KB13b, KB13c, HAK + 6 kontrol.
- Liter bonus diubah: Otomatis ikut dihitung ulang; kantong PILIHAN SENDIRI (gratis / dijual) sengaja tetap (sama dengan literan), dan kabar `setelBonus`
  mengingatkan "kantong bonus tetap 1 × Paper bag 5 liter gratis (pilihan sendiri, tidak ikut liter bonusnya) — ketuk tombol kantong bila tidak muat" (hanya bila
  banyak liternya berubah). Keterangan kantong di lembar Bonus (`teksKantongLembarBonus`) menyebut kantong yang sedang dipakai, bukan selalu bawaannya. Rincian
  baris karung: bonus dulu, baru kantongnya (`teksBonusKantongBaris`; literan tetap kantong lalu bonus).
- Batal nota (90 detik & Riwayat), tarik balik rincian, batal karcis: `barisBerkantong` (wadah-jual-logika) = literan ATAU karung yang membawa kantong. Struk &
  Riwayat: "+5 L bonus (gratis)" lalu "Paper bag 5 liter (gratis)" (`stKantongTeks`, kalimat literan). Ulangi nota: bonus tidak diulang → kantong dijual untuk
  bonus liter (`kantongBonusLiter`) dilewati & disebut. Retur: nota karung berbonus tetap ditolak lewat nota (cabang dasar). Modal pasti nota berat asli
  (rata-rata) membawa biaya kantongnya. Adegan serok (karung → kantong → ikat) saat liter bonus diberi kantong toko — diam bila saklar Animasi mati.
- Dijaga `alat-uji/uji_kantong_bonus_bebas.py` bagian KB (logika), layar karung (jsc), hak tablet + `--kontrol`; `peta_akses.py
  --kiriman` mengukur 7 baris karung berkantong (ben 17/20, karyawan 16/20). Mesin beku, rules & kasir*.html tidak berubah.
  Hak tablet (tinjauan 9 Des): nota SUNGGUHAN Ben & karyawan dari jual-logika (4 cara kantong liter bonus: kemasan gratis, otomatis, kemasan dijual, paper bag
  dijual) diberi atribusi `beriAtribusiAkun`, lalu tiap dokumennya (penjualan, pakai di `stokBahanKemasan` & `stokBahanLiteran`) dinilai TEKS `firestore.rules`
  lewat `alat-uji/rules_mini.py` (bukan pencocok teks — isi stafBuatTipe / aktifDengan / tglStaf yang berubah ikut ketahuan); penjaga perangkat akses.js
  dinilai di jsc yang sama (periksaKiriman), kontrolnya lewat RUSAK.

## Karung bekas gratis dari tablet (keputusan owner 10 Des 2026; cabang `fitur/karung-bekas-gratis`; mesin beku, rules & kasir*.html tidak berubah)
Pembeli minta karung bekas gratis: nego tidak bisa sampai Rp0 (lantai nego mesin beku) dan Potongan nota = nego (staf ditolak). Sekarang:
- **Tombol "berikan gratis" / "jual biasa"** di baris keranjang KARUNG BEKAS dari tab Wadah (`bisaKarungGratis`: jenis `wadah`, `karungbekas`, bukan kantong yang
  terikat ke literan / liter bonus karung — gratisnya lewat lembar Kantong — bukan pengganti retur). Owner & semua staf. `toggleWadahGratis` membangun ulang baris
  dengan tanda `wadahGratis` (`benderaBaris` membawanya: ganti pembeli, ubah lembar, keranjang pulih, struk parkir): `hargaSatuan` 0 → `hargaTotal` 0, harga katalog
  tetap di `hargaAsli` (nota: `hargaAsliSatuan`), tanpa nego / harga pas; nego baris gratis ditolak (`tolakNegoBaris`, `terapkanNego`).
- **Nota:** baris `wadah` Rp0 bertanda + dokumen `pakai` id+1 yang SAMA dengan dijual (buku karung bekas terpotong; catatan "Karung bekas gratis untuk pembeli …");
  `hppTotalSaatJual` tetap = modal × lembar → laba turun sebesar modalnya (biaya toko). Potongan nota & pembulatan tidak jatuh ke baris Rp0. Kabar nota: "N lembar
  karung bekas gratis". Struk & Riwayat: "Karung bekas × N (gratis)" Rp0 (`stTeksGratis`). Batal nota (90 detik & Riwayat) mencabut pakai-nya seperti wadah dijual.
  Ulangi nota: TIDAK diulang, disebut ("… — tidak diulang, ketuk "berikan gratis" lagi bila pembeli minta"); literan tanpa kantong yang diikuti karung bekas gratis
  bukan pasangan "kantong dijual" (`kantongDijualNota`).
- **Batas harian = setelan owner** `aturanToko/peran.karungGratisHarian` (Menu › Toko ini › Peran & persetujuan › Atur, "Karung bekas gratis per hari"; bawaan 5 =
  `KARUNG_GRATIS_BAWAAN` format.js = `NG_BAWAAN.karungGratis`; 0 = staf tidak boleh; dibaca `ngAtur().karungGratis`). SATU jatah seluruh toko per hari:
  `jatahKarungGratis` = lembar gratis di nota hari ini yang sudah tercatat (`lembarGratisTercatat`, semua tablet, staf & owner, nota berlaku) + keranjang ini +
  struk parkir perangkat ini. Owner tidak dibatasi. Lewat batas → tombol menolak dengan sisa jatah & jalan keluarnya (kurangi / jual biasa / minta owner menambah
  jatah / owner yang mencatat); dicek lagi saat + lembar dan saat mencatat (`tolakGratisNota`, simpanNota).
- **Penjaga kiriman** (akses.js `karungGratisDalamBatas` lewat `tindakanKiriman(D, jatahNego, karungGratis)`; app.js `setelSumberHak` memberi
  `karungGratis: { batas, sudah: lembarGratisTercatat }`): karung bekas gratis staf dalam batas hari itu (per tanggal nota) BUKAN nego. Lewat batas, tanda
  gratis di barang lain / tanpa bentuknya (`gratisTakSah`), baris Rp0 tanpa tanda, atau setelan tidak diketahui = nego → ditolak seperti nego lain.
  Rumus satu: `lembarKarungGratis` (inti/format.js) dipakai layar & penjaga.
- **Batasan jujur: jatah dijaga di TIAP PERANGKAT, bukan di server.** Hitungan "sudah tercatat" dibaca dari simpanan perangkat itu (`lembarGratisTercatat`
  atas `ambilPenjualan()` lokal), dan penjaga kiriman (`periksaKiriman` di `firebase.js tulisBerkas`) dinilai SEKALI sebelum dikirim. Rules v29 sengaja
  tidak diubah dan tidak membatasi baris Rp0 bertanda. Akibatnya jatah "seluruh toko" bisa SEDIKIT terlewati bila (1) dua tablet mencatat gratis bersamaan,
  (2) tablet offline yang notanya tertahan di antrean baru terkirim kemudian, atau (3) tablet yang baru menyala belum memuat nota hari itu (tercatat = 0).
  Owner tetap melihat tiap lembar gratis di Riwayat ("Karung bekas × N (gratis)") dan di nota. Menutup celah ini butuh rules (hitungan per hari di server).
- **Pil di baris karung bekas** (`pilGratis`, tinjauan 10 Des 2026): staf melihat sisa jatahnya; jatah yang sudah lewat disebut kelebihannya
  ("✓ gratis · lewat jatah N lembar — ketuk = jual biasa, atau kurangi", awas), jatah habis "berikan gratis · jatah hari ini habis (N lembar)" (awas),
  setelan owner 0 "gratis ditutup owner" (awas; ketuk = kalimat jalan keluar). "Jual biasa" selalu boleh, juga saat jatah lewat.
- Rules v29 menerima nota staf berisi baris Rp0 bertanda (stafBuatJual tidak membatasi hargaTotal / kolom) — dinilai TEKS `firestore.rules` lewat
  `rules_mini.py`. Dijaga `alat-uji/uji_karung_bekas_gratis.py` (+ `--kontrol`: logika, layar Jual asli di jsc, hak tablet Penjaga laci & karyawan, teks Menu & app.js;
  tinjauan 10 Des 2026: `setelSumberHak` app.js dijalankan di jsc + nama yang dipakainya wajib diimpor, layar Menu asli › Peran & persetujuan › Atur dijalankan).
- **Menunggu keputusan owner** (tinjauan 10 Des 2026 — kode TIDAK diubah; yang tertulis di sini perilaku sekarang apa adanya):
  1. Karung bekas sebagai KANTONG literan / liter bonus yang dipilih GRATIS di lembar Kantong (jalur 5 & 9 Des) tidak masuk jatah harian ini dan tidak
     diperiksa penjaga kiriman; setelan "0" pun tidak menutupnya, lembarnya berapa pun (biayanya masuk HPP baris literan; kabar "Terjual DI BAWAH MODAL"
     tetap ke owner bila harga di bawah modal). Pilihan: ikut jatah yang sama, lembar kantong gratis pilihan staf dibatasi, atau tetap di luar jatah
     (kalimat setelan di Menu lalu perlu menyebutnya).
  2. Karung bekas gratis yang dicatat OWNER ikut menghabiskan jatah staf hari itu (`lembarGratisTercatat` menjumlah semua nota hari itu, siapa pun
     pencatatnya); kalimat tolak staf belum menyebut "termasuk catatan owner". Pilihan: hanya nota staf yang dihitung, atau tetap dihitung + disebut.
  3. Nota yang isinya HANYA karung bekas gratis (Rp0) boleh dicatat dari tablet dan terhitung satu nota / pembeli (jumlah nota, KPI). Pilihan: boleh
     seperti sekarang, atau ditolak untuk staf (karung bekas gratis menempel di nota belanja).
  4. Laporan per merek: biaya karung bekas gratis masuk kelompok "Wadah dijual (karung bekas, kantong)" dengan omzet 0, jadi kelompok itu tampak rugi, dan
     belum ada tempat melihat berapa lembar gratis, oleh siapa, berapa biayanya. Angka labanya sudah benar. Pilihan: kelompok sendiri "Karung bekas gratis
     (biaya toko)" atau ringkasan lembar & biaya per hari per orang.

## Belah kemasan hasil adukan (keputusan owner 10 Des 2026; cabang `fitur/belah-kemasan`; RULES v30, mesin beku tidak diubah)
Contoh owner: kemasan nama X 5 kg habis, X 10 kg masih ada → 1 × 10 kg dibelah jadi 2 × 5 kg lewat ADUKAN (stok 10 kg turun, 5 kg naik).
- **Ukuran apa pun boleh dibongkar.** `stok-adukan-logika.js`: `UKURAN_BAHAN_KEMASAN` (50 / 25) dibuang — calon bongkar = semua kemasan jadi yang bersisa
  (`calonKemasanBahan`), unit dibongkar bilangan bulat. Penjaga lama tetap: nama sama ukuran SAMA = lingkaran (ditolak); ukuran beda boleh. Layar Adukan biasa
  (Stok › Adukan) dan tablet (hak adukan staf seperti dulu). Ukuran hasil tak lazim (mis. 2,5 kg dari tombol belah) ikut tampil di pilihan ukuran.
- **Tombol cepat "Belah dari L kg"** (kemasan HABIS, sisa ≤ 0): (a) Jual — kartu kemasan per nama (`km-belah`, di bawah tombol ukuran) & lembar "habis — mau
  diapakan?" (di samping "Isi — adukan"); (b) Stok › Gudang — kartu "Kemasan habis · bisa dibelah". Syarat: kemasan BERNAMA SAMA ukuran L > S yang masih bersisa
  (Jual: sisa chip = sesudah keranjang & struk parkir; Stok: buku − yang dipegang keranjang Jual) dan L habis dibagi S — dipilih L TERKECIL; sisa unitnya
  disebut. Satu rumus: `belahPilih` (Jual memakai chip raknya; Stok `belahUntuk` atas buku, tanpa yang diarsipkan). Ketukan → Stok › Adukan dengan draf
  TERISI (`drafBelah`): bahan 1 × L, hasil nama sama ukuran S × L/S, kantong = kantong yang terakhir DIPAKAI produk itu ukuran S (`kantongHasilTerakhir`:
  catatan produksi berkantong — beli jadi & ½ karung dilewati; belum pernah → "pilih sendiri"), lembarnya L/S, tanggal hari ini. TIDAK ADA tulisan sebelum
  SIMPAN (draf cuma di localStorage perangkat). Draf adukan lain yang belum disimpan TIDAK ditimpa (tinjauan 10 Des): isinya dibanding (`drafSama`), yang
  berbeda → draf lama tetap tampil, draf belah menunggu (`belahTunda`) sampai "Pakai draf belah" (draf lama dibuang) / "Tetap draf ini". Simpan = alur adukan
  yang sudah ada, semua penjaganya berlaku.
- **Kantong lama KEMBALI ke buku kantong (berlaku untuk SEMUA bongkar kemasan lewat ADUKAN, termasuk 50 / 25 kg yang sudah ada).** Per baris kemasan
  dibongkar: satu dokumen `{ tipe: 'kembali', jenis, jumlah = unit, hargaTotal = jumlah × modal per lembar jenis itu SEKARANG, tanggal, jam, batchProduksi,
  catatan }` di buku kantong KEMASAN (`stokBahanKemasan` saja). Jenis = kantong di catatan produksi TERAKHIR kemasan itu (nama + ukuran; yang dikoreksi, gabung
  karung, pindah buku & rework tidak dihitung); beli jadi / ½ karung / tanpa kantong / belum pernah dibuat / bungkus yang bukan kantong kemasan yang dikenal
  (paper bag, karung bekas) → tidak ada yang kembali, layar menyebut sebabnya. Kantong gabungan lama (pensiun 11 Okt) dipetakan ke kantong per merek bila
  namanya cocok TEPAT SATU dengan nama produk (selain itu gabungan apa adanya). Mesin beku membaca 'kembali' di cabang "selain pakai / opname / saldoAwal":
  sisa naik, harga rata-rata tetap (rata-rata baru jatuh di antara rata-rata lama & nilai bulatnya → dibulatkan sama). TIDAK ditulis (tinjauan 10 Des, tanda
  awas di layar) bila modal per lembar kantongnya Rp0 (belum pernah dibeli — Rp0 akan menurunkan rata-rata selamanya) atau modal kemasan yang dibongkar lebih
  kecil dari harga kantongnya (data janggal).
- **Bukan bongkar sungguhan → tidak ada kantong kembali** (tinjauan 10 Des): Jual ½ karung (`setengah-logika skPecah` → `draf.kantongTidakKembali`): karung
  50 kg-nya tidak dikosongkan, jadi modal 25 kg = ½ modal utuh, batal nota / urungkan karcis tidak meninggalkan catatan kantong, nota ½ dari tablet tidak
  menunggu rules v30. "Buka kemasan" ke wadah / karung belakang (`jual-logika susunBukaKemasan`) juga belum mengembalikan kantong — MENUNGGU keputusan owner.
- **Modal hasil** = nilai kemasan dibongkar − nilai kantong kembali + kantong baru + upah, dibagi menurut kg (`bagiBiayaAdukan`, Σ persis);
  `hppSumberPerKgDipakai` = bahan BERSIH per kg. Rincian adukan menyebut kantong yang kembali ("bahan RpA (RpX dikurangi kantong lama kembali RpY)" — X =
  seluruh bahan, juga karung pada adukan campuran); hapus adukan mencabut dokumen 'kembali'-nya (kelompok bertahap memuatnya) dan DITOLAK bila lembar yang
  kembali sudah terpakai lagi sehingga buku kantongnya jadi minus (bersih per jenis: − kembali + pemakaian kantong adukan itu sendiri; pola hapus beli kantong);
  koreksi biaya tidak menyentuhnya (adukannya tetap ada).
- **Bukan uang.** Pembaca buku kantong di `baru/js` (daftar di `uji_belah_kemasan.py PEMBACA`): uang keluar / arus kas / jurnal / kendali biaya / belanja /
  riwayat harga & buku beli kantong hanya membaca tipe 'beli'; laju = 'pakai'; susut = 'opname'; riwayat & batal barang: 'kembali' milik Adukan (seperti 'pakai').
  Neraca: nilai kantong naik sebesar kantong yang ada lagi; kemasan yang dibongkar turun — jumlahnya tetap.
- **Tablet & rules v30** (satu-satunya ubahan rules): `stafKembali` di create `stokBahanKemasan` SAJA (buku literan paper bag / karung bekas tidak dibuka —
  keputusan owner 7 Okt tetap) — Penjaga laci & karyawan boleh MEMBUAT tipe 'kembali' atas namanya, `tglStaf`, jenis berbentuk kantong kemasan
  `<ukuran>kg_<merek>` (`akses.js KEMBALI_JENIS_RX` = pola rules), jumlah bulat 1..100, hargaTotal ≥ 0 (cermin `akses.js kembaliSah`; tipe lain selain 'pakai'
  tetap owner). hargaTotal tanpa batas atas & tanpa kaitan ke adukan = risiko diterima, MENUNGGU owner (`docs/uji-rules-v30.md`). Satu baris bongkar dari
  tablet paling banyak 100 unit; batas dokumen sekali kirim (`batasDokumenKirim` → `draf.batasDok`) ikut menghitung dokumen kembali (`peta_akses.py
  --kiriman`: 8 hasil berkantong + 1 kembali = 18 / 20). Sebelum v30 terbit adukan tablet yang membongkar kemasan ditolak server seluruhnya → kabar
  "… biasanya karena rules v30 belum terbit" (`KABAR_PERMISI_V30`, hanya akun bukan-owner — `r.kabarIzin`), draf tetap; server lambat → draf sudah kosong,
  penolakan hanya di Antrean kirim. Uji server: `docs/uji-rules-v30.md` (★BK; Wajib owner memuat ★BK3 Penjaga laci dengan UID tablet asli = pembeda v30).
- Dijaga `alat-uji/uji_belah_kemasan.py` (logika, tablet + penafsir mini atas teks rules v30 & v29, layar Jual & Stok asli di jsc, pembaca terdaftar,
  `--kontrol`, asap cadangan toko lokal: laba · arus kas · neraca bulan lampau byte-sama sebelum / sesudah), `periksa_rules.py` (v30), `uji_rules_emulator.py` (V30).

## Catatan sistem 15 Des 2026 (Apple Notes owner; cabang `fitur/belah-kemasan-karung-gratis-gabung2`; RULES v30-2, mesin beku tidak disentuh)

Lima butir, satu paket dengan karung bekas gratis & belah kemasan (keputusan owner lewat tanya-jawab 15 Des):
- **Struk: "kemasan" → "karung" di SEMUA ukuran** (`struk-logika` namaBaris / jumlahBaris / stBonus): "Lele Special karung 10 kg · 2 karung × 72.000",
  "+1 karung bonus (gratis)". Teks cari tetap menemukan bentuk lama. "Bal" tidak dipakai (bukan satuan beras baku).
- **Sisa susut di bawah ½ karung dijual ½ karung** (`jual-logika` sisaSetengahInfo / maksUntuk / bangunBaris / pecahItemsWadah): sisa buku sesudah karung
  bebas biasa ≥ setelan owner `aturanToko/peran.sisaSetengahKg` (bawaan 20, 1–25; Menu › Peran & persetujuan › Atur) dan < ½ karung → ½ karung lagi =
  SELURUH sisa (tanda `sisaSetengahKg` di baris nota), buku jadi 0, uang ½ karung. Buku bertimbang (berat asli) ikut. Uji: `uji_sisa_setengah.py`.
- **Kg bebas di belakang wadah** (`wbDokBukaKB` / `susunBukaKarung` opsi.kg, layar Stok "Karung di belakang"): 5/10/15/20/25 kg atau ketik, bawaan 1 karung
  penuh; catatan karung `{kg, penuhKg, sebagian}`; karung SEBAGIAN tidak jadi karung bekas saat habis (karung asalnya masih di gudang — bawaan, belum ditanya
  owner). Uji: `uji_taruh_sebagian.py`.
- **Karung bekas per merek & ukuran** (`karung-bekas-logika.js` baru): buku `karungbekas_<uk>kg_<merek>` di stokBahanLiteran; buku lama `karungbekas` =
  "Karung bekas campur". Kelahiran dari karung yang dituang habis → buku merek asal & ukurannya (buku baru diberi harga setelan dulu: saldoAwal +1 / opname −1
  bertanda `nilaiKarungBekas`, `dariId` kirimannya); ADUKAN melahirkan karung bekas dari karung pemasok yang dituang (`karungBekasDariBahan`: floor(kg ÷
  berat), dokumen `'kembali'` di buku literan, nilainya dikurangkan dari bahan, hapus adukan mencabutnya); kantong hasil 25/50 kg boleh karung bekas
  seukuran (+ campur) — `pakai` di stokBahanLiteran; kantong karung bekas kembali saat kemasannya dibongkar. Jual: tiap buku per merek yang bersisa = tombol
  sendiri (dibatasi bukunya; harga ikut campur bila belum disetel), boleh gratis, pilihan kantong literan. Nilai per ukuran: `nilaiLembar` (50 kg & campur) +
  `nilaiLembar25` (Stok › Wadah literan). Uji: `uji_karung_bekas_merek.py`.
- **Karung adukan yang habis di belakang wadah balik ke buku kantongnya** (`susunBukaKemasan` mencatat `kantongKembali` dari `kantongTerakhir`; `wbKbTujuan`):
  kantong kemasan → opname +1 di stokBahanKemasan bertanda `bukuKantong` (nilaiRp = modal kantong); karung bekas → buku karung bekasnya; tanpa catatan →
  campur. Akun bukan-owner menitip (tanda membawa `jenisKb` / `koleksiKb`), owner mencatat. Riwayat & batal ikut mencabutnya.
- **Rules v30-2**: fungsi `stafKembaliKB` + sambungan create di blok stokBahanLiteran (tipe `'kembali'`, jenis karung bekas, 1..100, ≥ 0, tglStaf) — cermin
  `akses.js kembaliSahKB`. Kasus Playground ★BK24–★BK35 (Wajib + ★BK24). Kelahiran opname tetap dititip.

## Harga acuan Bapanas: harga kemarin + tombol "Tarik sekarang" (keputusan owner 16 Des 2026: "Kemarin + tombol tarik"; cabang `perbaikan/acuan-bapanas`)

- **Sebab gagal (selidik 16 Des):** (1) harga beras `today` di Panel Harga Bapanas masih 0 sampai pagi — fungsi server Jumat 06.00 hanya membaca `today`,
  jadi hasilnya selalu kosong; (2) dari server Google Jakarta ketiga permintaan habis waktu 30 detik (27 Nov & 11 Des), padahal dari perangkat di Indonesia
  dijawab ±0,5 detik — dugaan kuat alamat cloud diblokir (belum terbukti).
- `functions/acuan.js` `sisirHarga`: `today` 0 / tidak sah → `yesterday` DENGAN tanggal `yesterday_date`; tanpa tanggal terbaca = dilewati (tidak ditebak).
  Server baru memakainya sesudah owner memasang ulang (`bash functions/pasang.sh` di Cloud Shell) — tidak wajib, tombol di bawah tidak bergantung server.
- `baru/js/layar/acuan-bapanas-logika.js` = SALINAN PERSIS bagian pembaca `functions/acuan.js` (di antara dua penanda) + `tarikDariPerangkat` (tiga tingkat
  berurutan, 20 detik per tingkat, tanpa cookie/cache). Ubah di `functions/acuan.js` dulu lalu salin — `alat-uji/uji_banding_pemasok.py` menolak beda
  satu huruf dan membandingkan hasil keduanya atas contoh yang sama.
- Harga & Pemasok › Banding › Harga acuan: tombol **Tarik sekarang** (harga.js `bdTarikSekarang`) → `BC.bcSusunTarikPerangkat` menulis
  `aturanToko/acuanTarik` bertanda `dari: 'perangkat'`; tarik GAGAL tidak menimpa hasil ok sebelumnya. Kalimat menyebut "lewat perangkat owner" /
  "lewat server (Jumat 06.00)". CSP /baru/ connect-src + `https://api-panelhargav2.badanpangan.go.id` (API ber-`Access-Control-Allow-Origin: *`;
  `alat-uji/uji_csp.py` membukanya hanya bila modul ini memakainya).
- Dibuktikan 16 Des dari peramban sungguhan (pane pratinjau): 4 harga (eceran & penggilingan, premium & medium) bertanggal 15 Des dalam 1,1 detik; grosir kosong.

## Keputusan tertunda diputus (owner 16 Des 2026; cabang `paket/keputusan-16-des`)

- **Alias nama lintas tutup buku (PBP-10, "Bikin alias").** SATUKAN sesudah tutup buku menulis `aturanToko/pelanggan.aliasArsip`
  `{ kunciLama: { ke, nama, dari, pada } }` (dokumen yang memang dibaca tablet — rules tidak berubah). Ringkasan tahun yang diarsip TIDAK ditulis ulang;
  `toko.js ringkasArsip()` membacanya lewat `terapkanAliasArsip` (pelanggan & kredit.hari nama lama digabung ke nama baru, alias berantai diikuti, salinan —
  ringkasan asli utuh). Nama yang hanya hidup di ringkasan sekarang BOLEH disatukan (alias saja). Simpan Atur pelanggan mempertahankan `aliasArsip` (seperti `cap`).
- **Rutin manual = hari dagang.** `rutin-logika.js rnHariDagang`: sebelum JAM_BATAS_TUTUP selama Tutup hari kemarin belum ada = masih kemarin; sesudah Tutup hari
  kemarin tercatat, pagi itu sudah hari baru. Dokumen centang tetap bertanggal kalender; putarannya (periode) mengikuti hari dagang. Judul: "Hari dagang 2 Des (belum Tutup hari)".
- **Rencana beli: tanda "Bulan ini lebih cepat"** bila laju bulan berjalan ≥ `SG_CEPAT_KALI` (1,5×, angka owner) laju rencana, dihitung sesudah
  `SG_CEPAT_MIN_HARI` (7) hari berjalan; dibandingkan angka mentah (tampil dibulatkan); kelas/nama BARU tidak diberi tanda. Tanda saja — jumlah karung tidak diubah.
- **Harga acuan Bapanas: SELALU harga KEMARIN** ("selalu kemarin", owner 16 Des): jam 05.06 WIB angka `today` baru sebagian pasar (semua jenis eceran ±8 % di
  bawah kemarin). `functions/acuan.js` (dan salinannya `acuan-bapanas-logika.js`) memakai `yesterday` bertanggal `yesterday_date` untuk bentuk Panel Harga;
  `today` diabaikan; tanpa tanggal kemarin / kemarin 0 = dilewati. Menimpa aturan #256 "kemarin bila hari ini 0".
- **Tidak diubah (keputusan owner):** nota dari penawaran tetap harga hari itu; jatah karung bekas gratis tetap termasuk nota owner; laci uang ditunda (belum punya
  laci); APK SUNMI batal (cetak per potong sudah gagal 20 Nov; struk bergambar lewat jaringan).

## Tarik server yang gagal tidak menimpa hasil "Tarik sekarang" (owner 16 Des 2026; cabang `perbaikan/acuan-server-tidak-menimpa`)

- Server Google tidak tersambung ke Bapanas, jadi `tarikAcuan` (Jumat 06.00) hampir pasti GAGAL. Dulu hasil gagal itu MENIMPA `aturanToko/acuanTarik` — daftar harga
  dari tombol "Tarik sekarang" hilang tiap Jumat pagi. Kini `functions/acuan.js putusTulisTarik`: server gagal + hasil OK ada → cukup `set({ serverGagal }, { merge: true })`;
  selain itu ditulis penuh. Layar (`bcTarik`) menyebut "Tarik server <tgl> GAGAL (…) — tidak menimpa hasil ini."
- Berlaku sesudah owner memasang ulang fungsi server (Cloud Shell: `bash functions/pasang.sh`) — sekalian memasang kabar jaga / periksa toko / kabar omzet terbaru.

## Bayar bon yang rapi (keputusan owner 16 Des 2026: "Oke, bangun"; cabang `fitur/bayar-bon-rapi`; RULES v31, mesin beku tidak disentuh)

Asal: analisis cadangan 16 Des — bon dibayar di meja saat belanja lagi, PER NOTA (bukan tertua dulu), dan dicatat susulan dari Mac owner.

- **Bayar MENUNJUK NOTA.** Lembar bayar (Pelanggan › Bon) memajang nota terbuka orang itu (`bon-logika.js bnNotaOrang`, kunci `n:<nota>` / `sa:<saldo awal>`);
  nota yang diketuk ditulis di catatan bayar sebagai `untukNota` dan `faktur-logika.js fkTujuanBayar/fkAlokasi` membaginya ke nota itu. TOTAL bon tetap dari
  mesin (`hitungPiutang` tidak diubah) — yang berubah hanya nota MANA yang padam. `bnCocok`: pilihan kasir menang (lebih dari nota pilihan DITOLAK), pas TEPAT
  satu nota → ditunjuk sendiri, pas dua nota → tidak menebak (tertua dulu + kalimat). Catatan lama tanpa `untukNota` terbaca seperti dulu (tidak ditulis ulang).
- **2 Jan 2027 — jalan tutup bon ikut membaca nota yang ditunjuk:** `bon-logika.js jalanTutupBon` dulu masih tertua-dulu murni, jadi bon yang disebut lunas di
  rata-rata hari bon tertagih (`tertagihBon`) dan kebiasaan bayar (`pnKebiasaanBayar`) bisa berbeda dari yang terbuka di buku bon. Kini sisa per bon = `fkAlokasi`
  dan pembayaran bertunjuk memesan nota itu lebih dulu (`fkDituju`, aturan yang sama). Total bon, kas, laba tidak berubah. Uji: `uji_pelanggan_baru.py` (Pak Contoh
  Tunjuk + 2 kontrol). Dua pembaca lain ikut: tempo bayar di laba per pelanggan (`laba-pelanggan-logika.js pgTempo`) dan margin bon yang lepas ke "diterima tunai"
  (`laporan-logika.js lpJalanBon`, juga bon terbuka yang dibawa saldo pembuka tutup buku). Keduanya membagi menurut waktu: nota yang ditunjuk dulu selama masih
  terbuka saat uangnya datang, jadi bulan yang sudah lewat tidak berubah. Potret 2026 sudah beku, tidak ikut berubah. Kartu orang yang berganti nama bertanya ke gerbang kasir atas nama tercatat (`kartuOrang`, uji `uji_ganti_nama_pelanggan.py`).
- **2 Jan 2027 — ASAP data toko sesudah tutup buku:** asap ritual 2026 (`uji_kunci_periode.py`, `uji_tutup_buku_bertahap.py`) dilewati bila cadangan ber-`eraTutupBuku`;
  asap stok, pelanggan, dan karcis menerima buku yang catatan tahunnya sudah diarsip. Ritual penuh atas cadangan sebelum tutup buku tetap lewat `--asap=`.
- **Uang diterima kemarin (catatan susulan).** `susunBayarBon` opsi `diterima`: tanggal catatan = hari uang diterima (kas hari itu), jam KOSONG, `susulan` +
  `dicatatTanggal/dicatatJam`. Karyawan dibatasi `aturPelanggan().bonMundurStaf` (0/1/3/7 hari, bawaan 1) — dijaga aplikasi; server hanya menjaga bulan
  (`tglStaf`). Uang kemarin tidak boleh menutup nota yang lahir sesudahnya.
- **Penjaga kembar.** Orang + tanggal + jumlah yang sama sudah tercatat → ditanya dulu (ketukan kedua = `yakinKembar`). Yang dihitung hanya pembayaran bon
  yang berdiri sendiri; uang yang terikat notanya (`notaTrxId`), pesanan (`untukPesanan`) atau surat jalan (`untukSJ`) bukan kembaran.
- **Bukti bayar & struk sisa bon** (`bukti-bayar-logika.js`): kertas ringkas — dibayar, SISA BON / LUNAS, nota yang belum lunas (maks 6 baris), dua tanggal bila
  susulan; teks polos dipatah di spasi. Dicetak dari tablet (pos terima bon); QR di bawahnya = halaman cek bon orang itu.
- **Bukti bayar bon keluar sendiri / tidak (owner 25 Des 2026).** `aturanToko/struk` `oto.bukti` = `ya` (bawaan) | `tidak`, satu untuk semua perangkat;
  saklarnya di lembar bayar bon (owner) dan Jual › Struk › Atur struk. Mati → tombol "Cetak bukti" di pita tetap ada; ringkasan cek bon tetap disegarkan.
- **Tautan cek bon lahir sendiri.** `app.js sinkronCekBon`: perangkat owner membuat tautan untuk tiap orang yang masih berutang (`bpPerluBuat`, bertahap) dan
  menyegarkan ringkasan; tablet menyegarkan ringkasan yang sudah ada dan membuat tautan saat mencetak bukti (`bpSusunSegar`). Ringkasan + riwayat (maks 12) +
  nomor WA toko; halaman `bon.html` punya tombol WhatsApp. Struk BON bernama → QR halaman cek bon + kunci nota (`bpQr`, ≤ 106 huruf); selain itu QR WhatsApp.
  Scan QR itu di tablet: berkunci nota → nota + lembar bayar notanya; tanpa kunci → lembar bayar orangnya (`tkUraiPindai` jenis `bon`).
- **Rules v31 (satu-satunya ubahan rules):** `bonPublik` — `list` owner + Penjaga laci & karyawan; `create`/`update` staf lewat `stafCekBon` (bentuk dibatasi,
  TANPA atribusi penulis karena dokumen dibaca tanpa login, `kunci` tidak boleh berganti); `delete` tetap owner. Cermin: `akses.js` (`BACA_STAF`,
  `BUAT_STAF`, `UBAH_STAF`, `cekBonSah`). **v31 TERBIT 16 Des 2026 ± 09.27 WIB, SEBELUM kode ini tayang** (Playground ★CB1 ★CB2 ★CB9 ★CB12 cocok; ★CB7 = emulator CI karena Playground tak punya "list") — tanpa itu
  tablet memasang pita "koleksi ditolak server: bonPublik" (penjualan tidak terganggu). Catatan uji: `docs/uji-rules-v31.md`.
- **Terima bayar bon dari Jual.** Tombol "Terima bayar bon" (cari nama → lembar bayar) dan tautan "terima bayar bon" di baris bon pembeli.
- **Bon lama dibayar SEKALIAN dengan nota** (`bon-logika.js bnSekalian` / `susunBayarSekalian`, kotak di lembar Bayar): pembeli bernama yang masih punya bon →
  nota lama yang diketuk ikut dibayar; belanja + bon lama = satu angka TERIMA, satu struk. Catatannya = bayar bon biasa ber-`untukNota` + `bersamaNota`
  (trxId nota barunya), ikut SATU kiriman dengan nota (batas dokumen nota akun bukan-owner dikurangi satu). Mesin nota tidak disentuh: uang yang diteruskan
  ke nota = uang diterima − bon lama (kembaliannya sama); struk (`struk-logika.js stBonLama`) mencetak "Bayar bon lama", TERIMA, uang diterima seluruhnya,
  sisa bon. Nota baru BON → TERIMA = bon lama saja (tunai). Uang diterima kurang dari belanja + bon lama DITOLAK (tidak diam-diam jadi bon baru).
  Tidak ditawarkan di nota tukar & rinci karcis. Nota dibatalkan → pembayaran bon lamanya TETAP (kabar menyebutnya; hapus di Pelanggan › Bon bila perlu).
  Penjaga kiriman: catatan ber-`bersamaNota` di kiriman nota = tindakan terima bon.
- **Kurang bayar receh** (`aturPelanggan().bonRecehBatas`, bawaan Rp20.000, 0 = mati; Pelanggan › Atur): nota yang sisanya ≤ batas TERPILIH SENDIRI di kotak
  bon lama sampai kasir melepasnya.
- **Tidak dikerjakan (keputusan owner):** kasir darurat HP tidak diberi kotak bon lama; pembayaran lama tidak ditulis ulang.
- **Uji kertas owner 17 Des 2026:** bukti bayar & sisa bon keluar TANPA logo dan "Scan QR di bawah" TANPA QR. Sebabnya: baris bukti tanpa `jenis` →
  `gambarPolos`, yang tidak punya logo toko dan menitipkan QR ke perintah QR printer (`GS ( k`) — perintah itu tidak keluar di printer toko untuk tautan
  cek bon (sebabnya di printer belum terbukti). Kini `gambarPolos` menggambar logo toko (`logoToko`, setelan struk "logo toko") dan QR-nya sendiri di
  tengah di bawah baris terakhir (`qrDiGambar` → perintah QR printer dibuang), sama dengan QR nota sejak 20 Nov; dialog cetak memakai gambar yang sama.
  Terbukti di Mac: QR di gambar 80 & 58 mm dibaca BarcodeDetector = tautannya. **Terbukti di printer toko 17 Des 2026** (owner: struk sisa bon
  berlogo + QR keluar utuh).
- **Disetujui owner 16 Des 2026** (sesudah dijelaskan dengan contoh): nota dibatalkan TIDAK membatalkan bayar bon lamanya; uang kurang dari belanja +
  bon lama DITOLAK (kurangnya tetap di nota lama, bukan bon baru); nota baru BON + bon lama → laci menerima bon lama saja; catatan susulan tidak mencetak
  bukti sendiri; batas mundur karyawan dijaga aplikasi (server menjaga bulan). Pemeriksaan kedua lewat agen DITUNDA owner ke perburuan bug berikutnya.
- Uji: `alat-uji/uji_bayar_bon.py` (+ `--kontrol`), `periksa_rules.py` (v31 + kontrol), `uji_rules_emulator.py` (bagian V31 — emulator sungguhan di runner).

## Penjaga pensiun: empat pola cacat sistem lama diperiksa di `/baru/` (17 Des 2026; cabang `claude/project-thread-7n5o3t`; mesin beku & rules tidak disentuh)

Asal: `docs/README-PROYEK.md` mencatat sejak 3 Okt bahwa empat penjaga yang ikut dihapus bersama `index.html` BELUM diperiksa padanannya di `/baru/`.
Penjaga barunya: `alat-uji/uji_penjaga_pensiun.py` (+ `--kontrol`, CI bagian 3).

- **Gagal tertutup — DITEMUKAN & DITUTUP (daftar periksa Kunci bulan, `kunci-periode-logika.js`).** (a) antrean perangkat yang TIDAK dilaporkan (kolom hilang,
  null, teks, NaN) dulu dibaca 0 = bersih (`Number(p.antrean) || 0`); kini dianggap belum kosong — rincian "antrean tidak dilaporkan", ket menyebut
  jumlahnya. (b) butir ⛔ baru `denyutServer`: daftar perangkat yang masih dari salinan perangkat (`koleksiDariCache('perangkatStatus')`, belum dijawab
  server) menahan kunci — sama dengan penjaga ambil alih tutup buku. Diuji jalan di `uji_kunci_periode.py` (+3 kasus, +3 kontrol). Tidak diubah:
  tombol "sudah tidak dipakai" (`kpMasihAntre`) tetap membaca antrean yang tidak dilaporkan sebagai bersih, supaya perangkat lama tanpa kolom itu tidak
  terkunci selamanya di daftar.
- **Escape setengah — satu sisa dibetulkan.** onclick sebaris sudah mustahil (CSP) dan `h`` ` meng-escape sendiri. Pil Atur struk di `jual.js` masih memakai
  `.replace(/"/g, '&quot;')` saja (nilainya konstanta, jadi tidak bisa disalahgunakan) — kini `esc()`. Bentuk itu kini dilarang di semua berkas terbit kecuali
  di dalam escaper penuh yang meng-escape `&` lebih dulu.
- **Stok minus — sudah setara, tidak diubah.** `hitungNeraca` (mesin beku) tidak menjepit dan membawa `sackMinus` / `bagsMinus` / `adaStokMinus`; dijaga
  `beku2.py --sidik` + `uji_stok_baru.py` (LBH-7). Penjaga pensiun menambah jangkar statis dan memastikan keduanya tetap di CI. Nilai stok di KPI/Menu yang
  menghitung buku minus sebagai 0 = disengaja dan tertulis di kodenya ("tidak ada uang yang tertahan di barang yang tidak ada").
- **Dua arah — fiturnya tidak ada di `/baru/`.** Kartu "ke mana uang / vonis kas" sistem lama tidak dipindah. Penjaga = kawat sandung: kaki
  `jadiStok/jadiPiutang/jadiKasbon` yang muncul lagi tidak boleh dijepit dan wajib membawa kalimat arah sebaliknya.


## Kasir per orang: siapa yang jaga di HP kasir darurat + selisih laci per penjaga (18 Des 2026; cabang `claude/project-thread-t7nwbs`; rules TIDAK berubah)
Owner 18 Des: nota & tutup hari selama ini tercatat "Owner" / "(darurat tanpa nama)", jadi kas lebih/kurang tidak bisa dilacak per kasir. Yang jaga: Owner &
Ben Mohsein, bergantian waktu salat; Mac Owner dipakai merinci karcis kasir darurat. Pilihan owner: **PIN per orang yang sudah ada** (bukan akun Firebase per
kasir) + **nama di nota, hitung laci saat tutup** (gantian waktu salat tanpa hitung laci).
- **HP kasir darurat (kasir-v36)**: chip "Jaga: <nama>" / "Siapa jaga?" di bilah atas. SIMPAN tanpa orang yang jaga → lapisan "Siapa yang jaga?" (nama + PIN),
  karcis yang tertahan tersimpan sesudah PIN benar. PIN diperiksa di HP (PBKDF2-SHA256, garam & putaran = tablet). Diam 5 menit → ditanya lagi; salah 5× →
  nama itu terkunci 5 menit; **Lewati** = karcis "(darurat tanpa nama)" (katup darurat tidak pernah dihalangi). Karcis bernama: `oleh` = `operator` = nama
  (kolom yang sudah diizinkan `kasirBuatJual`, rules v29). Tanpa daftar orang = halaman persis seperti kasir-v35.
- **Daftar orang ke HP** (`data/jaga-kasir.js`): perangkat owner menerbitkan `ringkasanKasir/jaga` {id, diperbaruiPada, orang: [{id, nama, garam, acak,
  iterasi}]} dari `aturanToko/peran.operator` (aktif & ber-PIN saja) — dokumen turunan kedua di blok `ringkasanKasir/{id}` (owner tulis, kasir@ baca), lewat
  gerbang terbit katalog kasir, hanya bila isinya berbeda. Orang diatur seperti biasa di Menu › Toko ini › Peran & persetujuan › Orang di tablet.
- **Rincian di Mac** membawa `operator` karcisnya (sudah sejak dulu) → penjual tetap terbaca walau yang merinci owner.
- **Tutup hari** (Uang › Tutup hari, perangkat owner): "Yang menghitung laci" (orang aktif + Owner) wajib dipilih bila daftar orang ada → `tutupHari.dihitungOleh`.
  Hitungan dari tablet sudah bernama (`dariTablet.oleh`), tidak ditanya.
- **Kartu Selisih laci › Per penjaga** (`laci-logika.js` `lhPenjaga`, `lhPerPenjaga`): penjaga = operator → oleh (rincian/sisa karcis lama tanpa operator =
  "(tanpa nama)", bukan Owner). Malam yang hanya dicatat satu orang = selisihnya miliknya; malam bergantian disebut bersama + nota tiap orang (laci dihitung
  sekali — petunjuk, bukan bukti). Catatan sebelum 18 Des tidak bernama.
- Belum: hitung serah terima di HP kasir darurat untuk ganti giliran panjang (kasir@ tidak boleh menulis `persetujuan` — perlu rules baru). Serah terima di
  tablet (28 Nov) tetap wajib tiap ganti orang di tablet.
- Uji: `alat-uji/uji_jaga_kasir.py` (node + statis, kontrol 15/15) di CI.

## Cadangan otomatis ke folder owner (keputusan owner 18 Des 2026; cabang `fitur/cadangan-otomatis`; mesin beku, rules, `kasir*.html` & `functions/` tidak disentuh)
Owner 18 Des: cadangan punya DUA jalan. **Manual** = tombol Unduh (Menu › Toko ini › Cadangan & simpanan) — perilakunya tidak berubah. **Otomatis** = aplikasi
owner (`/baru/`) di **Chrome di Mac mini** menulis berkas yang sama sendiri ke folder pilihan owner (`_privat/`), tanpa ketukan. Pemakainya tugas terjadwal
"Laporan Senin M.IQBAL" (Senin 06.11 WIB): membaca `_privat/backup-batch-miqbal-*.json` terbaru lalu `alat-audit/audit.py`; berkas > 2 hari = laporan berhenti.
- **Keputusan rancangan:** DITOLAK fungsi server → Google Drive (akun layanan tanpa kuota My Drive akun Gmail; OAuth = token rahasia, melanggar pola
  `functions/pasang.sh`). DITUNDA fungsi server yang menyusun berkas sendiri ke Cloud Storage (bentuk bisa melenceng dari unduhan manual). DIPILIH: File System
  Access API (`showDirectoryPicker({ mode: 'readwrite' })`, handle di IndexedDB perangkat itu, izin **"Izinkan setiap kunjungan"** Chrome 122+). Safari / iPhone /
  tablet tidak punya API itu → otomatis tidak jalan di sana, dan layar mengatakannya.
- **Jawaban owner 18 Des:** Chrome di Mac mini, tab **kadang ditutup** (jadwal yang terlewat MENYUSUL saat `/baru/` dibuka lagi) · **tiap hari 23.00** ·
  **simpan 14** berkas otomatis terakhir (±20 MB per berkas).
- **Satu jalur isi berkas:** `arsip-audit-panel.js` `aaIsiCadangan(kini, opsi, akun, jenis)` = `ssBerkasCadangan` + log 30 hari (`aaSertakanLog`) →
  `JSON.stringify(isi, null, 2)`. Tombol Unduh dan penjalan otomatis sama-sama memakainya → isi berkas otomatis == manual (teks persis); beda hanya nama.
- **Logika** (`sistem-logika.js`, tanpa DOM): setelan `aturanToko/cadangan` {`otomatis` (bawaan MATI), `jamOtomatis` '23:00', `simpanOtomatis` 14} ·
  `ssPerluCadanganOtomatis` (patokan = jadwal terakhir yang lewat; sudah ada cadangan otomatis BERHASIL dari perangkat ini sejak itu → tidak; catatan perangkat
  lain & manual tidak menutup jadwal — foldernya beda) · `ssNamaCadanganOtomatis` → `backup-batch-miqbal-YYYY-MM-DD-HHMM-otomatis.json` (+`-BELUM-TERPERIKSA`
  seperti manual; awalan WAJIB tetap) · `ssBuangOtomatis` (HANYA pola `-otomatis.json`, urut tanggal-jam, sisakan N; berkas manual / tutup buku / lain tidak
  pernah) · `susunCatatCadangan(…, jenis, gagal)` (catatan `cadanganCatatan` jenis `'otomatis'`; gagal = `ok: false` + `alasan`).
- **Penjalan** `baru/js/layar/cadangan-otomatis.js` (dipasang `app.js`): hanya owner + peramban ber-API + data `firestore` lengkap + saklar nyala + folder
  dipilih di perangkat ini. Periksa 30 dtk / 2 / 5 menit sesudah buka, tiap ±15 menit, dan saat tab terlihat lagi. Tulis lewat `createWritable`, hapus
  yang lama, catat. **Izin hilang** = catatan `ok: false` (sekali per jadwal) + pengingat lonceng owner "Izin folder cadangan perlu diperbarui — ketuk"
  (`ssSumberPengingat` id `cadOto|tanggal`, jenis cadangan; Buka → Cadangan & simpanan). `requestPermission` HANYA dari ketukan owner (Pilih folder /
  Perbarui izin). Tulis ditolak peramban = catatan gagal + pengingat "Cadangan otomatis gagal".
- **Layar** Cadangan & simpanan: kartu "Cadangan otomatis" (folder & izin perangkat ini, saklar, jam 21/22/23.00, simpan 7/14/30, terakhir berhasil, kabar
  penjalan, "tulis cadangan otomatis sekarang"). Kalender 14 hari & pengingat cadangan (SS5) menghitung cadangan otomatis (gagal = titik gagal + alasan).
- **Biaya baca:** sama dengan sekali ketuk Unduh per hari (log 30 hari dibaca dari server, ± 5.700 dokumen; Blaze — di bawah Rp100/hari).
- **Langkah owner sesudah digabung:** (1) Mac mini, Chrome, `/baru/` → Cadangan & simpanan → **Pilih folder** → `_privat/` → izinkan menulis (bila Chrome
  menawarkan **"Izinkan setiap kunjungan"**, pilih itu; kalau sesudah buka-ulang izinnya hilang, lonceng berbunyi → **Perbarui izin**). (2) Saklar **nyala** →
  satu berkas `-otomatis.json` muncul di `_privat/` dan titik emas di kalender 14 hari. (3) "Laporan Senin" tidak diubah (pola nama sama). (4) Pengingat Google
  Calendar "Unduh cadangan toko (manual)" boleh tetap sebagai jalan kedua atau dihapus — keputusan owner.
- Uji: `alat-uji/uji_cadangan_otomatis.py` (kotak pasir jsc + folder palsu + audit.py manual vs otomatis + statis; asap data toko bila ada `_privat/backup-batch-*`;
  `--kontrol` 24 kerusakan). Peramban: tidak ada uji Chrome baru (izin folder tidak bisa diberikan headless).

## Peran bernama jabatan: `ben` → `penjagaLaci` (keputusan owner 18 Des 2026; cabang `perbaikan/peran-jabatan`; RULES v32, fase 1 dari 3)

Menuntaskan UTANG 24 Sep (kepala `firestore.rules` & `akses.js`): id peran Penjaga laci memakai nama orang. Id baru `penjagaLaci`; nama tampil "Penjaga laci"
tetap; `karyawan` TIDAK diganti (nama golongan). Tidak ada hak yang bertambah atau berkurang.

- **Rules v32** (`docs/uji-rules-v32.md`): satu fungsi `peranTermasuk(p, daftar)` = `p in daftar || (p == 'penjagaLaci' && 'ben' in daftar)`, dipakai di
  `aktifDengan`, `hakDari`, `bacaUangDari`, absen jaga, jual Kredit, `aksesAkun`. Daftar peran di rules TETAP ber-`'ben'` sampai v33 — alias di SATU tempat.
  Bukti: `periksa_rules.py` menilai ulang 582 kasus model v7–v31 dengan akun ber-id `penjagaLaci` (kembaran) → hasil sama persis dengan `ben`; emulator mengulang
  kembaran yang sama di runner. Owner menerbitkan v32 SEBELUM PR digabung.
- **Satu penerjemah** `akses.js` `peranKanon(p)` (`PERAN_LAMA = { ben: 'penjagaLaci' }`) di setiap titik baca peran: `keadaanAkun`, `periksaKiriman`,
  `pendengarPeran`, `tombolTindakan`, kisi SS2 (`ssPeran`, `ssHakServer`, `susunPutarHak`), hak tablet, operator tablet (`tbDaftar`, `tbEfektif`), jatah nego,
  buku pegangan, papan persetujuan (riwayat `persetujuan.peran`), absen jaga. `peranDokKanon(d)` membaca `aturanToko/peran` lama (`hak.ben`, `hakTablet.ben`,
  `jatahBen` → `jatahPenjagaLaci`, `bawahModal`, `operator.*.peran`); simpan Peran berikutnya menulis bentuk baru. Semua daftar & bawaan memakai id jabatan;
  `periksa_rules.py` menolak `'ben'` di kode `baru/js` (di luar komentar & penerjemah). Nama konstanta lama (`BACA_BEN`, `DOK_BEN*`) sengaja tidak diganti.
- **Pemeriksa cermin lama** (v7–v31) membaca `akses.js` lewat `akses_lama()` (`'penjagaLaci'` → `'ben'`) — kosakata rules ≤ v31; di v32 daftar ber-`'ben'` = jabatan.
- **Fungsi server** `kabarPatuh`: `where('peran', 'in', ['ben', 'penjagaLaci'])` — owner memasang lewat `functions/pasang.sh` di Cloud Shell.
- **Fase 2 (owner, malam sesudah tutup — BUKAN 18 Des 2026):** unduh cadangan manual → Menu › Toko ini › Peran & persetujuan › kartu **Rapikan nama peran**
  (tampil selama data hidup masih ber-id lama; dua ketukan; `susunRapikanPeran`). Menulis ulang `aksesAkun.peran` + `aturanToko/peran` (bentuk kanon, satu
  baris jejak, riwayat setelan otomatis). Riwayat `jagaLog` / `persetujuan` & cadangan TIDAK ditulis ulang. Idempoten. Lalu masuk ulang di tablet dan cek
  jual tunai, jual bon, hitung laci, foto nota, pengingat tablet, buku pegangan, absen jaga.
- **Nama akun tablet** (owner 18 Des: bukan "Tablet toko"): kartu Akun terdaftar › **ganti nama** (dua ketukan, `susunNamaAkun`; usulan bawaan untuk akun
  Penjaga laci = `SS_NAMA_AKUN_TABLET` **"POS + Kasir"** → layar masuk "AKUN TABLET · POS + KASIR"; POS di depan supaya tidak tertukar dengan akun kasir@).
  Rules tidak berubah (kolom `nama` tidak dibatasi). Nama orang "Ben Mohsein" di gaji & pengaturan operator tidak disentuh (itu orang, bukan jabatan).
- **Fase 3 (rules v33, beberapa hari sesudah fase 2 stabil):** daftar peran rules jadi ber-`'penjagaLaci'`, `peranTermasuk` dicabut, baris UTANG dihapus.
  Penerjemah tetap (riwayat & cadangan lama).

## Retur sesudah tutup buku & tukar tanpa nota (owner 3 Jan 2027: "laba kotor tidak masuk akal", "coba cek alurnya"; mesin beku & rules tidak disentuh)
- **Kenapa:** tiga putus beruntun membuat satu tukar menggelembungkan laba kotor sebesar modal karung yang kembali. (1) Sesudah tutup buku, daftar Retur hanya memuat
  nota tahun berjalan, jadi barang yang dibeli Desember terpaksa lewat "ketik tangan". (2) Tukar ketik tangan tersimpan SEBELUM penggantinya ada dan tidak diikat ke
  keranjang; penggantinya lupa dicatat = tidak ada peringatan (`tkApakahYatim` hanya memeriksa tukar bermodel). (3) Arah uang hanya lewat tanda minus yang
  disebut di teks abu-abu kolomnya.
- **Nota arsip** (`retur-logika.js` `arsipRetur` / `muatArsipRetur` / `notaRetur` / `daftarNotaArsip`): tombol "Beli sebelum tutup buku? Buka nota …" membuka nota
  tahun yang ditutup SEMINGGU per ketukan, sampai batas 60 hari (`RT_HARI`). Hanya owner (rules `arsipTahun` = owner); staf melihat "returnya lewat owner". Butuh
  internet; tanpa internet = kabar, tombolnya tetap ada. Nota arsip TIDAK pernah dimasukkan ke catatan hidup: dihitung di `denganCacheGanti` (toko.js, menukar isi
  koleksi selama satu hitungan lalu mengembalikannya), jadi laba, kas, stok, dan bon tahun berjalan tidak bergeser. Retur yang dicatat sebelum tutup buku ikut
  mengurangi sisa nota; retur barunya tetap satu dokumen `retur` hari ini dengan `notaAsalId` + `notaAsalTanggal`.
- **Bacaan server** (`bacaArsipPotong`, firebase.js): rentang id dokumen `tahun|koleksi|<jam catat>` — tanpa indeks baru, hanya sebanyak nota minggu itu. Potongan pertama
  tanpa batas atas supaya catatan susulan yang ditulis sesudah tengah malam 31 Des ikut. Yang sudah dibaca tidak dibaca lagi selama aplikasi terbuka.
- **Tukar tanpa nota** kini sama dengan tukar bernota (`tukarModel: 'kreditBarangGabung'`): yang diketik = **harga yang dulu dibayar pembeli**, barangnya diikat ke
  keranjang, dan "pembeli menambah / toko mengembalikan" dihitung aplikasi. Belum ada yang tertulis sebelum penggantinya dicatat; retur + penjualan lahir dalam satu
  kiriman; batal nota menarik dua-duanya. Kolom selisih bertanda (`rtSelisih`) dan pil "pengganti retur" di keranjang tidak ditawarkan lagi; dokumen lama
  (`selisihHargaTukar` bertanda, `penggantiRetur`) tetap dibaca mesin seperti semula.
- **Catatan lama tidak diubah** oleh perubahan ini.
- **Uji:** `uji_retur_tahun_lalu.py` (+ kontrol), `uji_jual_baru.py` bagian T, `uji_safari_webkit.py` no. 8; kueri arsipnya di server Firestore sungguhan (emulator): `uji_rules_emulator.py` bagian D.

## Retur dari tablet Penjaga laci (keputusan owner 19 Des 2026: hak retur dibuka untuk Penjaga laci; cabang `fitur/retur-penjaga-laci`; RULES v33)
- **Cakupan yang diputus owner:** Penjaga laci boleh mencatat retur yang **menunjuk nota** — uang kembali (`refund`), nota bon memotong bonnya (`potongBon`,
  mutasi `piutangMutasi` tipe `retur`), dan tukar barang (`tukar`, retur lahir bersama nota penggantinya) — serta memasukkan barang retur yang rusak / diragukan ke
  **karantina** (bentuk asal retur, `statusTindakan: 'belum_diputuskan'`). Retur **tanpa nota** (nominal uang kembali diketik tangan), tanda "pengganti sudah tercatat"
  (tukar yatim, update retur) dan keputusan karantina tetap owner. Karyawan tidak mendapat hak retur.
- **Rules v33** (`firestore.rules`, pembanding `firestore.rules.v32`): tiga fungsi baru `stafBuatRetur`, `stafKarantinaRetur`, `stafReturBon` (tepat sesudah
  `stafBuatJual`) dan tiga sambungan create (retur, karantina — `allow write` dipecah, update & delete owner —, piutangMutasi). `returId` diterima angka > 0
  (id retur aplikasi = `Date.now() + Math.random()`) atau teks terisi. Uji server: `docs/uji-rules-v33.md` (5 kasus Wajib owner memakai UID tablet asli).
  Fase 3 peran bernama jabatan (membuang `'ben'`) pindah ke v34, lalu ke v35 (v34 dipakai batas penjaga).
- **Aplikasi:** `akses.js` — `BUAT_STAF.retur/karantina = ['penjagaLaci']`, `SERVER_BUKA.retur`, `returStafSah` / `returBonSah` (cermin rules), tindakan `retur`
  di `tindakanKiriman` (mutasi tipe `retur` bukan terima bon). `sistem-logika.js` — kisi SS2 baris **Retur barang dari nota** (bawaan Penjaga laci `sendiri`,
  karyawan `tidak`; owner bisa memutarnya di Menu › Toko ini › Peran & persetujuan). `jual.js` — ketuk nota di jalur Retur / Riwayat lewat `tombolAkun(akun,
  'retur')`; "Tidak ada notanya? Retur ketik tangan" di perangkat bukan-owner hanya mengabari "Retur tanpa nota dicatat owner".
- **Urutan terbit:** Playground & Publish v33 DULU, baru kode digabung. Kode tayang lebih dulu = retur dari tablet ditolak server "Perlu persetujuan owner"
  seperti sebelumnya dan kirimannya tertahan di Antrean kirim — bukan kerusakan penjualan.
- **Uji:** `periksa_rules.py` (model 27 kasus ★RT, beda v32 = 6 kasus, semua kasus lama v7–v32 sama hasilnya; kontrol sabotase v33), `uji_akses_baru.py` (retur
  nota bon, retur tunai + karantina, kisi diputar owner, tanpa nota, karyawan), `uji_rules_emulator.py` bagian V33 (runner), `uji_dokumen_sisa.py` (sidik v33 di
  prosedur pulih darurat). Tutorial tablet Penjaga laci (kartu 13 di `_privat/`) diganti sesudah v33 terbit.

## Batas penjaga & batas utang orang baru (keputusan owner 23 Des 2026; cabang `fitur/batas-ben`; RULES v34)
- **Keputusan owner:** "Ya, pakai batas … orang baru harus diisi namanya, dan ada batasan. Biar gua yang setel. dan gua diberi tahu kalo melewati batas." Semua angka
  milik owner; kosong / 0 = **selalu tanya owner** (cara lama). Aplikasi tidak pernah mengisi angkanya.
- **Setelan** (Menu › Toko ini › Peran & persetujuan › tab Persetujuan › kartu **Batas penjaga**): `aturanToko/peran.batasStaf = { sekali, sehari, kasbon, batalMenit }`
  (`sistem-logika.js` `SS_BATAS_STAF`, `ssBatasStaf`, `susunBatasStaf`) dan batas utang orang baru di setelan pelanggan `batasOrangBaru` (`faktur-logika.js` `fkBatasBaru`).
- **Uang laci & kasbon** (`titipan-logika.js` `tpSusunLangsung`): dalam batas → persetujuan `disetujui` + `dalamBatas: true` dan dokumen uangnya di SATU kiriman, nominal
  sama; tidak masuk daftar tunggu. Uang laci (belanja toko + untuk karyawan) dibatasi sekali ambil dan sehari; kasbon dibatasi per orang sehari. Lewat batas → tablet
  memilih "ambil sisanya" atau "tanya owner" (`tungguIzin: true`): uangnya BELUM diambil, bertanggal saat owner menyetujui, dan notifikasi HP owner berjudul LEWAT BATAS.
  Bayar bon pemasok dan upah bongkar selalu lewat owner.
- **Batal nota** (`batal-nota-logika.js` `bnStaf`, `bnStafSusun`, `bnSusunMinta`): Penjaga laci membatalkan sendiri hanya nota tunai / QRIS buatan tablet itu, dalam
  `batalMenit`, laci belum dihitung / diserahkan sesudahnya, dan muat satu kiriman; owner dikabari di kiriman yang sama (`kabarToko` jenis `batalNota`). Selain itu
  persetujuan `batalNota`; owner menyetujui = nota batal di kiriman yang sama (`ssPasangBatalNota`).
- **Siapa menagih apa:** server (rules v34) menagih batas sekali ambil, batas kasbon sekali catat, pemilik nota, cara bayar, dan umur nota ≤ 24 jam. Jumlah **sehari**, jumlah
  kasbon per orang, dan menit batal ditagih penjaga kiriman aplikasi (`akses.js`), karena rules tidak bisa menjumlah dokumen.
- **Urutan terbit:** Playground & Publish v34 DULU, baru kode digabung. Fungsi notifikasi (`functions/pesan.js`) dipasang owner lewat `functions/pasang.sh`; sebelum
  dipasang, yang lewat batas tetap berbunyi dengan judul lama "Titipan uang keluar".
- **Uji:** `uji_batas_penjaga.py` (jalur kirim asli + model rules; `--kontrol`), `periksa_rules.py` ★BT1–41, `uji_rules_emulator.py` bagian V34 (runner),
  `uji_faktur.py` & `uji_bon_eceran.py` (batas orang baru).

## Meja uang & Gudang bergambar (owner 25 Des 2026: "layar bergambar tidak didesain penuh, hanya layar jualan saja"; cabang `fitur/layar-toko-penuh`)
- **Isi:** Gudang = isi wadah (satu ketukan karung = satu serok), barang datang, bongkar karung. Meja uang = bayar utang, ambil uang laci, nota tadi, balikin / tukar beras,
  kabari owner, tutup toko, dan Kerjaan lain (pintu ke tampilan lama). Saklarnya sama dengan layar Jualan.
- **Tidak ada mesin catat baru:** `toko-kerja.js` memanggil `susunTakarWadah`, `mtSusunSimpan`, `susunSimpanAdukan`, `susunBayarBon`, `tpSusunLangsung` / `tpSusunMinta`, `susunRetur`,
  `wbSusunCek`, `hlSusunKirim`, `tpSusunPesan`. Satu jalan menulis (`kirim`): gagal = halaman merah dan drafnya tetap ada. Draf = `tj.k`, tidak disimpan ke perangkat.
- **Pertanyaan mesin** (`perluYakin`) jadi halaman "Sudah benar?" dengan dua tombol; suruhan "ketuk sekali lagi" dibuang dari kalimatnya (`tkjTanpaKetuk`).
- **Isi wadah:** berhenti di wadah penuh dan di karung habis (karung baru tidak pernah terbuka sendiri: dipilih lewat "Ambil karung lain"). Wadah yang belum ditandai owner
  tidak bisa diisi dari tablet (menandai isi = hak owner) → tombol Kabari owner.
- **Barang datang:** harga per kilo ditulis dari nota (keputusan 22 Nov). Mulai Rp100.000 ditanya "harga sekarung?" lalu dibagi sendiri; beda ≥ 15 % dari harga terakhir ditanya TANPA menyebut
  harga lamanya (rupiah beli ditutup untuk tablet). Sesudah tercatat diajak memotret nota (panel foto yang sama).
- **Bongkar karung:** beras yang belum dibungkus lebih dari batas susut (15 %) tidak dianggap hilang: dibungkus lagi atau kembali ke karungnya.
- **Bayar utang:** yang dicatat paling banyak utangnya, selebihnya kembalian; bukti & halaman cek bon lewat layar Pelanggan (`buktiDariToko`).
- **Tukar beras** sekarang diselesaikan di layar Jualan (dulu pindah ke tampilan lama): satu nota, beras yang lebih murah = uang dikasih ke pembeli.
- **Tutup toko:** hitung buta tetap; cek wadah = gambar isi menurut catatan, yang beda diketuk (dicatat "lupa isi ulang"), sisanya "sesuai".
- **Uji:** `uji_toko_kerja.py` (layar asli diketuk di jsc, gerbang hak asli, tiap kiriman lewat penjaga kiriman; `--kontrol` 43 kerusakan).
- **Dibetulkan waktu periksa ulang (25 Des):** karung baru merek yang karungnya masih terbuka di wadah itu tidak ditawarkan (bukunya satu, serokannya terhitung dari karung lama);
  isian setengah jalan ikut ditanya waktu ganti orang (`adaIsi`) dan tidak hilang karena barcode ter-scan; jawaban owner (uang laci, batal nota) punya tanda di kepala Jualan &
  Meja uang, sekali dibuka diingat perangkat; kuli / pemasok yang sudah dicatat hari itu ditanya sebelum dicatat lagi; permintaan hitung ulang owner terbaca di Tutup toko.

## Evaluasi usaha — Laporan › Evaluasi (owner 2 Jan 2027; cabang `fitur/evaluasi-usaha`)
- **Dari mana:** catatan owner "Pelaku Usaha Harus Paham Ini" (video MALAKA, Ferry Irwandi). Keputusan owner: akun owner = kantor belakang, evaluasi hanya di akun owner;
  tiga angka + produk + tim + rencana B semuanya dibangun; irama tahunan + per kuartal (tinjauan bulanan di Pondasi tetap jalan).
- **Modul:** `evaluasi-logika.js` (awalan `ev`, tanpa DOM) + `evaluasi-panel.js`. Tidak ada rumus uang baru: margin = `klMarginBulan`, modal bersih = `kwKekayaan`,
  kas = `lpArusRentang`, posisi = `neracaPada`. Fungsi sumber yang dipecah supaya dipakai bersama: `pjPotonganBaris` (pajak), `kasbonOwnerKas` (uang),
  `pdOrangRentang` (pondasi, juga dipakai Organisasi 30 hari), `lpPembeliMerek` (laporan).
- **Hasil atas modal (ROE):** modal bersih nol / minus = "belum bisa" + kurangnya berapa + kapan jadi plus dari laba yang tinggal di toko. Tidak pernah persen palsu.
- **Uang bebas (free cash flow):** kas bersih tanpa uang owner (setor modal, pinjaman, ambil pribadi, tarik modal, kasbon owner, bayar utang owner). Selalu tampil bersama asalnya:
  laba · penyusutan · beli aset · stok · bon pemasok · piutang · kasbon pegawai · beda waktu bayar biaya · lebih/kurang laci · belum terjelaskan (menutup sampai rupiah).
  Diperingatkan bila stok yang menipis + bon yang bertambah lebih besar dari labanya. Periode yang memuat hari pertama sistem dirinci mulai bulan berikutnya, dan itu disebut.
- **Produk:** beli lagi = nama yang sama di dua HARI berbeda; hanya dari pembeli bernama, cakupannya disebut. **Tim:** angka per orang + catatan owner; janji periode lalu ditagih.
- **Rencana B:** tujuan, syarat berhenti, tiga batas (bawaan mati, angkanya milik owner). Kena batas = disebut di layar & Pengingat; tidak ada yang dihentikan otomatis.
- **Simpanan:** `aturanToko/evaluasi` (daftar + angka yang dibekukan saat pertama disimpan) dan `aturanToko/evaluasiRencana` — dua dokumen, yang satu tidak menimpa yang lain.
  Tanpa rules baru: staf membaca aturanToko per id, dua id ini TIDAK boleh masuk daftar itu (dijaga uji). Periode yang masih berjalan tidak bisa disimpan.
- **Sebelum tutup buku:** nota, kasbon, dan tutup hari ikut diarsip, jadi uang bebas, produk, dan tim tahun itu tidak bisa dihitung lagi. Tulis evaluasi tahunnya dulu.
- **Pengingat** jenis `evaluasi` (khusus owner, lewat `lokal.peringatan`): 14 hari pertama sesudah kuartal berakhir; Januari menagih tahunnya saja.
- **Uji:** `uji_evaluasi.py` (kotak pasir hitungan tangan + statis + `--kontrol` + asap cadangan toko).

## Susunan rapi di Jual & tablet (owner 25 Des 2026: "ada susunan yang kurang rapi dalam tata letak", 5 tangkapan layar)
- **Tablet › Karung & Bungkusan yang mana:** satu halaman berjajar ukuran kecil → besar lalu murah → mahal (`tjJajar`). Yang paling laku tetap menentukan isi halaman pertama.
  Tombolnya "Yang lain" di semua halaman; kartu halaman berikutnya seukuran halaman pertama.
- **Tablet › Bungkusan = merek dulu, lalu ukuran** (owner: "ketika dia klik Putri Agri disitu ada pilihan 5/10/20 kg"): `tjMerek` satu petak per merek yang ada stoknya, termurah per kilo dulu
  seperti Jual › Kemasan. Halaman `ukuran` menyebut juga ukuran yang habis; merek berukuran satu langsung ke jumlah.
- **Tablet › pilihan jenis beras** (owner: "samakan dengan sistem yang tidak bergambar"): baris Semua jenis / IR64 / … di Karung, Bungkusan, dan daftar karung & bungkus di Gudang
  (`tjSaring`, urutan `jbUrutJenis` sama dengan Jual & Stok). Tidak tampil kalau daftarnya di bawah lima atau jenisnya cuma satu. "Belum diisi jenisnya" tampil "Lain-lain".
- **Bongkar karung › karung terbuka:** buku "Karung belakang <wadah> · <merek>" tampil sebagai karung terbuka bernama mereknya (`tkjNamaBuku`; dulu nama bukunya tampil mentah dan tumpah),
  jenisnya ikut merek itu, pilihannya Semuanya / Ditimbang karena isinya tidak genap sekarung. Warna label karung terbuka = karung tertutup merek yang sama.
- **Disaring jadi satu-dua barang:** petaknya tetap seukuran semula (kisi dihitung dari daftar sebelum disaring). Mundur dari "Berapa …?" selalu ke rak barang itu sendiri.
- **Jual lama:** yang habis dijajarkan paling belakang (`habisDiBelakang`: Kemasan, Karung, Literan, Repack, Wadah; Sering tidak). Urutannya
  dibekukan selama keranjang berisi (`adaUrut`): barang terakhir yang baru diketuk tidak pindah tempat, ketukan berikutnya tidak mendarat di barang lain. Termurah dulu tetap berlaku untuk yang ada.
  Nama barang memakai lebar penuh kartu dan gambar di pojok kanan bawah, jadi harga satu baris sejajar. "/karung" dibuang di rak Karung (judulnya sudah "Karung 50 kg");
  "13.5 karung" tampil "13,5 karung" (hanya tampilan, `sisaTeks` mesin tetap).
- **Literan:** saringan jenis langsung di bawah tab seperti rak lain; Cek wadah di bawahnya, bentuknya sama dengan tombol saringan.
- **Uji:** `uji_toko_jualan.py` A9–A12, E1–E9, G1 + dua pemeriksaan pasang + empat belas kerusakan; `uji_toko_kerja.py` M2b–M2e, BT1–BT6 + lima kerusakan.

## Layar Jualan tablet bergambar (owner 23–24 Des 2026: "layar = toko"; cabang `fitur/layar-jualan-tablet`)
- **Kenapa:** tampilan tablet lama terlalu rumit untuk orang yang jaga. Layar ini satu pertanyaan per halaman, tombol besar bergambar, dan harus bisa diselesaikan
  sendiri waktu owner tidak di toko: setiap halaman punya jalan yang bisa ditempuh yang jaga; "tanya owner" = kabar, bukan panggilan.
- **Menyalakan:** Menu › Toko ini › Peran & persetujuan › tab Orang di tablet › **Layar Jualan bergambar** (`aturanToko/peran.layarToko`, bawaan **mati**). Hanya untuk akun aktif
  bukan-owner di layar mendatar (lebar ≥ 900, tinggi PERANGKAT ≥ 540 supaya papan ketik Android tidak mengganti layar); layar lain dan akun owner tetap memakai tampilan Jual lama.
- **Pembungkus, bukan mesin kedua:** `toko-jualan.js` memanggil `masukkan`, `hitungTagihan`, `terapkanNego`, `gantiPelanggan`, `parkir`, `catatNota`, `mintaKredit`, `bnYa`
  milik layar Jual. Keadaannya satu kunci `tj` di keadaan Jual, jadi belanjaan sama di dua tampilan. Meja uang & Gudang punya halaman
  sendiri sejak 25 Des (bagian berikutnya); yang belum (pesanan, antar, printer, tugas harian) lewat Meja uang › Kerjaan lain. Di semua layar lain ada tombol besar
  "← Kembali jualan" (`#pulangToko`), tampil hanya saat saklarnya nyala.
- **Nama pembeli** (tombol di halaman uang): untuk nota tunai / QRIS, supaya harga pelanggan, cap, dan riwayat belanjanya ikut. Boleh dilewati.
- **Isi toko** (`tjSusun`): delapan kotak depan = urutan Atur wadah owner; tiga karung terbuka = literan tanpa wadah yang paling laku; karung & bungkusan = yang ada stoknya,
  urut laku 14 hari. Kotak habis tetap tampil bertulisan HABIS dan mengarah ke Isi wadah.
- **Minta murah** (`tjMurah`, `tjBagiPotongan`): pilihan potongan hanya yang muat di jatah nego yang jaga; dicatat sebagai nego `jatah` dengan harga baris pas. Modal dan batas
  tidak pernah ditulis di layar. Menambah barang mengembalikan harga ke katalog.
- **Ngutang** (`putusBon`): satu pertanyaan dengan mesin nota. Dalam batas → langsung tercatat; lewat batas → sebut uang yang harus ditambah, atau tanya owner (belanjaan
  diparkir, pembeli lain dilayani, tanda "Owner sudah jawab" muncul di atas).
- **Salah, batalkan:** aturan Batas penjaga (menit dari owner). Yang dilaporkan = keadaan notanya sesudah ketukan, bukan tombol yang ditekan.
- **Mencoba di komputer:** `?cadangan=…&toko=1&sebagai=penjagaLaci` (dua parameter terakhir hanya berlaku bersama `?cadangan=`, tulisannya simulasi).
- **Ukuran CPad = 1097 × 602 titik CSS** (aturan `max-height: 680px`): SELESAI & "Jumlah lain" harus utuh; yang menyusut lalu digulir hanya daftar barang di struk.
- **Uji:** `uji_toko_jualan.py` (layar asli diketuk di jsc tanpa peramban; `--kontrol`). Blok P membandingkan nota yang sama dari layar ini dan layar lama:
  dokumen yang dikirim harus sama persis selain nomor & jam.
