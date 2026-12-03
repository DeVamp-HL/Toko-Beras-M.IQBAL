// LAYAR JUAL — LOGIKA (tanpa DOM). Keadaan → turunan (rak, tagihan, hari ini, pelanggan) dan
// tindakan (ketuk chip, isi jumlah, keranjang, parkir, bayar). Dijaga alat-uji/uji_jual_baru.py di jsc.
//
// Aturan toko yang dipegang di sini (semua keputusan owner, tanggalnya di memori piagam 13–17 Sep):
//  - harga & sisa dibaca lewat mesin beku yang sama dengan index.html (hargaKarungUtuh, stokMaksJalur, …);
//  - pembulatan ke Rp500 KE ATAS untuk TUNAI dan BON, QRIS persis (17 Sep);
//  - struk yang diparkir MEMEGANG jatah stoknya — "siapa cepat dia dapat" (17 Sep);
//  - uang kurang → sisanya OTOMATIS jadi bon atas nama pembeli, nama wajib (17 Sep);
//  - nego hanya menyentuh harga, lantai Rp500 (NEGO_LANTAI live), tercatat di baris; owner 7 Okt (JS2-C): BATAS NEGO PER ORANG — jatah = % margin barang,
//    di bawah jatah minta owner, di bawah modal hanya yang diizinkan + alasan (nego-logika.js);
//  - PUTARAN 2: nota DICATAT dengan bentuk dokumen yang sama persis dengan simpanKeranjangJual() index.html
//    (potongan dibagi proporsional, pembulatan melekat ke baris terakhir, bayar sebagian = Kredit + pelunasan,
//    kemasan literan dipakai = dokumen stokBahanLiteran id+1); KR1 untuk bon; batalkan = tandai dibatalkan.
//  - PUTARAN 3 (paritas Jual lama): Repacking Dadakan (jenis 'repacking' = kg bebas dari kolam karung, harga per kg
//    katalog, nama jual bebas — bangunTrxJualDariForm 19325); bonus kemasan +1 (bonusUnit: stok & HPP ikut, uang tidak —
//    wzTambahItem 17633); pengganti retur (penggantiRetur + nilaiBarangPengganti, hargaTotal 0, tanpa pembulatan — 19383);
//    Pesanan: dipesan → diantar → JADI NOTA hanya lewat nota (simpanPesanan 16219, tutupPesananDariJual 16272), ikatan ikut diparkir. Data tetap
//    status 'dibayar' (rules & pesananBelumTuntas beku); LAYAR menyebutnya "jadi nota" + keadaan uang notanya (owner 18 Nov: nota bon / bayar di tempat
//    belum tentu uangnya masuk — "lunas" baru kalau uangnya sudah masuk, uangNotaPesanan).
//  - PUTARAN 15 (wadah DIJUAL, keputusan owner 17 Sep): jalur Wadah = kantong kemasan & karung bekas sebagai BARANG (jenis 'wadah', baris nota
//    sendiri, menambah omzet, buku kantong dipotong lewat dokumen `pakai` id+1); di Repack wadahnya dipilih (merek → ukuran), lembarnya bebas,
//    DIJUAL (baris sendiri) atau DITANGGUNG toko (masuk HPP baris repack seperti biayaKemasanLiteran), upah repack per nota melekat ke baris
//    repack (upahRepack, ikut hargaTotal seperti pembulatan). Logikanya di wadah-jual-logika.js; struknya di struk-logika.js.
import { hitungStokKarungPerMerk, hitungStokKemasan, hitungStokBahanLiteran, hitungPiutang, stokMaksJalur, pembulatanTunai } from '../mesin/beku.js';
import { kunciKemasan, kunciPelanggan, bulatKeAtas500, bakuCaraBayar, merkPunyaKarungBerat, hargaKarungUtuh, cariHargaKarungPerKg,
  tentukanKemasanLiteran, jumlahKemasanLiteran, hargaBahanLiteranEfektif, catatanPelangganBerisi, infoKreditPelanggan,
  pesananBelumTuntas, RASIO_KONVERSI, RASIO_DEFAULT, NEGO_LANTAI } from '../mesin/pembantu.js';
import { ambilHargaKemasan, ambilHargaLiteran, ambilPenjualan, ambilPenjualanSemua, ambilPelangganCatatan, ambilPesanan, ambilRetur, ambilWadahLiteran, ambilPenyesuaianStok, ambilProduksiBerlaku, setelKeranjang,
  wzDiKeranjangParkir, sumberData, cacheMentah, versiIsi, ingatPerVersi, ambilSemuaBatch, stokMerekSaja, petaBukuWadah, kunciBukuAdukan, petaUkuran, indukTerpisah, ambilPenyesuaianKemasan, returUangPerHari, kreditLintas, ingatStokKarung, ingatStokKemasan, denganCacheSementara } from '../data/toko.js';
import { hariIniIso, RP, tanggalPendek, pecahLebih } from '../inti/format.js';
import { returAwal, cekDrafTukar, dokumenKarantina, cekSusulan, tolakBatalReturBon, capModalKembali } from './retur-logika.js';
import { tkSetTertaut, caraBayarKunci } from '../mesin/pembantu.js';
// B1 (owner 16 Nov 2026): harga pelanggan usaha
import { htKolomBaris, htTandaiRak, htTingkatOrang, htPapanKhusus, HT_KOLOM_BARIS, htGrosir } from './harga-tingkat-logika.js';
// B2 (owner 17 Nov 2026): faktur bertempo & batas kredit — batas angka owner per pelanggan, minta persetujuan owner, bayar kurang ikut batas
import { fkInfoKredit, fkSumberBatas, fkSetujuUntuk, fkKolomNota, fkRincian, fkStopBon, fkStopBonTeks, fkSyaratBon, fkSyaratBonTeks } from './faktur-logika.js';
// paket P7 (owner 27 Nov 2026, A108): bon dihentikan owner — gerbang KR1 kunciKr1
import { fkHentiBon, fkHentiBonTeks } from './faktur-logika.js';
// B3 (owner 18 Nov 2026): surat jalan & antar — ongkir menempel di satu baris nota (ikut hargaTotal), bayar di tempat = bon sementara bebas batas hari itu
import { ajOngkir, ajAlasanTolak, ajBarisPembawa, ajDokumenSJ, ajNomorBaru, ajBatalUntukNota, ajDrafBaru, ajUntukNota, ajKeadaan, ajJanjiAntar } from './antar-logika.js';
// owner 26 Nov 2026 (karcis ambil nanti, rules v23): catatan titipan ikut kiriman nota
import { abIsiTitip, abSusunTitip } from './ambil-logika.js';
// B4 (owner 18 Nov 2026): pesanan dari katalog, PO pelanggan, uang muka (DP) yang memotong nota pesanannya, jadwal rutin
import { poUangMuka, poBarisSah, poChipCocok, poIsiTeks, poSusunBatal } from './pesanan-logika.js';
// owner 17 Nov (butir 5): berat 1 liter — penentu bersama (modul daun), diekspor ulang untuk layar
import { wdSesudah, kglBaku, kgPerLiter, kgPerLiterBawaan, kglBaca, KG_LITER_MIN, KG_LITER_MAKS } from './kg-liter-logika.js';
export { wdSesudah, kgPerLiter, kgPerLiterBawaan, kglBaca, KG_LITER_MIN, KG_LITER_MAKS };
import { hppKeluar, hppKeluarPerKg, modalRataPerKg, nilaiSelisihKg } from '../mesin/modal-fifo.js';
import { susunRakWadah, bangunBarisWadah, biayaWadahRepack, koleksiWadah, jenisWadah, bebasWadah } from './wadah-jual-logika.js';
// putaran 27: wadah bernama, isi per merek asal
import { wbDariWadah, wbPecahanBaris, wbBagianMerk, wbKomposisi, wbPecah, wbModalPerKg, wbRasio, wbMerkCadangan, wbLiteranLangsung, MEREK_KARUNG_BAWAAN } from './wadah-bernama-logika.js';
// putaran 28: wadah punya stok sendiri
// putaran 39: karung belakang = buku sendiri (wbDokBukaKB, wbKunciKB, wbMerkAsal), pindah bertanda (wbPindahTembusBelumCocok)
import { wbAktif, wbKunci, wbDokLahir, wbDokPindah, wbDokBukaKB, wbKunciKB, wbMerkAsal, wbBukuKhusus, wbPindahTembusBelumCocok, wbSertakanKarungBekas } from './wadah-bernama-logika.js';
import { arPeta, arBeras, arKemasan } from './arsip-logika.js';
// Tahap 6 (owner 25 Nov 2026): "50 kg hanya tampilan" — nota karung utuh memotong berat ASLI karung, karung kedatangan terlama dulu
import { baAda, baKgKarung, baMaksKarung, baKarungTumpukan } from './berat-asli-logika.js';
import { skChip, skTrxPegang, skPecah, skHapusPemecah } from './setengah-logika.js';
import { gabungTakaran } from './struk-logika.js';
// owner 7 Okt (JS2-C): batas nego per orang
import { ngPutus, ngTandai, ngBolehPakai, ngPutusUlang, ngSetujuUntuk, ngSusunMinta, ngKunciBarang, NG_KOLOM } from './nego-logika.js';
// owner 23 Nov 2026: bonus +1 staf masuk jatah nego (lewat batas → minta owner)
import { ngPutusBonus, ngTandaiBonus, ngBonusBolehPakai, ngSetujuBonusUntuk, ngSusunMintaBonus } from './nego-logika.js';

export const JALUR = [['sering', 'Sering'], ['literan', 'Literan'], ['kemasan', 'Kemasan'], ['karung', 'Karung'], ['wadah', 'Wadah'], ['repack', 'Repack'], ['retur', 'Retur'], ['riwayat', 'Riwayat']];   // riwayat: owner 28 Sep
export const JALUR_NANTI = [];   // semua jalur desain sudah hidup (wadah: putaran 15)
export const PECAHAN = [100000, 50000, 20000, 10000, 5000, 2000, 1000, 500];
// ---------- WADAH LITERAN (kotak kayu) — praktik lapangan, keterangan owner 13–14 Sep & koreksi 19 Sep 2026 ----------
// Rantai berasnya di toko:  TUMPUKAN karung 50 kg di gudang → satu KARUNG TERBUKA di belakang wadah ("stok wadah") → KOTAK WADAH → dijual per liter.
// Wadah diisi ulang TAKAR demi TAKAR (serok 1,8 kg) dari karung terbuka; boleh dicampur beberapa merek dengan perbandingan (2:1, 1:1, …).
// Rata sejajar bibir kotak = 50 kg; di atas itu MENGGUNUNG sampai ±60 kg; diisi ulang begitu berkurang ±40 kg.
// Literan lain (ketan dll.) diserok langsung dari karung → bukan wadah.
// Semua angka di bawah adalah KEBIJAKAN owner — bawaan saja; yang berlaku diatur owner dari layar Stok → Wadah literan.
export const DAFTAR_WADAH = ['Angsa', 'IR64 Elevate', 'Perahu Layar', 'IR64 Apex', 'IR42 Select', 'IR42 Value', 'Pandan Wangi', 'IR64 Ascent'];
export const WADAH_PENUH_KG = 50;        // beras RATA sejajar bibir kotak
export const WADAH_PUNCAK_KG = 60;       // batas menggunung — lebih dari ini tidak muat
export const WADAH_ISI_ULANG_KG = 10;    // tersisa segini (sudah berkurang ±40 kg) → saatnya isi ulang
export const WADAH_TAKAR_KG = 1.8;       // satu serok logam
export const KARUNG_BELAKANG_KG = 50;    // satu karung utuh yang dibuka di belakang wadah
export const WADAH_MAKS_RESEP = 6;       // paling banyak enam karung berbeda dalam satu campuran
export const WADAH_SISIH_KG = 10;       // putaran 28 (owner 28 Sep): tutup toko → ±10 kg dari yang menggunung disisihkan ke karung wadah (diatur owner)
export const WADAH_SUSUT_WAJAR_KG = 1;   // putaran 27 (owner 27 Sep): susut takar wajar per wadah per hari saat dicocokkan — di atasnya wajib alasan (diatur owner)
// 'dibayar' = nilai DATA (rules v1+, pesananBelumTuntas beku) — di layar "JADI NOTA"; lunas / bon dibaca dari notanya (uangNotaPesanan)
export const STATUS_PESANAN = { dipesan: 'DIPESAN', diantar: 'DIANTAR', dibayar: 'JADI NOTA', batal: 'BATAL' };

export function keadaanAwal() {
  return {
    jalur: 'sering', lembar: null, pilih: null, ketik: '', satuanKarung: 50, namaRepack: '',
    rwCari: '', rwPeriode: 'semua', rwJenis: '', rwCara: '', rwBatal: false, rwN: 50, rwBuka: null,   // RIWAYAT PENJUALAN (owner 28 Sep): saringan tab Riwayat (riwayat-logika.js)
    keranjang: [], negoId: null, potongan: 0, penggantiTanya: null, capTukar: false, ambilNanti: false,   // ambilNanti (owner 26 Nov 2026): karung & kemasan nota ini dititip   // capTukar (owner 26 Nov 2026, cap langganan): nota ini membawa hadiah cap
    negoAlasan: '', negoMinta: null, ngAlasanTolak: '', bonusMinta: null,   // owner 23 Nov: bonusMinta = { id, teks } bonus +1 yang perlu minta owner   // owner 7 Okt (JS2-C): alasan di bawah modal · nego yang perlu minta owner · alasan owner menolak (Buku Nego)
    pelanggan: '', cariPelanggan: '', cara: 'Tunai', uang: 0,
    antrean: [], aktifId: 1, idBerikut: 2, urutBaris: 0,
    pulihPeriksa: [],   // tinjauan 7 Okt: id baris yang DIPULIHKAN sesudah halaman dimuat ulang — dibangun ulang dari katalog sekarang saat nota dicatat (periksaPulih)
    kreditDibuka: false, notaTerakhir: null,
    dilayani: '',   // owner 17 Nov 2026 (butir 1 & 6): nama yang MELAYANI pembeli (mode owner) — jual.js mengisinya dari pilihan terakhir perangkat; '' = yang mencatat
    pesananId: null, psNama: '', psIsi: '', psAlamat: '', psNilai: '', psSaring: '',
    // B4 (owner 18 Nov 2026): lembar Pesanan — form dari katalog (psDraf), cari & jumlah barang, kartu yang dibuka (uang muka / batal), daftar jadwal rutin
    psDraf: null, psCari: '', psPilih: null, psJumlah: '', psBuka: null, psDp: '', psDpCara: 'Tunai', psNasib: '', psAlasan: '', psRutinBuka: false,
    // B3 (owner 18 Nov 2026): { alamat, ongkir (teks), pengantar, kendaraan, cod, catatan } — nota ini DIANTAR (surat jalan lahir bersama notanya)
    antar: null, ajSaring: '', ajBuka: null, ajTerima: null, ajAlasan: null, ajSetor: null, ajTtdN: 0, ajFotoN: 0,
    tukar: null,   // PUTARAN 4: { returDraf, kredit, ringkas } — retur tukar yang diikat ke keranjang ini (_tukarKeJual index.html 16838); PUTARAN 20: { susulanReturId, kredit 0, … } = pengganti tukar yatim
    karcis: null,  // PUTARAN 20: karcis kasir darurat / nota perlu-dirapikan yang sedang dirinci lewat keranjang ini (karcis-logika.js)
    tembusTanya: null, tembusYakin: false,   // PUTARAN 31b: jual dulu, tandai untuk dicocokkan (owner, ketukan kedua)
    kcPilih: null, // PUTARAN 31.1: tebakan karcis yang namanya seharga dan sedang ditanyakan (karcis-logika kelompokkanTebakan)
    bnBuka: null,  // owner 17 Nov 2026 (butir 2): { k, trxId, grupNota, id, alasan, yakin } — nota Riwayat yang sedang dibatalkan owner (batal-nota-logika.js)
    kcBatal: null, // PUTARAN 25b: { id, alasan } — karcis kasir darurat yang sedang dibatalkan dari lembar Karcis (karcis-logika susunBatalKarcis)
    // PUTARAN 15: isian repack (wadah dipilih, lembar, dijual/ditanggung, upah) & struk (nota yang dibuka, timpaan kertas/sertakan, draf setelan)
    rpWadah: '', rpLembar: '', rpDijual: true, rpUpah: '', setengahHarga: '', arYakin: '',
    strukKunci: null, strukKertas: null, strukSertakan: null, aturStruk: null, aturWadah: null,
    ...returAwal(),
    kabar: '', kabarAwas: false, sekarang: null,
  };
}

// ---------- pembacaan (bacaan mesin, bukan hitungan sendiri) ----------
const rasioMerk = (merk) => kgPerLiter(merk);   // owner 17 Nov (butir 5): berat 1 liter diatur owner — lihat kgPerLiter

/** Jembatan DOM warisan: stokMaksJalur() (mesin beku) membaca berat karung dari #jualKarungBerat. */
function setelBeratDom(berat) {
  const el = typeof document !== 'undefined' ? document.getElementById('jualKarungBerat') : null;
  if (el) el.value = String(berat);
}

/**
 * Rak per jalur dari data toko: chip yang tampil = punya harga di katalog (tanpa harga tidak muncul, bukan Rp0).
 * opsi.identitas (owner 7 Okt, J3 "simpan nota lebih cepat"): rak untuk MENCARI chip baris keranjang saja — chip, nama, harga, modal, urutan & isian
 * #jualKarungBerat sama persis dengan susun penuh, tapi sisa / tinggi wadah / kelompok / Sering / ingatan tidak dihitung (dulu ±80 ms tiap nota di data toko,
 * karena data berubah sesudah tiap nota). Pembacanya tidak pernah memakai sisa chip: langit-langit dihitung ulang lewat maksUntuk.
 */
export function susunRak(s, opsi) {
  const identitas = !!(opsi && opsi.identitas);
  const stokKarung = hitungStokKarungPerMerk();
  const stokKemasan = hitungStokKemasan();
  const hargaKemasan = ambilHargaKemasan();
  const hargaLiteran = ambilHargaLiteran();
  const rak = { karung: [], kemasan: [], literan: [], repack: [], wadah: [] };
  const arsip = arPeta();   // putaran 27 (Bagian 3): nama yang diarsipkan owner tidak tampil di rak (baris saring jenis & Sering ikut, karena turunan rak)
  const wadahDaftar = aturWadah().daftar; const literanLangsung = wbLiteranLangsung().daftar;
  // owner 3 Okt (rak inkremental): merek yang dibaca tiap chip wadah (komposisi isinya) dicatat untuk susunRakLanjut; beratAkhir = isian #jualKarungBerat terakhir
  const pakaiWadah = new Map(); let beratAkhir = null;
  // putaran 27 (Bagian 5): WADAH = tempat bernama; harga per liter melekat pada wadah (katalogHargaLiteran ber-id nama wadah); isinya boleh dari beberapa
  // merek — terjual → buku merek-merek asal dipotong sebanding komposisi; modal per kg = rata-rata tertimbang isi wadah
  wadahDaftar.forEach((W) => { const hl = hargaLiteran.find((x) => x.merk === W); if (!hl || !(hl.hargaPerLiter > 0)) return; const rasio = wbRasio(W); const pakai = []; const g = identitas ? { hppPerKg: wbModalPerKg(W, s) } : geraLiteranWadah(W, rasio, s, pakai);
    const c = { jalur: 'literan', kunci: W, nama: W, ukuran: 'per liter · wadah', harga: hl.hargaPerLiter, satuan: 'L', rasio, sisa: g.sisa, sisaTeks: g.sisaTeks, hppPerKg: g.hppPerKg,
      wadahLiteran: true, dipegang: 0 };
    rak.literan.push(c); pakaiWadah.set(c, pakai); });
  // putaran 28: buku stok WADAH bukan merek karung — tidak dijual per karung / repack / literan langsung (literannya lewat chip wadah di atas)
  // putaran 28 (owner 28 Sep): karung 25 kg merek dua ukuran dijual dari bukunya sendiri 'Merek 25 kg' (harga = katalog merek induk ukuran itu);
  // buku merek induk yang sudah dipisah tidak lagi menawarkan ukuran itu
  const ukuran = petaUkuran(); const terpisah = indukTerpisah();
  Object.keys(stokMerekSaja(stokKarung)).sort().forEach((merk) => {
    if (arBeras(merk, arsip)) return;
    const uk = ukuran[merk]; const hgNama = uk ? uk.induk : merk;
    [50, 25].forEach((berat) => {
      if (uk ? berat !== uk.berat : !!(terpisah[merk] && terpisah[merk][berat])) return;
      if (!merkPunyaKarungBerat(merk, berat)) return;
      const hg = hargaKarungUtuh(hgNama, berat);
      if (!hg || !hg.perUnit) return;
      // identitas: isian berat karung tetap diisi berurutan seperti susun penuh (geraKarung) — jejaknya sama
      const g = identitas ? (setelBeratDom(berat), {}) : geraKarung(merk, berat); beratAkhir = berat;
      rak.karung.push({ jalur: 'karung', kunci: merk, nama: hgNama, ukuran: berat + ' kg', harga: hg.perUnit, satuan: 'karung', indukUkuran: uk ? uk.induk : '',
        berat, sisa: g.sisa, sisaTeks: g.sisaTeks, hppPerKg: hppKeluarPerKg(stokKarung[merk]),
        dipegang: g.dipegang });
    });
    // putaran 27 (Bagian 5): literan per MEREK hanya untuk merek yang dijual literan LANGSUNG dari karungnya; literan wadah = chip per wadah (di bawah)
    const hl = literanLangsung.indexOf(merk) >= 0 ? hargaLiteran.find((x) => x.merk === merk) : null;
    if (hl && hl.hargaPerLiter > 0) {
      const g = identitas ? {} : geraLiteranLangsung(merk);
      rak.literan.push({ jalur: 'literan', kunci: merk, nama: merk, ukuran: 'per liter', harga: hl.hargaPerLiter, satuan: 'L',
        rasio: rasioMerk(merk), sisa: g.sisa, sisaTeks: g.sisaTeks, hppPerKg: hppKeluarPerKg(stokKarung[merk]),
        dipegang: g.dipegang });
    }
    // REPACKING DADAKAN: kg bebas dari kolam karung merek ini, harga per kg katalog (hitungTotalJual index.html 18926)
    const perKg = cariHargaKarungPerKg(merk);
    if (perKg !== null && perKg > 0) {
      const g = identitas ? {} : geraRepack(merk);
      rak.repack.push({ jalur: 'repack', kunci: merk, nama: merk, ukuran: 'kg bebas · buka sack', harga: perKg, satuan: 'kg',
        sisa: g.sisa, sisaTeks: g.sisaTeks, hppPerKg: hppKeluarPerKg(stokKarung[merk]),
        dipegang: g.dipegang });
    }
  });
  Object.keys(stokKemasan).sort().forEach((kunci) => {
    const st = stokKemasan[kunci]; if (arKemasan(st.namaProduk, st.ukuranKemasan, arsip)) return;
    const hg = hargaKemasan.find((x) => x.merk === st.namaProduk && Number(x.ukuran) === Number(st.ukuranKemasan));
    if (!hg || !hg.hargaPerUnit) return;
    const g = identitas ? {} : geraKemasan(kunci);
    rak.kemasan.push({ jalur: 'kemasan', kunci, nama: st.namaProduk, ukuran: st.ukuranKemasan + ' kg', harga: hg.hargaPerUnit, satuan: 'kemasan',
      ukuranKg: Number(st.ukuranKemasan), sisa: g.sisa, sisaTeks: g.sisaTeks, hppPerUnit: st.hppRataRataPerUnit || 0,
      dipegang: g.dipegang });
  });
  // TATA LETAK (owner 19 Sep, seperti papan harga di toko): per kategori ukuran, tiap kategori dari yang TERMURAH
  const termurah = (a, b) => a.harga - b.harga || a.nama.localeCompare(b.nama);
  rak.kemasan.sort((a, b) => a.ukuranKg - b.ukuranKg || termurah(a, b));
  rak.karung.sort((a, b) => b.berat - a.berat || termurah(a, b));
  rak.literan.sort(termurah); rak.repack.sort(termurah);
  // WADAH sebagai barang (putaran 15): hanya jenis berharga jual; sisa = buku − lembar yang dipegang keranjang aktif & struk parkir
  rak.wadah = susunRakWadah((j) => wadahDipegang(j), (j) => wadahDipegangParkir(j));
  if (identitas) return rak;
  rak.literan.forEach((c) => { c.wadah = tinggiWadah(c.kunci, s); });
  htTandaiRak(rak, s.pelanggan, hariIniIso(s.sekarang));   // B1: harga pelanggan bertingkat untuk TAMPILAN chip (sebelum Sering menyalin chip)
  rak.kelompok = kelompokRak(rak);
  // SERING: barang yang biasa dibeli orang ini (90 hari); tanpa nama → yang paling laku 28 hari terakhir
  const sr = susunSering(s, rak); rak.sering = sr.daftar;
  pasangIngatanRak(rak, s, { beratAkhir, urutSering: sr.urut, pakai: rak.literan.map((c) => pakaiWadah.get(c) || null) });
  return rak;
}

// ---------- RAK INKREMENTAL (owner 3 Okt: "Gua mau layar jual lebih smooth") ----------
// Menyusun rak penuh ±176 ms di Mac / ±0,5 dtk di iPad, dan dulu diulang tiap +1/−1. Yang berubah sesudah ketukan keranjang hanya SISA beberapa chip:
// nama, harga, modal, urutan, dan ada-tidaknya chip cuma bergantung pada data toko. susunRakLanjut(s, rakLama) memakai ulang chip yang masukannya
// (jejak keranjang di bawah) sama dengan saat ia dihitung, dan menghitung ulang SISANYA saja dengan fungsi gera* yang sama dengan susun penuh.
// Data toko berubah (versiIsi naik — mulus Android paket 3: denyut perangkat & jejak tulisan tidak dihitung, rak tidak membaca keduanya), pelanggan / hari berganti, atau keranjang belum disinkronkan → susun penuh. Ragu → hitung ulang.
// Dijaga alat-uji/uji_rak_inkremental.py: hasilnya sama persis (urutan, kelompok, Sering) dengan susunRak pada keadaan yang sama.
const INGAT_RAK = '__ingatRak';
const kelompokkan = (daftar, kunci, judul) => { const out = []; daftar.forEach((c) => { const k = kunci(c); let g = out.find((x) => x.k === k); if (!g) { g = { k, judul: judul(c), daftar: [] }; out.push(g); } g.daftar.push(c); }); return out; };
function kelompokRak(rak) {
  return { kemasan: kelompokKemasanNama(rak.kemasan), karung: kelompokkan(rak.karung, (c) => c.berat, (c) => 'Karung ' + c.berat + ' kg') };
}
/**
 * Owner 23 Nov 2026: rak Kemasan = SATU kartu per NAMA kemasan (mis. Kembang) dengan pilihan ukuran 5/10/20/25 kg di dalamnya — dulu rak berjudul
 * ukuran. Ukuran di dalam kartu kecil → besar (ukuran habis tetap ikut, tampak habis). Urutan kartu = termurah per kg dulu (papan harga toko, owner
 * 19 Sep) memakai harga eceran, supaya kartu tidak berpindah tempat saat pembeli bertingkat dipilih; sama = abjad. Murni (uji: uji_rak_kemasan_nama.py).
 */
export function kelompokKemasanNama(daftar) {
  const g = kelompokkan(daftar || [], (c) => String(c.nama || ''), (c) => String(c.nama || ''));
  g.forEach((x) => { x.daftar.sort((a, b) => (a.ukuranKg || 0) - (b.ukuranKg || 0)); x.perKg = Math.min(...x.daftar.map((c) => (Number(c.harga) || 0) / (Number(c.ukuranKg) || 1))); });
  return g.sort((a, b) => a.perKg - b.perKg || a.judul.localeCompare(b.judul));
}
// bagian chip yang bergantung pada keranjang aktif & struk parkir — SATU rumus untuk susun penuh dan susun lanjutan
function geraKarung(merk, berat) {
  setelBeratDom(berat);
  // sudah dikurangi keranjang aktif + yang diparkir; Tahap 6: buku yang ikut timbang dihitung dari berat asli karung (49,8 kg per "50 kg" → 15 karung tetap 15)
  const ba = baMaksKarung(merk, berat, kgDipegangKarung(merk)); const maks = ba !== null ? ba : stokMaksJalur('karung', merk); const sisa = maks === null ? 0 : maks;
  return { sisa, sisaTeks: sisa + ' karung', dipegang: wzDiKeranjangParkir('karung', merk) };
}
function geraKemasan(kunci) { const maks = stokMaksJalur('kemasan', kunci); const sisa = maks === null ? 0 : maks; return { sisa, sisaTeks: sisa + ' sisa', dipegang: wzDiKeranjangParkir('kemasan', kunci) }; }
function geraRepack(merk) { const sisaKg = bebasKg(merk); return { sisa: sisaKg, sisaTeks: '±' + DESIMAL2(sisaKg) + ' kg', dipegang: wzDiKeranjangParkir('karung', merk) }; }
function geraLiteranLangsung(merk) { const sisaL = bebasLiter(merk, rasioMerk(merk)); return { sisa: sisaL, sisaTeks: '±' + sisaL.toString().replace('.', ',') + ' L', dipegang: wzDiKeranjangParkir('karung', merk) }; }
function geraLiteranWadah(W, rasio, s, pakai) { const sisaL = bebasLiterWadah(W, rasio, s, pakai); return { sisa: sisaL, sisaTeks: '±' + sisaL.toString().replace('.', ',') + ' L', hppPerKg: wbModalPerKg(W, s) }; }
const GERA = { karung: (c) => geraKarung(c.kunci, c.berat), kemasan: (c) => geraKemasan(c.kunci), repack: (c) => geraRepack(c.kunci) };
// keadaan yang dibaca rak = keranjang & struk parkir yang terakhir disinkronkan (stokMaksJalur & langit-langit membaca salinan sinkronKeranjang)
const rakSelaras = (s) => !!s && Array.isArray(s.keranjang) && Array.isArray(s.antrean) && s.keranjang === _keranjangKini && s.antrean === _antreanKini;
// jejak satu nilai: 5 dan '5', NaN dan undefined tidak tertukar
const jejakNilai = (v) => (typeof v === 'number' ? String(v) : typeof v === 'string' ? JSON.stringify(v) : '~' + String(v));
const jejakDaftar = (d) => '[' + d.map(jejakNilai).join(',') + ']';
/**
 * JEJAK keranjang per kunci yang dibaca rak, dari keranjang aktif (@0) & tiap struk parkir (@1, @2, …), baris demi baris dan berurutan — persis bahan
 * penjumlah mesin (wzJumlahDiDaftar atas bentuk "dipegang": literan wadah per merek asal, ½ karung = 1 × 50 kg) & penjumlah layar:
 *   kg[merek]   = totalKg baris karung/repacking/literan merek itu (stokMaksJalur karung, bebasLiter, bebasKg, bebasLiterWadah, "dipegang struk lain");
 *   unit[kunci] = jumlahUnit baris kemasan berkunci itu (stokMaksJalur kemasan);
 *   wadah[W]    = pecahan baris literan dari wadah W (wbKomposisi, wbModalPerKg, tinggiWadah);
 *   lembar      = baris yang memegang lembar wadah (dijual / ditanggung repack) → rak Wadah.
 * Jejak sama ⇒ jumlah & hasil sama; urutan & batas baris/struk ikut dicatat supaya pembulatan penjumlahan pun sama.
 */
function jejakKeranjang(s) {
  const kg = Object.create(null), unit = Object.create(null), wadah = Object.create(null); let lembar = '';
  const catat = (peta, k, isi) => { peta[k] = (peta[k] || '') + isi; };
  [s.keranjang].concat(s.antrean.map((a) => ((a && a.beku) || {}).items || [])).forEach((daftar, i) => daftar.forEach((b) => {
    const t = (b && b.trx) || {}; const pk = Object.create(null), pu = Object.create(null);
    trxPegang(t).forEach((p) => {
      const q = p || {};
      if (q.jenis === 'karung' || q.jenis === 'repacking' || q.jenis === 'literan') (pk[q.merkSumber] = pk[q.merkSumber] || []).push(q.totalKg);
      else if (q.jenis === 'kemasan') { const k = kunciKemasan(q.namaProduk, q.ukuranKemasan); (pu[k] = pu[k] || []).push(q.jumlahUnit); }
    });
    Object.keys(pk).forEach((m) => catat(kg, m, '@' + i + jejakDaftar(pk[m])));
    Object.keys(pu).forEach((k) => catat(unit, k, '@' + i + jejakDaftar(pu[k])));
    if (t.jenis === 'literan') { const W = String(t.dariWadah ? t.dariWadah : (t.merkSumber || '')); catat(wadah, W, '@' + i + jejakDaftar(wbPecahanBaris(t, W).reduce((a, x) => a.concat([x.merk, x.kg]), []))); }
    if (t.jenis === 'wadah' || t.kemasanRepack) lembar += '@' + i + jejakDaftar([t.jenis, t.jenisWadah, t.jumlahUnit, t.kemasanRepack, t.jumlahKemasanRepackDipakai]);
  }));
  return { kg, unit, wadah, lembar };
}
// sidik satu chip = jejak semua kunci yang dibaca sisanya; chip wadah juga membaca buku merek asal isinya (pakai, dicatat saat dihitung)
const SIDIK = {
  karung: (c, J) => J.kg[c.kunci] || '',
  repack: (c, J) => J.kg[c.kunci] || '',
  kemasan: (c, J) => J.unit[c.kunci] || '',
  literan: (c, J, pakai) => JSON.stringify(c.wadahLiteran ? [J.wadah[c.kunci] || '', (pakai || []).map((m) => [m, J.kg[m] || ''])] : [J.kg[c.kunci] || '', J.wadah[c.kunci] || '']),
};
function pasangIngatanRak(rak, s, ig) {
  if (!rakSelaras(s)) return;
  // tinjauan 3 Okt: stokMaksJalur membaca berat karung dari #jualKarungBerat (tanpa isian = 50 kg). Rak yang disusun sebelum isian itu ada TIDAK diingat —
  // susunan berikutnya penuh, jadi chip karung 25 kg tidak dipakai ulang dengan sisa hitungan 50 kg.
  if (rak.karung.length && typeof document !== 'undefined' && !document.getElementById('jualKarungBerat')) return;
  const J = jejakKeranjang(s);
  const sidik = { karung: rak.karung.map((c) => SIDIK.karung(c, J)), kemasan: rak.kemasan.map((c) => SIDIK.kemasan(c, J)), repack: rak.repack.map((c) => SIDIK.repack(c, J)),
    literan: rak.literan.map((c, i) => SIDIK.literan(c, J, ig.pakai[i])) };
  Object.defineProperty(rak, INGAT_RAK, { value: Object.assign({ versi: versiIsi(), pelanggan: kunciPelanggan(s.pelanggan), hari: hariIniIso(s.sekarang), lembar: J.lembar, sidik }, ig) });
}
/**
 * Rak untuk keadaan s, disusun dari rakLama (hasil susunRak / susunRakLanjut sebelumnya): HASILNYA SAMA PERSIS dengan susunRak(s). Panggil sesudah
 * sinkronKeranjang(s). Chip yang jejaknya berubah dihitung ulang; sisanya, urutan, & nama/harga/modal dipakai ulang; kelompok & Sering disusun lagi
 * dari chip baru (hitungan Sering per pelanggan & hari diingat).
 */
export function susunRakLanjut(s, rakLama) {
  const ig = rakLama && rakLama[INGAT_RAK];
  if (!ig || ig.versi !== versiIsi() || !rakSelaras(s) || ig.pelanggan !== kunciPelanggan(s.pelanggan) || ig.hari !== hariIniIso(s.sekarang)) return susunRak(s);
  const J = jejakKeranjang(s);
  const rak = { karung: null, kemasan: null, literan: null, repack: null, wadah: null }; const sidik = {}; const pakai = [];
  ['karung', 'kemasan', 'repack'].forEach((jl) => { sidik[jl] = []; rak[jl] = rakLama[jl].map((c, i) => {
    const sd = SIDIK[jl](c, J); sidik[jl].push(sd);
    return sd === ig.sidik[jl][i] ? c : Object.assign({}, c, GERA[jl](c));
  }); });
  sidik.literan = []; rak.literan = rakLama.literan.map((c, i) => {
    let p = ig.pakai[i]; let sd = SIDIK.literan(c, J, p); let baru = c;
    if (sd !== ig.sidik.literan[i]) {
      p = c.wadahLiteran ? [] : null;
      baru = Object.assign({}, c, c.wadahLiteran ? geraLiteranWadah(c.kunci, c.rasio, s, p) : geraLiteranLangsung(c.kunci), { wadah: tinggiWadah(c.kunci, s) });
      sd = SIDIK.literan(baru, J, p);
    }
    sidik.literan.push(sd); pakai.push(p); return baru;
  });
  rak.wadah = J.lembar === ig.lembar ? rakLama.wadah : susunRakWadah((j) => wadahDipegang(j), (j) => wadahDipegangParkir(j));
  if (ig.beratAkhir !== null) setelBeratDom(ig.beratAkhir);
  rak.kelompok = kelompokRak(rak);
  const sr = susunSering(s, rak, ig.urutSering); rak.sering = sr.daftar;
  Object.defineProperty(rak, INGAT_RAK, { value: Object.assign({}, ig, { lembar: J.lembar, sidik, pakai, urutSering: sr.urut }) });
  return rak;
}

// putaran 27: literan wadah dikenali dari wadahnya. owner 7 Okt: rumusnya pindah ke nego-logika (persetujuan nego menunjuk barang dengan kunci yang sama)
function kunciBaris(p) { return ngKunciBarang(p); }
function petaSering(rak) {
  const semua = [].concat(rak.karung.map((c) => Object.assign({}, c, { id: 'karung|' + c.kunci + '|' + c.berat })),
    rak.kemasan.map((c) => Object.assign({}, c, { id: 'kemasan|' + c.kunci })),
    rak.literan.map((c) => Object.assign({}, c, { id: 'literan|' + c.kunci })),
    rak.repack.map((c) => Object.assign({}, c, { id: 'repack|' + c.kunci })),
    rak.wadah.map((c) => Object.assign({}, c, { id: 'wadah|' + c.kunci })));
  const peta = {}; semua.forEach((c) => { peta[c.id] = c; });
  return peta;
}
/** Urutan Sering [[id, kali], …] — hanya bergantung pada penjualan, pelanggan, hari, dan chip yang ADA (bukan sisanya). */
function urutSering(s, peta) {
  const k = kunciPelanggan(s.pelanggan);
  const hari = hariIniIso(s.sekarang);
  const batas = geser(hari, k ? -90 : -28);
  const hitung = {}; const takaran = {};
  ambilPenjualan().forEach((p) => {
    if ((p.tanggal || '') < batas) return;
    if (k && kunciPelanggan(p.namaPelanggan) !== k) return;
    if (p.takaranId) { if (takaran[p.takaranId]) return; takaran[p.takaranId] = 1; }   // putaran 27: baris internal satu takaran dihitung sekali
    const id = kunciBaris(p); if (!id || !peta[id]) return;
    hitung[id] = (hitung[id] || 0) + 1;
  });
  return Object.keys(hitung).sort((a, b) => hitung[b] - hitung[a]).slice(0, 8).map((id) => [id, hitung[id]]);
}
/** → { daftar: chip Sering (salinan chip rak + kali), urut } — urut yang diingat dipakai lagi selama semua chipnya masih ada. */
function susunSering(s, rak, urut) {
  const peta = petaSering(rak); const k = kunciPelanggan(s.pelanggan);
  const u = urut && urut.every((x) => peta[x[0]]) ? urut : urutSering(s, peta);
  return { daftar: u.map((x) => Object.assign({}, peta[x[0]], { jalur: peta[x[0]].jalur, kali: x[1], keterangan: x[1] + '× ' + (k ? 'dibeli' : 'laku') })), urut: u };
}
function geser(iso, n) { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return hariIniIso(d); }

/**
 * Baris keranjang dari chip + jumlah, dengan bentuk trx yang SAMA dengan penjualan index.html.
 * ekstra = { bonusUnit, penggantiRetur, namaProduk, hargaSatuan, nego } — bendera baris yang dipertahankan saat baris dibangun ulang.
 *   jumlah   = yang DIBAYAR (unit/karung/liter/kg); kemasan: jumlahUnit = jumlah + bonus (stok & HPP ikut bonus, uang tidak — wzTambahItem 17633).
 *   penggantiRetur: nilai barang disimpan sebagai jejak (nilaiBarangPengganti), uangnya Rp0 (bangunTrxJualDariForm 19383).
 */
/** Modal baris keranjang dari merek karung: saklar FIFO → irisan kg baris ini dari karung terlama (bisa menyeberang lapisan; pagar nego memakai angka
 *  ini — tinjauan 9 Okt); saklar mati / wadah = kg × modal chip (rumus lama persis). Modal pasti nota tetap ditulis pecahItemsWadah. */
function modalBarisKarung(chip, kg) {
  const st = chip && !chip.wadahLiteran ? ingatStokKarung()[chip.kunci] : null;
  return st && st.metode === 'fifo' ? Math.round(hppKeluar(st, kg)) : Math.round((chip.hppPerKg || 0) * kg);
}
export function bangunBaris(chip, jumlah, s, ekstra) {
  const j = Number(jumlah) || 0; const e = ekstra || {};
  if (j <= 0) return null;
  let t = null;
  if (chip.jalur === 'karung') {
    // Tahap 6: kg = berat ASLI karung yang keluar berikutnya (sesudah yang dipegang keranjang & struk parkir); buku tanpa kedatangan ikut timbang = j × isi persis.
    // Angka pastinya dihitung ulang saat nota dicatat (pecahItemsWadah, urutan baris nota). Label, harga & struk tetap "50 kg".
    const totalKg = baAda(chip.kunci) ? baKgKarung(chip.kunci, chip.berat, j, kgDipegangKarung(chip.kunci)) : j * chip.berat;
    t = { jenis: 'karung', merkSumber: chip.kunci, jumlahKarung: j, beratKarungAcuan: chip.berat, totalKg, namaProduk: chip.kunci + ' (karung utuh)',
      hppTotalSaatJual: modalBarisKarung(chip, totalKg), label: chip.nama + ' ' + chip.berat + ' kg', satuan: 'karung' };
  } else if (chip.jalur === 'kemasan') {
    const bonus = e.bonusUnit ? 1 : 0; const unit = j + bonus;
    t = { jenis: 'kemasan', namaProduk: chip.nama, ukuranKemasan: chip.ukuranKg, jumlahUnit: unit, totalKg: chip.ukuranKg * unit,
      hppTotalSaatJual: Math.round((chip.hppPerUnit || 0) * unit), label: chip.nama + ' ' + chip.ukuranKg + ' kg', satuan: 'kemasan' };
    if (bonus) t.bonusUnit = 1;
    // putaran 27 (Bagian 4): ½ karung — 1 × 25 kg dipecah dari kemasan 50 kg saat nota dicatat (modal = ½ modal 50 kg, pasti dihitung penyusun adukan)
    if (chip.setengahDari) { if (bonus || j !== 1) return null; t.setengahDari = chip.setengahDari; if (chip.setengahHargaBaru > 0) t.setengahHargaBaru = chip.setengahHargaBaru; t.label = chip.nama + ' 25 kg (½ dari 50 kg)'; }
  } else if (chip.jalur === 'literan') {
    const rasio = chip.rasio || rasioMerk(chip.kunci);
    const totalKg = Math.round(j * rasio * 1000) / 1000;
    const jenisK = tentukanKemasanLiteran(j); const nK = jenisK ? jumlahKemasanLiteran(j) : 0;
    const biayaK = jenisK ? hargaBahanLiteranEfektif(jenisK, hitungStokBahanLiteran()) * nK : 0;
    t = { jenis: 'literan', merkSumber: chip.kunci, namaProduk: chip.kunci, jumlahLiter: j, rasioPakai: rasio, totalKg,
      hppTotalSaatJual: modalBarisKarung(chip, totalKg) + biayaK, kemasanLiteran: jenisK, biayaKemasanLiteran: biayaK,
      jumlahKemasanLiteranDipakai: nK, label: chip.nama + ' literan', satuan: 'L' };
    // putaran 27 (Bagian 5): literan dari WADAH — nama tampil = wadah, buku dipotong dari merek asal sebanding komposisi SAAT INI (pecahan = perkiraan untuk
    // langit-langit stok; pemecahan pastinya dihitung ulang saat nota dicatat), modal = Σ kg tiap merek asal × modalnya
    if (chip.wadahLiteran) { const pc = wbPecah(chip.kunci, totalKg, s && s.keranjang ? s : null); const stok = hitungStokKarungPerMerk();
      t.dariWadah = chip.kunci; t.pecahan = pc.bagian; t.merkSumber = pc.bagian.length ? pc.bagian[0].merk : wbMerkCadangan(chip.kunci);
      t.hppTotalSaatJual = Math.round(pc.bagian.reduce((a, x) => a + x.kg * modalRataPerKg(stok[x.merk]), 0)) + biayaK; }   // wadah campuran = rata-rata (owner 9 Okt)
  } else if (chip.jalur === 'repack') {
    const nama = String(e.namaProduk !== undefined ? e.namaProduk : (s && s.namaRepack) || '').trim() || chip.nama;
    t = { jenis: 'repacking', merkSumber: chip.kunci, namaProduk: nama, totalKg: j, hppTotalSaatJual: modalBarisKarung(chip, j),
      label: 'Repack ' + nama, satuan: 'kg' };
    // wadah DITANGGUNG toko: biayanya masuk HPP baris ini (pola biayaKemasanLiteran), bukunya dipotong saat nota dicatat (dokumen pakai id+1)
    if (e.kemasanRepack && e.jumlahKemasanRepack > 0 && jenisWadah(e.kemasanRepack)) {
      const b = biayaWadahRepack(e.kemasanRepack, e.jumlahKemasanRepack);
      t.kemasanRepack = e.kemasanRepack; t.jumlahKemasanRepackDipakai = b.lembar; t.biayaKemasanRepack = b.biaya; t.hppTotalSaatJual += b.biaya;
    }
    // upah repack per nota (owner 16 Sep: fleksibel, boleh nol) — melekat ke baris repack & ikut hargaTotal, seperti pembulatan
    if (Math.round(Number(e.upahRepack) || 0) > 0) t.upahRepack = Math.round(Number(e.upahRepack));
  } else if (chip.jalur === 'wadah') {
    if (j % 1 !== 0) return null;
    t = bangunBarisWadah(chip, j);
  }
  if (!t) return null;
  // B1 (owner 16 Nov 2026): pembeli bertingkat / berharga khusus → harga dasar baris = harga pelanggan itu (nego tetap di atasnya); eceran ikut tercatat
  const TG = htKolomBaris(chip, t, s && s.pelanggan, hariIniIso(s && s.sekarang));
  HT_KOLOM_BARIS.forEach((k) => { delete t[k]; }); if (TG.kolom) Object.assign(t, TG.kolom);
  // saran harga GROSIR (owner 24 Nov 2026): baris karung yang diketuk "pakai harga grosir" & jumlahnya mencapai jenjang → harga per karung jenjang itu, HANYA
  // kalau lebih murah dari harga pembeli ini (tingkat / khusus / eceran) — tidak ditumpuk; nego tetap di atasnya. Jumlah turun di bawah jenjang = harga biasa lagi.
  let hargaDasar = TG.hargaAsli; if (e.pakaiGrosir) t.pakaiGrosir = true;
  const GR = e.pakaiGrosir && chip.jalur === 'karung' ? htGrosir('karung|' + chip.kunci + '|' + chip.berat, j) : null;
  if (GR && GR.harga < hargaDasar) { hargaDasar = GR.harga; Object.assign(t, { hargaEceranSatuan: t.hargaEceranSatuan || chip.harga, tingkatHarga: 'grosir ≥ ' + GR.min + ' karung', hargaSumber: 'grosir', grosirMin: GR.min }); delete t.hargaKhususId; }
  t.jumlah = j; t.hargaAsli = hargaDasar; t.hargaSatuan = e.nego ? e.hargaSatuan : hargaDasar;
  if (e.nego) { t.nego = true; NG_KOLOM.forEach((k) => { if (e[k] !== undefined) t[k] = e[k]; }); }   // owner 7 Okt: status nego ikut baris yang dibangun ulang
  return selesaikanHarga(t, !!e.penggantiRetur);
}
/** Uang baris dari harga satuan × jumlah bayar; pengganti retur → nilai jadi jejak, hargaTotal 0. */
function selesaikanHarga(t, penggantiRetur) {
  const nilai = Math.round(t.hargaSatuan * t.jumlah) + (t.upahRepack || 0);
  if (penggantiRetur) { t.penggantiRetur = true; t.nilaiBarangPengganti = nilai; t.hargaTotal = 0; }
  else { delete t.penggantiRetur; delete t.nilaiBarangPengganti; t.hargaTotal = nilai; }
  return t;
}
const benderaBaris = (t) => Object.assign({ bonusUnit: t.bonusUnit || 0, penggantiRetur: !!t.penggantiRetur, namaProduk: t.jenis === 'repacking' ? t.namaProduk : undefined, hargaSatuan: t.hargaSatuan, nego: !!t.nego,
  kemasanRepack: t.kemasanRepack, jumlahKemasanRepack: t.jumlahKemasanRepackDipakai, upahRepack: t.upahRepack, pakaiGrosir: !!t.pakaiGrosir }, NG_KOLOM.reduce((o, k) => { o[k] = t[k]; return o; }, {}));
/** Yang harus tersedia di stok untuk baris ini (kemasan: unit bayar + bonus). */
const butuhStok = (t) => t.jenis === 'kemasan' ? t.jumlah + (t.bonusUnit || 0) : t.jumlah;

/** Langit-langit stok untuk chip ini SEKARANG (keranjang aktif + parkir sudah dikurangi oleh mesin). */
export function maksUntuk(chip) {
  if (chip.jalur === 'karung') { setelBeratDom(chip.berat); const ba = baMaksKarung(chip.kunci, chip.berat, kgDipegangKarung(chip.kunci)); return ba !== null ? ba : stokMaksJalur('karung', chip.kunci); }
  if (chip.jalur === 'kemasan') return stokMaksJalur('kemasan', chip.kunci);
  if (chip.jalur === 'literan') return chip.wadahLiteran ? bebasLiterWadah(chip.kunci, chip.rasio, { keranjang: _keranjangKini, antrean: _antreanKini }) : bebasLiter(chip.kunci, chip.rasio || rasioMerk(chip.kunci));
  if (chip.jalur === 'repack') return bebasKg(chip.kunci);
  if (chip.jalur === 'wadah') return bebasWadah(chip.kunci, wadahDipegang(chip.kunci));   // null = hasil samping, tidak dibatasi buku
  return null;
}
/** Liter yang bebas dijual: kolam kg merek itu dikurangi yang dipegang struk parkir & keranjang aktif (kolam yang sama dengan karung). */
// owner 19 Nov 2026: batas bebas (liter / kg / liter wadah) dibaca lembar Jumlah TIAP ketukan — buku stoknya kini dari ingatan per versi (ingatStokKarung),
// bukan hitung mesin baru tiap kali; angka keranjang & parkir tetap dibaca segar.
function bebasLiter(merk, rasio) {
  const sisaKg = (ingatStokKarung()[merk] || {}).sisaKg || 0;
  const dipakai = wzDiKeranjangParkir('karung', merk) + jumlahAktifKg(merk);
  return Math.max(0, Math.floor((sisaKg - dipakai) / rasio * 10) / 10);
}
/**
 * putaran 27: liter yang bebas dijual dari WADAH W — tiap liter memotong buku merek asal sebanding komposisi isi (bagian positif), jadi yang membatasi = merek
 * yang bukunya paling cepat habis dibanding bagiannya: kg ≤ min(buku bebas merek ÷ porsinya). Isi belum diketahui / kosong → buku karung di belakangnya.
 * pakai (opsional, owner 3 Okt rak inkremental): diisi merek-merek yang bukunya dibaca — chip wadah dihitung ulang bila keranjang menyentuh salah satunya.
 */
function bebasLiterWadah(W, rasio, s, pakai) {
  const K = wbKomposisi(W, s && s.keranjang ? s : null); const stok = ingatStokKarung(); const bebasBuku = (m) => ((stok[m] || {}).sisaKg || 0) - wzDiKeranjangParkir('karung', m) - jumlahAktifKg(m);
  const tot = K.positif.reduce((a, x) => a + x.kg, 0);
  const kg = tot > 0 ? Math.min.apply(null, K.positif.map((x) => bebasBuku(x.merk) / (x.kg / tot))) : bebasBuku(wbMerkCadangan(W));
  if (pakai) (tot > 0 ? K.positif.map((x) => x.merk) : [wbMerkCadangan(W)]).forEach((m) => pakai.push(m));
  return Math.max(0, Math.floor(kg / (rasio || RASIO_DEFAULT) * 10) / 10);
}
/** Kg yang bebas dijual lepas (repacking) dari kolam yang sama. */
function bebasKg(merk) {
  const sisaKg = (ingatStokKarung()[merk] || {}).sisaKg || 0;
  return Math.max(0, Math.floor((sisaKg - wzDiKeranjangParkir('karung', merk) - jumlahAktifKg(merk)) * 100) / 100);
}
const DESIMAL2 = (n) => String(Math.round(n * 100) / 100).replace('.', ',');
let _keranjangKini = [], _antreanKini = [];
/** Tahap 6: kg buku merek itu yang sudah dipegang struk parkir + keranjang aktif (yang keluar lebih dulu dari karung berikutnya). */
function kgDipegangKarung(merk) { return wzDiKeranjangParkir('karung', merk) + jumlahAktifKg(merk); }
function jumlahAktifKg(merk) { return _keranjangKini.reduce((a, b) => a + trxPegang(b.trx).reduce((c, t) => c + ((t.merkSumber === merk && (t.jenis === 'karung' || t.jenis === 'literan' || t.jenis === 'repacking')) ? (t.totalKg || 0) : 0), 0), 0); }
/** putaran 27: bentuk "dipegang" satu baris keranjang untuk langit-langit stok — literan WADAH dipegang per merek asal (pecahan), ½ karung = 1 × 50 kg. */
function trxPegang(t) { if (t && t.jenis === 'literan' && t.dariWadah && Array.isArray(t.pecahan) && t.pecahan.length) return t.pecahan.map((x) => ({ jenis: 'literan', merkSumber: x.merk, totalKg: x.kg })); return [skTrxPegang(t)]; }
const barisPegang = (daftar) => (daftar || []).reduce((a, b) => a.concat(trxPegang(b.trx).map((t) => ({ trx: t }))), []);

// lembar wadah yang dipegang satu baris: dijual sebagai barang (jenis wadah) ATAU ditanggung toko di baris repack
const lembarWadahBaris = (b, jenis) => (b.trx.jenis === 'wadah' && b.trx.jenisWadah === jenis ? (b.trx.jumlahUnit || 0) : 0) + (b.trx.kemasanRepack === jenis ? (b.trx.jumlahKemasanRepackDipakai || 0) : 0);
function wadahDipegangParkir(jenis) { return _antreanKini.reduce((a, x) => a + (((x.beku || {}).items) || []).reduce((c, b) => c + lembarWadahBaris(b, jenis), 0), 0); }
function wadahDipegang(jenis, tanpaId) { return _keranjangKini.filter((b) => b.id !== tanpaId).reduce((a, b) => a + lembarWadahBaris(b, jenis), 0) + wadahDipegangParkir(jenis); }
/** Sinkronkan keranjang aktif & parkir ke lapisan data (dibaca stokMaksJalur lewat wzDiKeranjang). */
export function sinkronKeranjang(s) {
  _keranjangKini = s.keranjang; _antreanKini = s.antrean || [];
  // putaran 27: baris ½ karung memegang 1 unit kemasan 50 kg (bukan 25 kg) di langit-langit stok mesin beku
  // putaran 27: literan wadah dipegang per MEREK ASAL (pecahannya) — mesin beku wzDiKeranjang menjumlah merkSumber tiap baris
  setelKeranjang(barisPegang(s.keranjang), s.antrean.map((a) => ({ beku: { items: barisPegang(a.beku.items), nama: a.beku.pelanggan } })));
}

// ---------- tagihan ----------
/** Pembulatan Rp500 ke atas untuk Tunai DAN Bon (keputusan owner 17 Sep 2026); QRIS persis. */
export function pembulatanTagihan(total, cara) {
  const c = bakuCaraBayar(cara);
  return (c === 'Tunai' || c === 'Kredit') && total > 0 ? bulatKeAtas500(total) - Math.round(total) : 0;
}
/** Pembulatan keranjang ini. SUSULAN tukar GABUNG (tkBulat 17051): pembulatan dihitung atas selisih yang dulu diterima (pengganti − nilai retur), dikurangi pembulatan yang masih menempel di penjualan tertaut; susulan model lama: atas harga penuh. */
export function bulatKeranjang(s, bersih) {
  const tk = s.tukar;
  if (tk && tk.susulanReturId && tk.model === 'kreditBarangGabung') { const a = tkSetTertaut().get(String(tk.susulanReturId)) || { rp: 0, bulat: 0 }; return Math.max(0, pembulatanTunai(a.rp - a.bulat + bersih - (tk.nilaiRetur || 0), s.cara) - a.bulat); }
  return pembulatanTagihan(bersih, s.cara);
}
export function hitungTagihan(s) {
  const subtotal = s.keranjang.reduce((a, b) => a + (b.trx.hargaTotal || 0), 0);
  const potongan = Math.min(Math.max(0, Math.round(s.potongan || 0)), subtotal);
  // TUKAR: nilai barang yang kembali dipotong SEBELUM pembulatan — pembulatan dihitung atas selisih bersih (wzTagihan 17680)
  const kredit = s.tukar ? Math.round(s.tukar.kredit || 0) : 0;
  // B3 (owner 18 Nov 2026): ongkir antar ditambahkan SESUDAH potongan, SEBELUM pembulatan Rp500 (potongan tidak memotong ongkir)
  const ongkir = s.antar && !s.tukar ? ajOngkir(s.antar) : 0;
  const bersih = subtotal - potongan - kredit + ongkir;
  const bulat = bulatKeranjang(s, bersih);
  const total = bersih + bulat;
  // B4 (owner 18 Nov 2026): uang muka pesanan yang diikat MEMOTONG yang dibayar sekarang (perlu = total − DP); DP lebih besar = sisanya tetap saldo pelanggan
  const dp = uangMukaKeranjang(s).dp; const muka = Math.min(dp, Math.max(0, total)); const perlu = total - muka;
  const uang = s.cara === 'Tunai' ? Math.round(s.uang || 0) : 0;
  const kembalian = s.cara === 'Tunai' ? Math.max(0, uang - perlu) : 0;
  const kurang = s.cara === 'Tunai' && uang > 0 ? Math.max(0, perlu - uang) : 0;
  return { subtotal, potongan, kredit, ongkir, bersih, bulat, total, uang, kembalian, kurang, sisaJadiBon: kurang > 0, muka, perlu, dpSisa: dp - muka };
}

// ---------- pelanggan ----------
export function daftarPelanggan(cari) {
  const c = kunciPelanggan(cari);
  const peta = {};
  const piutang = hitungPiutang();
  ambilPenjualan().forEach((p) => {
    const k = kunciPelanggan(p.namaPelanggan); if (!k) return;
    if (!peta[k]) peta[k] = { kunci: k, nama: String(p.namaPelanggan).trim(), terakhir: p.tanggal || '', kali: 0 };
    peta[k].kali += 1; if ((p.tanggal || '') > peta[k].terakhir) { peta[k].terakhir = p.tanggal; peta[k].nama = String(p.namaPelanggan).trim(); }
  });
  ambilPelangganCatatan().forEach((cat) => {
    const k = kunciPelanggan(cat.nama || cat.id); if (!k) return;
    if (!peta[k]) peta[k] = { kunci: k, nama: String(cat.nama || cat.id).trim(), terakhir: '', kali: 0 };
    peta[k].terdaftar = catatanPelangganBerisi(cat);
  });
  return Object.values(peta).map((o) => {
    const r = piutang.find((x) => x.kunci === o.kunci);
    const T = htTingkatOrang(o.kunci);   // B1: tingkat harga pembeli tampil di daftar nama
    return Object.assign(o, { tingkat: T ? T.nama : '', sisaBon: r ? Math.max(0, r.sisa) : 0, lebih: pecahLebih(r).lebih, lebihUang: pecahLebih(r).uang, lebihHapus: pecahLebih(r).hapus, umurHari: r ? r.umurHari : null, terdaftar: !!o.terdaftar });
  }).filter((o) => !c || o.kunci.indexOf(c) >= 0)
    .sort((a, b) => (b.terakhir > a.terakhir ? 1 : b.terakhir < a.terakhir ? -1 : a.nama.localeCompare(b.nama))).slice(0, 40);
}
export function infoPelanggan(nama) {
  if (!kunciPelanggan(nama)) return null;
  const i = fkInfoKredit(nama);   // B2: batas angka owner di kartu, kosong = rumus · siap 2027: lintas tahun (toko.js) · mesin beku: sisa dijepit 0 — kelebihan bayar dibaca sendiri (audit 39b no. 4)
  const r = hitungPiutang().find((x) => x.kunci === kunciPelanggan(nama)); const PL = pecahLebih(r); i.lebih = PL.lebih; i.lebihUang = PL.uang; i.lebihHapus = PL.hapus;
  const pesanan = ambilPesanan().filter((p) => pesananBelumTuntas(p) && kunciPelanggan(p.namaPelanggan || p.nama) === kunciPelanggan(nama));
  return Object.assign(i, { pesanan });
}

// ---------- hari ini ----------
// Kunci SATU nota — sama dengan plKunciNota (pelanggan-logika): grupNota → trxId (keranjang index.html & sistem baru, tanpa grupNota) → baris tunggal.
const jlKunciNota = (p) => String(p.grupNota || p.trxId || p.id);
// owner 19 Nov 2026 (kartu Kelancaran tablet): kartu Hari ini dibaca gambar() Jual TIAP ketukan; isinya hanya cache + tanggal → diingat per versi & tanggal.
export function hariIni(s) { const iso = hariIniIso(s.sekarang); return ingatPerVersi('jlHariIni|' + iso, () => hariIniHitung(iso)); }
function hariIniHitung(iso) {
  const baris = ambilPenjualan().filter((p) => p.tanggal === iso);
  const nota = new Set(baris.map(jlKunciNota)).size;
  // 39b no. 19: omzet = penjualan − uang retur hari itu (satu arti dengan Laporan & Pajak); per cara bayar tetap penjualan, retur disebut sendiri (Σ menutup)
  const retur = Math.round(((returUangPerHari()[iso] || {}).uang) || 0);
  const omzet = baris.reduce((a, p) => a + (p.hargaTotal || 0), 0) - retur;
  const perCara = {}; baris.forEach((p) => { const c = bakuCaraBayar(p.caraBayar); perCara[c] = (perCara[c] || 0) + (p.hargaTotal || 0); });
  const terakhir = gabungTakaran(baris).slice(0, 6).map((p) => ({ jam: p.jam || '', nama: p.namaPelanggan || '', teks: ringkasBaris(p), n: p.hargaTotal || 0, cara: bakuCaraBayar(p.caraBayar), id: p.id, trxId: p.trxId || '', grupNota: p.grupNota || '' }));
  return { iso, nota, baris: baris.length, omzet, retur, perCara, terakhir, kg: baris.reduce((a, p) => a + (p.totalKg || 0), 0) };
}
function ringkasBaris(p) {
  if (p.jenis === 'kemasan') return (p.namaProduk || '') + ' ' + (p.ukuranKemasan || '') + ' kg × ' + (p.jumlahUnit || '');
  if (p.jenis === 'karung') return (p.merkSumber || '') + ' ' + (p.beratKarungAcuan || 50) + ' kg × ' + (p.jumlahKarung || '');
  if (p.jenis === 'literan') return (p.dariWadah || p.merkSumber || '') + ' ' + (p.jumlahLiter || 0) + ' L';
  if (p.jenis === 'repacking') return 'Repack ' + (p.namaProduk || '') + ' ' + (p.totalKg || 0) + ' kg';
  if (p.jenis === 'wadah') return (p.namaProduk || 'Wadah') + ' × ' + (p.jumlahUnit || 0) + ' lembar';
  return p.namaProduk || p.jenis || '';
}

// ---------- tindakan (mengembalikan patch keadaan; tidak menyentuh DOM) ----------
export function ketukChip(s, chip) {
  return { pilih: chip, lembar: 'jumlah', ketik: '', kabar: '' };
}
export function tekanTuts(s, t) {
  if (t === '⌫') return { ketik: s.ketik.slice(0, -1) };
  // koma: literan (liter pecahan), repack (kg), dan KARUNG (setengah karung, mis. 1,5 — owner 22 Sep: 25 kg dituang ke karung bekas); kemasan tidak
  if (t === ',') { if (s.ketik.indexOf(',') >= 0 || (s.pilih && (s.pilih.jalur === 'kemasan' || s.pilih.jalur === 'wadah'))) return {}; return { ketik: (s.ketik || '0') + ',' }; }
  if (!/^\d+$/.test(t)) return {};
  if (s.ketik === '' && t === '0') return {};
  if ((s.ketik + t).replace(',', '').length > 9) return {};
  return { ketik: s.ketik + t };
}
export const angkaKetik = (teks) => parseFloat(String(teks || '').replace(',', '.')) || 0;
/** Rupiah yang diketik bebas ("1.380.000", "1380000", "Rp 1.380.000") → bilangan bulat. */
/** Kolom LAYAR di baris keranjang yang tidak ikut dokumen nota (JI-12: satu daftar untuk nota & rincian karcis — dulu rincian karcis membawa pakaiGrosir). */
export const KOLOM_LAYAR_BARIS = ['label', 'satuan', 'jumlah', 'hargaSatuan', 'hargaAsli', 'nego', 'setengahDari', 'setengahHargaBaru', 'pecahan', '_takaran', 'pakaiGrosir'];
export const angkaRupiah = (teks) => Math.round(Number(String(teks || '').replace(/[^\d]/g, '')) || 0);

/**
 * Putaran 23c (owner 24 Sep): akun bukan-owner — satu nota paling banyak s.batasBaris baris (layar mengisinya dari akses.js; 0 = owner, tanpa batas).
 * Sebabnya batas sekali kirim ke server (access call, sisa 2): alat-uji/peta_akses.py --kiriman. '' = masih muat.
 */
export function alasanBatasBaris(s, nBaris) {
  const b = Number(s.batasBaris) || 0;
  return b > 0 && nBaris > b ? 'Satu nota paling banyak ' + b + ' baris untuk akun bukan-owner — batas sekali kirim ke server. Simpan nota ini dulu, sisanya jadi nota kedua.' : '';
}
/**
 * 39b no. 21: batas sekali kirim dihitung dari DOKUMEN yang akan ditulis (susunNotaDokumen yang sama: literan wadah campuran = satu baris penjualan
 * per merek asal, kantong, ½ karung, bayar sebagian, pesanan), bukan dari baris keranjang. s.batasDok dari akses.js (0 = owner). '' = masih muat.
 */
export function alasanBatasDokumen(s, keranjang) {
  const b = Number(s.batasDok) || 0; if (!(b > 0)) return '';
  let n = 0; const d = susunNotaDokumen(Object.assign({}, s, { keranjang }), { tanggal: hariIniIso(s.sekarang || new Date()), jam: '00:00', idUnik: () => ++n }).dokumen.length;
  return d > b ? 'Nota ini jadi ' + d + ' catatan sekali kirim (literan dari wadah campuran dicatat satu baris per merek asal) — akun bukan-owner paling banyak ' + b + '. Simpan nota ini dulu, sisanya jadi nota kedua.' : '';
}
/** Masukkan chip terpilih ke keranjang sejumlah ketikan/preset; ditolak kalau melampaui langit-langit. */
export function masukkan(s, jumlah) {
  const chip = s.pilih; if (!chip) return { kabar: 'Pilih barangnya dulu', kabarAwas: true };
  const j = Number(jumlah) || angkaKetik(s.ketik);
  if (j <= 0) return { kabar: 'Isi jumlahnya dulu', kabarAwas: true };
  if (chip.jalur === 'karung' && (j * 2) % 1 !== 0) return { kabar: 'Karung dijual utuh atau setengah (0,5 · 1 · 1,5 …)', kabarAwas: true };
  if (chip.jalur === 'kemasan' && j % 1 !== 0) return { kabar: 'Kemasan dijual per unit', kabarAwas: true };
  if (chip.setengahDari && j !== 1) return { kabar: '½ karung dimasukkan satu-satu (1 × 25 kg); dua ½ = jual 50 kg-nya utuh', kabarAwas: true };
  if (chip.setengahDari && chip.setengahHargaBaru > 0 && Number(s.batasBaris) > 0) return { kabar: 'Harga ' + chip.nama + ' 25 kg belum ada di katalog — minta owner menyetelnya dulu (akun bukan-owner tidak menulis katalog)', kabarAwas: true };
  if (chip.jalur === 'wadah' && j % 1 !== 0) return { kabar: 'Wadah dijual per lembar', kabarAwas: true };
  sinkronKeranjang(s);
  const maks = maksUntuk(chip);
  if (maks !== null && j > maks) {
    const dipegang = chip.jalur === 'kemasan' ? wzDiKeranjangParkir('kemasan', chip.kunci) : chip.jalur === 'wadah' ? wadahDipegangParkir(chip.kunci) : wzDiKeranjangParkir('karung', chip.kunci);
    const siapa = siapaParkir(s, chip);
    return { kabar: 'Yang bebas dijual sekarang ' + tulisJumlah(maks, chip) + ', diminta ' + tulisJumlah(j, chip)
      + (dipegang > 0 ? ' — ' + (siapa || 'struk lain') + ' masih memegang ' + tulisKg(dipegang, chip) : '') + '.', kabarAwas: true };
  }
  // REPACK (putaran 15): wadah yang dipilih ikut — DIJUAL jadi baris nota sendiri, DITANGGUNG masuk HPP baris repack; upah per nota melekat
  let ekstra; let barisWadah = null; let ketWadah = '';
  if (chip.jalur === 'repack') {
    const jenis = String(s.rpWadah || ''); const lembar = Math.max(0, Math.round(angkaKetik(s.rpLembar))); const upah = angkaRupiah(s.rpUpah);
    ekstra = { upahRepack: upah };
    if (jenis && lembar > 0) {
      const dw = jenisWadah(jenis); if (!dw) return { kabar: 'Wadah itu tidak dikenal buku kantong', kabarAwas: true };
      const bebas = bebasWadah(jenis, wadahDipegang(jenis));
      if (bebas !== null && lembar > bebas) return { kabar: dw.label + ': yang ada di buku ' + bebas + ' lembar, diminta ' + lembar + '. Beli / catat kantongnya dulu (kantong yang belum ada dibeli dulu — owner).', kabarAwas: true };
      if (s.rpDijual) {
        const cw = susunRakWadah((x) => wadahDipegang(x), (x) => wadahDipegangParkir(x)).find((c) => c.kunci === jenis);
        if (!cw) return { kabar: dw.label + ' belum punya harga jual — layar menolak menagihnya. Setel harganya di jalur Wadah, atau pilih "ditanggung toko".', kabarAwas: true };
        barisWadah = bangunBaris(cw, lembar, s); ketWadah = ' + ' + lembar + ' lembar ' + dw.label + ' (dijual ' + RP(barisWadah.hargaTotal) + ')';
      } else { ekstra.kemasanRepack = jenis; ekstra.jumlahKemasanRepack = lembar; ketWadah = ' · ' + lembar + ' lembar ' + dw.label + ' ditanggung toko (masuk HPP)'; }
    }
    if (upah > 0) ketWadah += ' · upah repack ' + RP(upah);
  }
  const baris = bangunBaris(chip, j, s, ekstra); if (!baris) return { kabar: 'Jenis barang belum dikenal', kabarAwas: true };
  let urut = s.urutBaris; const tambah = [{ id: 'b' + (++urut), trx: baris }];
  if (barisWadah) tambah.push({ id: 'b' + (++urut), trx: barisWadah });
  const keranjang = s.keranjang.concat(tambah);
  const lewat = alasanBatasBaris(s, keranjang.length) || alasanBatasDokumen(s, keranjang); if (lewat) return { kabar: lewat, kabarAwas: true };
  return { keranjang, urutBaris: urut, pilih: null, lembar: null, ketik: '', namaRepack: '', rpWadah: '', rpLembar: '', rpDijual: true, rpUpah: '',
    kabar: baris.label + ' × ' + tulisJumlah(j, chip) + ketWadah + ' masuk', kabarAwas: false };
}
function tulisJumlah(n, chip) { return String(n).replace('.', ',') + ' ' + (chip.satuan === 'L' ? 'L' : chip.satuan); }
function tulisKg(kg, chip) { return chip.jalur === 'kemasan' ? kg + ' unit' : chip.jalur === 'wadah' ? kg + ' lembar' : String(Math.round(kg * 100) / 100).replace('.', ',') + ' kg'; }
/** Bangun ulang satu baris dengan jumlah baru, benderanya (bonus, pengganti retur, nama repack, nego) dipertahankan. */
function bangunUlang(b, chip, j, s, ubah) {
  return bangunBaris(chip, j, s, Object.assign(benderaBaris(b.trx), ubah || {}));
}
/**
 * owner 7 Okt (JS2-C): baris NEGO yang dibangun ulang (jumlah / bonus / pengganti retur berubah) — putusannya dihitung ulang dengan modal & jumlah baru.
 * Masih sah → kolom nego diperbarui (batas, jatah); tidak sah lagi (mis. bonus +1 menaikkan modal per satuan BAYAR sehingga harga nego jatuh di bawah jatah /
 * modal, persetujuan owner untuk jumlah lebih sedikit) → { tolak }.
 */
function negoUlang(s, baru, id) {
  if (!baru) return { trx: baru };
  let t = baru;
  if (t.nego) { const r = ngPutusUlang(t, s.negoAkun || null, { hakNego: s.negoHak, bisaMinta: s.negoBisaMinta }); if (r.tolak) return { tolak: r.tolak }; t = selesaikanHarga(ngTandai(t, r.p), !!t.penggantiRetur); }
  // owner 23 Nov 2026: baris berbonus diputus lagi (jumlah, harga, nego, pembeli berubah) — lewat jatah & tanpa persetujuan owner yang cocok → ditolak
  if (!(Number(t.bonusUnit) > 0)) return { trx: t };
  const p = putusBonusBaris(s, t, id);
  if (!ngBonusBolehPakai(p)) return { tolak: 'Bonus +1 untuk ' + t.label + ' tidak berlaku lagi sesudah diubah: ' + p.teks + ' — lepas bonusnya dulu', bonusTolak: true };
  return { trx: ngTandaiBonus(t, p) };
}
/** Putusan bonus +1 satu baris atas nama akun yang masuk (persetujuan owner yang dipegang baris LAIN tidak dipakai dua kali). */
function putusBonusBaris(s, t, id) {
  const akun = s.negoAkun || null;
  const setuju = ngSetujuBonusUntuk(t, akun, { dipakai: setujuDipegang(s, id), tanggal: hariIniIso(s.sekarang) });
  return ngPutusBonus(t, akun, { hakNego: s.negoHak, bisaMinta: s.negoBisaMinta, setuju, atur: s.negoAtur });
}
/** Baris yang negonya (atau bonusnya) tidak sah lagi: nego dilepas ke harga katalog; bonus yang masih lewat jatah ikut dilepas. → { trx, lepas } */
function lepasTakSah(s, b, chip, id) {
  let t = bangunUlang({ id: b.id, trx: Object.assign({}, b.trx, { nego: false }) }, chip, b.trx.jumlah, s); let lepas = 'nego';
  const nu = negoUlang(s, t, id);
  if (nu.tolak) { t = bangunUlang({ id: b.id, trx: Object.assign({}, b.trx, { nego: false }) }, chip, b.trx.jumlah, s, { bonusUnit: 0 }); lepas = b.trx.nego ? 'nego & bonus' : 'bonus'; }
  else t = nu.trx;
  return { trx: t, lepas };
}
/** Langit-langit untuk baris ini tanpa dirinya sendiri di keranjang. */
function maksTanpaBaris(s, id, chip) {
  const lain = Object.assign({}, s, { keranjang: s.keranjang.filter((x) => x.id !== id) }); sinkronKeranjang(lain);
  const maks = maksUntuk(chip); sinkronKeranjang(s);
  return maks;
}
/** Bonus kemasan +1 (NG3): stok & modal menghitung unit + bonus, uang cuma unit bayar. */
export function toggleBonus(s, id) {
  const b = s.keranjang.find((x) => x.id === id); if (!b || b.trx.jenis !== 'kemasan') return {};
  if (b.trx.setengahDari) return { kabar: '½ karung tidak bisa diberi bonus', kabarAwas: true };
  const chip = chipDariBaris(b.trx); if (!chip) return {};
  const bonus = b.trx.bonusUnit ? 0 : 1;
  if (bonus) { const maks = maksTanpaBaris(s, id, chip); if (maks !== null && b.trx.jumlah + 1 > maks) return { kabar: 'Bonus butuh 1 unit lagi dari stok — yang bebas dijual cuma ' + tulisJumlah(maks, chip), kabarAwas: true }; }
  let baru = bangunUlang(b, chip, b.trx.jumlah, s, { bonusUnit: bonus });
  if (baru && baru.nego) { const r = ngPutusUlang(baru, s.negoAkun || null, { hakNego: s.negoHak, bisaMinta: s.negoBisaMinta }); if (r.tolak) return { kabar: r.tolak, kabarAwas: true }; baru = selesaikanHarga(ngTandai(baru, r.p), !!baru.penggantiRetur); }
  if (!baru) return {};
  // owner 23 Nov 2026: bonus dari staf masuk jatah nego — dalam jatah / disetujui owner → dipasang; lewat jatah → { bonusMinta } (baris TIDAK berubah)
  if (bonus) {
    const p = putusBonusBaris(s, baru, id);
    if (p.status === 'minta') return { bonusMinta: { id, teks: p.teks }, kabar: 'Bonus ' + b.trx.label + ': ' + p.teks, kabarAwas: true };
    if (!ngBonusBolehPakai(p)) return { bonusMinta: null, kabar: 'Bonus ' + b.trx.label + ': ' + p.teks, kabarAwas: true };
    baru = ngTandaiBonus(baru, p);
  } else baru = ngTandaiBonus(baru, null);
  return { keranjang: s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x)), bonusMinta: null, kabar: bonus ? b.trx.label + ' +1 bonus — stok & modal ikut ' + baru.jumlahUnit + ' unit, uang tetap ' + b.trx.jumlah : 'Bonus ' + b.trx.label + ' dilepas', kabarAwas: false };
}
/** Pengganti retur (cara lama, untuk tukar TANPA nota): omzet & kas baris ini Rp0, nilai barang jadi jejak; HPP tetap keluar. */
export function togglePenggantiRetur(s, id) {
  const b = s.keranjang.find((x) => x.id === id); if (!b) return {};
  const chip = chipDariBaris(b.trx); if (!chip) return {};
  const nyalakan = !b.trx.penggantiRetur;
  // PENJAGA MODEL B (index.html 19367): tukar yang MENUNJUK nota sudah mengkredit barangnya di dokumen retur — penggantinya wajib dijual PENUH.
  if (nyalakan && s.penggantiTanya !== id) {
    const hari = hariIniIso(s.sekarang);
    const tukarB = ambilRetur().filter((r) => r.tukarModel === 'kreditBarang' && r.tanggal === hari);
    if (tukarB.length) return { penggantiTanya: id, kabar: 'Hari ini ada ' + tukarB.length + ' tukar yang MENUNJUK NOTA — untuk tukar bernota, barang pengganti wajib dijual PENUH. Tanda ini cuma untuk tukar TANPA nota; ketuk sekali lagi kalau memang begitu.', kabarAwas: true };
  }
  const nu = negoUlang(s, bangunUlang(b, chip, b.trx.jumlah, s, { penggantiRetur: nyalakan }), id); if (nu.tolak) return { kabar: nu.tolak, kabarAwas: true }; const baru = nu.trx; if (!baru) return {};
  return { keranjang: s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x)), penggantiTanya: null,
    kabar: nyalakan ? b.trx.label + ' jadi PENGGANTI RETUR — omzet & kas Rp0, nilai barang ' + RP(baru.nilaiBarangPengganti) + ' tercatat, modal tetap keluar' : b.trx.label + ' dijual penuh lagi', kabarAwas: false };
}
function siapaParkir(s, chip) {
  const nama = s.antrean.filter((a) => a.beku.items.some((b) => (chip.jalur === 'kemasan' ? b.trx.jenis === 'kemasan' && kunciKemasan(b.trx.namaProduk, b.trx.ukuranKemasan) === chip.kunci : chip.jalur === 'wadah' ? lembarWadahBaris(b, chip.kunci) > 0 : b.trx.merkSumber === chip.kunci)))
    .map((a, i) => (a.beku.pelanggan || '').trim() || ('pembeli ke-' + (i + 1)));
  return nama.length === 1 ? nama[0] : (nama.length ? nama.length + ' struk diparkir' : '');
}
/** Saran harga grosir untuk baris keranjang `b` (karung, belum dipakai): jenjang tercapai & lebih murah dari harga dasar baris → { min, harga, hemat } | null. */
export function saranGrosir(b) {
  if (!b || !b.trx || b.trx.jenis !== 'karung' || b.trx.pakaiGrosir || b.trx.penggantiRetur) return null; const chip = chipDariBaris(b.trx); if (!chip || chip.jalur !== 'karung') return null;
  const G = htGrosir('karung|' + chip.kunci + '|' + chip.berat, b.trx.jumlah); if (!G || !(G.harga < b.trx.hargaAsli)) return null;
  return { min: G.min, harga: G.harga, hemat: Math.round((b.trx.hargaAsli - G.harga) * b.trx.jumlah) };
}
/** Ketuk "pakai harga grosir" / lepas — baris dibangun ulang (nego dihitung ulang di atas harga barunya). */
export function toggleGrosir(s, id) {
  const b = s.keranjang.find((x) => x.id === id); if (!b || b.trx.jenis !== 'karung') return {}; const chip = chipDariBaris(b.trx); if (!chip) return {};
  const pakai = !b.trx.pakaiGrosir; if (pakai && !saranGrosir(b)) return { kabar: 'Belum ada harga grosir yang lebih murah untuk ' + b.trx.jumlah + ' karung ini', kabarAwas: true };
  const nu = negoUlang(s, bangunUlang(b, chip, b.trx.jumlah, s, { pakaiGrosir: pakai })); if (nu.tolak) return { kabar: nu.tolak, kabarAwas: true }; const baru = nu.trx; if (!baru) return {};
  return { keranjang: s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x)), kabar: pakai ? b.trx.label + ' pakai harga grosir ' + RP(baru.hargaAsli) + '/karung (≥ ' + baru.grosirMin + ' karung)' : b.trx.label + ' kembali ke harga biasa ' + RP(baru.hargaAsli) + '/karung', kabarAwas: false };
}
export function hapusBaris(s, id) { return { keranjang: s.keranjang.filter((b) => b.id !== id), negoId: null, negoMinta: null, bonusMinta: null, kabar: '' }; }
export function ubahJumlahBaris(s, id, selisih) {
  const b = s.keranjang.find((x) => x.id === id); if (!b) return {};
  if (b.trx.setengahDari && selisih > 0) return { kabar: '½ karung satu-satu — dua ½ = jual 50 kg-nya utuh', kabarAwas: true };
  const chip = chipDariBaris(b.trx); if (!chip) return {};
  const j = Math.round((b.trx.jumlah + selisih) * 10) / 10;
  if (j <= 0) return hapusBaris(s, id);
  const maks = maksTanpaBaris(s, id, chip);
  const butuh = j + (b.trx.jenis === 'kemasan' ? (b.trx.bonusUnit || 0) : 0);
  if (maks !== null && butuh > maks) return { kabar: 'Yang bebas dijual ' + tulisJumlah(maks, chip) + ' — ' + tulisJumlah(butuh, chip) + (b.trx.bonusUnit ? ' (termasuk bonus)' : '') + ' tidak bisa', kabarAwas: true };
  const nu = negoUlang(s, bangunUlang(b, chip, j, s), id); if (nu.tolak) return { kabar: nu.tolak, kabarAwas: true }; const baru = nu.trx; if (!baru) return {};
  return { keranjang: s.keranjang.map((x) => (x.id === id ? { id, trx: baru } : x)), kabar: '' };
}
// owner 3 Okt (patah-patah tiap +1/−1): dulu SELURUH rak disusun (±180 ms Mac, ±0,5 dtk iPad) hanya untuk mencari satu chip. Rak tanpa pelanggan & tanpa
// keranjang ini cuma dipakai untuk nama/harga/modal chip (sisa dihitung maksTanpaBaris → maksUntuk), jadi cukup disusun ulang saat isi data berubah.
// owner 7 Okt (J3): data berubah sesudah TIAP nota (penjualan + jejak), jadi nota berikutnya tetap menyusun rak penuh (±80 ms di jsc, ±0,2 dtk di Mac) di dalam
// "Mencatat…". Kini disusun sebagai rak IDENTITAS (tanpa sisa / Sering) — chipnya sama; dibuktikan alat-uji/uji_catat_nota_cepat.py (pembanding dokumen nota).
let _rakChip = null, _rakChipVersi = -1;
function rakUntukChip() { const v = versiIsi(); if (!_rakChip || _rakChipVersi !== v) { _rakChip = susunRak({ pelanggan: '', sekarang: null }, { identitas: true }); _rakChipVersi = v; } return _rakChip; }
/** B1: rak IDENTITAS (nama, harga eceran, modal tiap barang — tanpa sisa) untuk layar Pelanggan › Usaha. Diingat per versi data. */
export function rakBarang() { return rakUntukChip(); }
function chipDariBaris(t) {
  const rak = rakUntukChip();
  if (t.jenis === 'karung') return rak.karung.find((c) => c.kunci === t.merkSumber && c.berat === (t.beratKarungAcuan || 50)) || null;
  if (t.jenis === 'kemasan' && t.setengahDari) { const c50 = rak.kemasan.find((c) => c.kunci === t.setengahDari); return c50 ? skChip(c50, t.setengahHargaBaru || t.hargaEceranSatuan || t.hargaAsli) : null; }   // B1: hargaAsli bisa harga tingkat — chip memakai eceran
  if (t.jenis === 'kemasan') return rak.kemasan.find((c) => c.kunci === kunciKemasan(t.namaProduk, t.ukuranKemasan)) || null;
  if (t.jenis === 'literan') return rak.literan.find((c) => c.kunci === (t.dariWadah || t.merkSumber)) || null;
  if (t.jenis === 'repacking') return rak.repack.find((c) => c.kunci === t.merkSumber) || null;
  if (t.jenis === 'wadah') return rak.wadah.find((c) => c.kunci === t.jenisWadah) || null;
  return null;
}
/** Persetujuan nego owner yang sedang dipegang baris LAIN di keranjang ini & struk parkir (sekali pakai — owner 7 Okt). */
function setujuDipegang(s, kecuali) {
  // owner 23 Nov: persetujuan BONUS (bonusSetujuId) juga sekali pakai
  const out = []; const ambil = (b) => { if (b && b.trx && b.id !== kecuali) { if (b.trx.negoSetujuId) out.push(String(b.trx.negoSetujuId)); if (b.trx.bonusSetujuId) out.push(String(b.trx.bonusSetujuId)); } };
  (s.keranjang || []).forEach(ambil); (s.antrean || []).forEach((a) => (((a || {}).beku || {}).items || []).forEach((b) => { if (b && b.trx) { if (b.trx.negoSetujuId) out.push(String(b.trx.negoSetujuId)); if (b.trx.bonusSetujuId) out.push(String(b.trx.bonusSetujuId)); } }));
  return out;
}
/** Putusan nego untuk harga yang sedang diketik di lembar nego (dipakai layar untuk kalimat & tombolnya) — tidak mengubah keadaan. */
export function putusNego(s, id, hargaBaru) {
  const b = (s.keranjang || []).find((x) => x.id === id); if (!b) return null;
  const akun = s.negoAkun || null;
  const setuju = ngSetujuUntuk(b.trx, Math.round(Number(hargaBaru) || 0), akun, { dipakai: setujuDipegang(s, id), tanggal: hariIniIso(s.sekarang) });
  return ngPutus(b.trx, hargaBaru, akun, { alasan: s.negoAlasan, hakNego: s.negoHak, setuju, bisaMinta: s.negoBisaMinta, atur: s.negoAtur });   // negoAtur: harga pas karcis (karcis-logika)
}
/**
 * Nego (owner 7 Okt, JS2-C dikunci 18 Sep): harga satuan baru menurut BATAS NEGO PER ORANG (nego-logika.js). Lantai Rp500 tetap. Dalam jatah / di atas katalog /
 * kembali ke katalog → dipakai; di bawah jatah → { negoMinta } (harga baris TIDAK berubah; layar menawarkan batas jatah atau minta owner); di bawah modal →
 * hanya yang diizinkan dengan alasan (owner langsung, bukan-owner tetap lewat owner); disetujui owner → dipakai sekali dengan negoSetujuId.
 */
export function terapkanNego(s, id, hargaBaru) {
  const b = s.keranjang.find((x) => x.id === id); if (!b) return {};
  const p = putusNego(s, id, hargaBaru);
  if (p.status === 'minta') return { negoMinta: { id, harga: p.harga, batas: p.batas, alasan: p.alasan, teks: p.teks }, kabar: b.trx.label + ' ' + RP(p.harga) + ': ' + p.teks, kabarAwas: true };
  if (!ngBolehPakai(p)) return { negoMinta: null, kabar: p.harga < NEGO_LANTAI ? p.teks : b.trx.label + ' ' + RP(p.harga) + ': ' + p.teks, kabarAwas: true };
  let trx = selesaikanHarga(ngTandai(b.trx, p), !!b.trx.penggantiRetur);
  // owner 23 Nov 2026: baris berbonus — nego + bonus bersama-sama harus tetap dalam jatah (atau disetujui owner)
  if (Number(trx.bonusUnit) > 0) { const pb = putusBonusBaris(s, trx, id); if (!ngBonusBolehPakai(pb)) return { negoMinta: null, kabar: b.trx.label + ' ' + RP(p.harga) + ' dengan bonus +1: ' + pb.teks + ' — lepas bonusnya dulu, atau tawar lebih tinggi', kabarAwas: true }; trx = ngTandaiBonus(trx, pb); }
  return { keranjang: s.keranjang.map((x) => (x.id === id ? { id, trx } : x)), negoId: null, ketik: '', lembar: null, negoAlasan: '', negoMinta: null,
    kabar: p.status === 'katalog' ? b.trx.label + ' kembali ke harga katalog ' + RP(p.hargaAsli) : b.trx.label + ' dinego jadi ' + RP(p.harga) + ' — ' + p.teks,
    kabarAwas: p.status === 'bawahModal' };
}
/** Permintaan nego ke owner untuk baris yang sedang ditawar (s.negoMinta): dokumen persetujuan tindakan 'nego' — harga baris tidak berubah. */
export function susunMintaNego(s, w) {
  const m = s.negoMinta; const b = m && (s.keranjang || []).find((x) => x.id === m.id); if (!b) return { tolak: 'Baris yang ditawar sudah tidak ada di keranjang' };
  const p = putusNego(s, m.id, m.harga); if (p.status !== 'minta') return { tolak: p.teks };
  const r = ngSusunMinta(b.trx, p, s.negoAkun || null, w); if (r.tolak) return r;
  if (b.trx.tingkatHarga && r.dokumen && r.dokumen[0]) Object.assign(r.dokumen[0].data, { pelanggan: kunciPelanggan(s.pelanggan), tingkatHarga: b.trx.tingkatHarga });   // B1: owner menghitung dari harga pelanggan itu
  return { dokumen: r.dokumen, patch: Object.assign({}, r.patch, { negoMinta: null, negoAlasan: '', negoId: null, lembar: null, ketik: '' }) };
}
/** owner 23 Nov 2026: permintaan BONUS +1 ke owner untuk baris s.bonusMinta (dokumen persetujuan tindakan 'nego' + bonus 1) — baris tidak berubah sampai disetujui. */
export function susunMintaBonus(s, w) {
  const m = s.bonusMinta; const b = m && (s.keranjang || []).find((x) => x.id === m.id); if (!b) return { tolak: 'Baris yang diberi bonus sudah tidak ada di keranjang' };
  const chip = chipDariBaris(b.trx); if (!chip) return { tolak: 'Barang ini tidak ada lagi di rak' };
  let t = bangunUlang(b, chip, b.trx.jumlah, s, { bonusUnit: 1 }); if (!t) return { tolak: 'Bonus tidak bisa dipasang di baris ini' };
  if (t.nego) { const r = ngPutusUlang(t, s.negoAkun || null, { hakNego: s.negoHak, bisaMinta: s.negoBisaMinta }); if (r.tolak) return { tolak: r.tolak }; t = selesaikanHarga(ngTandai(t, r.p), !!t.penggantiRetur); }
  const p = putusBonusBaris(s, t, m.id); if (p.status !== 'minta') return { tolak: p.teks || 'Bonus ini tidak perlu minta owner — ketuk bonus lagi' };
  const r = ngSusunMintaBonus(t, p, s.negoAkun || null, w); if (r.tolak) return r;
  if (t.tingkatHarga && r.dokumen && r.dokumen[0]) Object.assign(r.dokumen[0].data, { pelanggan: kunciPelanggan(s.pelanggan), tingkatHarga: t.tingkatHarga });   // B1: owner menghitung dari harga pelanggan itu
  return { dokumen: r.dokumen, patch: Object.assign({}, r.patch, { bonusMinta: null }) };
}
/** Baris keranjang yang permintaan negonya SUDAH disetujui owner tapi belum dipakai (bukan-owner): [{ id, label, harga }] — layar menawarkan memakainya. */
export function setujuSiap(s) {
  const akun = s.negoAkun || null; if (!akun || akun.jenis === 'owner') return [];
  const out = [];
  (s.keranjang || []).forEach((b) => { if (!b || !b.trx || b.trx.negoSetujuId) return;
    const st = ngSetujuUntuk(b.trx, (Number(b.trx.hargaSatuan) || 0) - 0.5, akun, { dipakai: setujuDipegang(s, b.id), tanggal: hariIniIso(s.sekarang) });
    if (st) out.push({ id: b.id, label: b.trx.label, harga: Number(st.hargaMinta) }); });
  return out;
}
export function setelPotongan(s, nominal) { const sub = s.keranjang.reduce((a, b) => a + (b.trx.hargaTotal || 0), 0); const n = Math.max(0, Math.min(Math.round(Number(nominal) || 0), sub)); return { potongan: n, ketik: '', lembar: null, kabar: n ? 'Potongan ' + RP(n) : 'Potongan dihapus' }; }

// ---------- antrean: parkir memegang stok ----------
export function parkir(s) {
  if (s.karcis) return { kabar: 'Keranjang sedang merinci karcis — simpan rinciannya atau lepas karcisnya dulu, baru parkir', kabarAwas: true };
  if (!s.keranjang.length) return { kabar: 'Keranjang kosong — tidak ada yang diparkir', kabarAwas: true };
  // ikatan pesanan ikut diparkir (wzBekuKeranjang 17453) — kalau tidak, ia pindah ke pembeli berikutnya
  // pada = saat diparkir (putaran 25: daftar periksa kunci bulan menolak mengunci bulan yang masih punya nota parkir)
  // 39b no. 9: "buka kredit SEKALI" milik struk ini — ikut diparkir; keranjang berikutnya mulai tertutup KR1 lagi
  // B3: draf antar (alamat, ongkir, pengantar, bayar di tempat) milik struk ini — ikut diparkir
  const beku = { items: s.keranjang, pelanggan: s.pelanggan, cara: s.cara, uang: s.uang, potongan: s.potongan, pesananId: s.pesananId || null, tukar: s.tukar || null, pada: new Date(Date.now()).toISOString(), kreditDibuka: !!s.kreditDibuka, antar: s.antar || null };
  const antrean = s.antrean.filter((a) => a.id !== s.aktifId).concat([{ id: s.aktifId, beku }]);
  return { antrean, keranjang: [], pelanggan: '', cara: 'Tunai', uang: 0, potongan: 0, capTukar: false, ambilNanti: false, negoId: null, negoMinta: null, bonusMinta: null, negoAlasan: '', lembar: null, pesananId: null, tukar: null, penggantiTanya: null, kreditDibuka: false, antar: null,
    aktifId: s.idBerikut, idBerikut: s.idBerikut + 1, kabar: (s.pelanggan || 'Struk') + ' diparkir — stoknya tetap dipegang', kabarAwas: false };
}
export function pakaiAntrean(s, id) {
  const a = s.antrean.find((x) => x.id === id); if (!a) return {};
  // keranjang yang sedang jalan ikut diparkir dulu (tidak dibuang)
  const dasar = s.keranjang.length ? parkir(s) : { antrean: s.antrean };
  const antrean = dasar.antrean.filter((x) => x.id !== id);
  return Object.assign({}, dasar, { antrean, keranjang: a.beku.items, pelanggan: a.beku.pelanggan, cara: a.beku.cara, uang: a.beku.uang, potongan: a.beku.potongan,
    pesananId: a.beku.pesananId || null, tukar: a.beku.tukar || null, kreditDibuka: !!a.beku.kreditDibuka, antar: a.beku.antar || null, aktifId: id, lembar: null, kabar: (a.beku.pelanggan || 'Struk') + ' dibuka lagi', kabarAwas: false });
}
export function buangAntrean(s, id) { const a = s.antrean.find((x) => x.id === id); return { antrean: s.antrean.filter((x) => x.id !== id), kabar: 'Struk dibuang — stoknya bebas lagi' + (a && a.beku.pesananId ? '; ikatan pesanannya dilepas (pesanan tetap belum dibayar)' : '') + (a && a.beku.tukar ? '; ikatan TUKAR ikut dilepas — returnya BELUM tercatat' : '') }; }
// tinjauan no. 9: keranjang kosong + Pembeli lain = pembeli baru — buka kredit SEKALI milik pembeli tadi tidak ikut
export function pembeliLain(s) { return s.keranjang.length ? parkir(s) : { kabar: 'Keranjang sudah kosong', kreditDibuka: false }; }

// ---------- KERANJANG BERTAHAN SAAT HALAMAN DIMUAT ULANG (owner 7 Okt: "Ya, simpan di perangkat") ----------
// Disimpan di penyimpanan SESI peramban per AKUN (uid) + TANGGAL + TAB: keranjang, struk parkir (antrean), struk aktif, pelanggan, cara bayar, potongan, ikatan
// pesanan. TIDAK disimpan: ikatan tukar & karcis yang sedang dirinci (keranjangnya ikut tidak disimpan), nota terakhir, uang yang diterima, "buka kredit sekali".
// Dipulihkan saat layar Jual dipasang untuk akun yang sama di hari yang sama DI TAB YANG SAMA; dibersihkan begitu keranjang & parkir kosong (nota tercatat /
// dikosongkan) dan saat ganti orang. Penulisnya jual.js (dibungkus try/catch). Tinjauan 7 Okt — tiga penjaga supaya satu keranjang tidak tercatat dua kali:
//  1. NOTA YANG SEDANG DICATAT: sebelum dokumennya dikirim, simpanan diganti "sedang mencatat <trxId>" TANPA keranjang itu. Halaman dimuat ulang selagi menunggu
//     server (dokumennya sudah di antrean perangkat) → keranjang itu tidak dipulihkan, kabar menyuruh memeriksa Riwayat. Ditolak / gagal → simpanan biasa kembali.
//  2. TAB SALINAN: "Duplikat tab" menyalin penyimpanan sesi. Tiap tab punya tanda (id + "ditinggal" saat halaman ditutup / dimuat ulang dengan wajar); tanda yang
//     masih "dipakai" = salinan dari tab yang masih terbuka → id baru, simpanan tab asal tidak dipulihkan di sini (bacaTandaTab).
//  3. HARGA & MODAL: baris yang dipulihkan dibangun ulang dari katalog SEKARANG saat nota dicatat (periksaPulih), bukan cuma stoknya.
export const KUNCI_SIMPAN_KERANJANG = 'miqbal_jual_keranjang_v1';
export const KUNCI_TAB_KERANJANG = 'miqbal_jual_tab_v1';
export const BATAS_SIMPAN_KERANJANG = 200000;   // huruf JSON — lebih dari ini tidak disimpan (penyimpanan sesi dibagi semua layar)
/**
 * Isi simpanan untuk keadaan s (null = tidak ada yang perlu disimpan → simpanan dihapus). opsi = { tab (id tab ini), mencatat ({ trxId, ringkas } nota yang
 * sedang dikirim — keranjang aktif TIDAK disimpan, diganti penanda) }.
 */
export function susunSimpanKeranjang(s, uid, tanggal, opsi) {
  if (!uid || !tanggal) return null;
  const o = opsi || {};
  const m = o.mencatat && o.mencatat.trxId !== undefined && o.mencatat.trxId !== null ? { trxId: String(o.mencatat.trxId), ringkas: String(o.mencatat.ringkas || '').slice(0, 200) } : null;
  const aktifBoleh = !s.tukar && !s.karcis && !m;
  const keranjang = aktifBoleh ? (s.keranjang || []) : [];
  const antrean = (s.antrean || []).filter((a) => a && a.beku && !a.beku.tukar && Array.isArray(a.beku.items) && a.beku.items.length)
    .map((a) => ({ id: a.id, beku: Object.assign({}, a.beku, { uang: 0, kreditDibuka: false, tukar: null }) }));
  if (!keranjang.length && !antrean.length && !m) return null;
  const isi = { keranjang, antrean, aktifId: s.aktifId, idBerikut: s.idBerikut, urutBaris: s.urutBaris };
  if (keranjang.length) Object.assign(isi, { pelanggan: s.pelanggan || '', cara: s.cara || 'Tunai', potongan: s.potongan || 0, pesananId: s.pesananId || null, antar: s.antar || null });
  if (m) isi.mencatat = m;
  const v = { v: 1, uid: String(uid), tanggal: String(tanggal), tab: String(o.tab || ''), isi };
  return JSON.stringify(v).length > BATAS_SIMPAN_KERANJANG ? null : v;
}
/**
 * Web app layar penuh (iOS "Tambahkan ke Layar Utama": navigator.standalone, atau display-mode standalone) — tanpa tab peramban. SATU pemeriksa (audit P2): Jual
 * (tanda tab keranjang, lihat bacaTandaTab) dan Uang › Tutup buku (unduhan cadangan & arsip SUNGGUHAN ditolak — tutup-buku-logika.js bkTolakMandiri).
 * nav / win = navigator & window peramban (disuntikkan: logika ini tanpa DOM).
 */
export function webAppMandiri(nav, win) {
  try { return (!!nav && nav.standalone === true) || (!!win && typeof win.matchMedia === 'function' && !!win.matchMedia('(display-mode: standalone)').matches); } catch (e) { return false; }
}
/**
 * Tanda tab saat layar Jual dipasang. v = tanda tersimpan di penyimpanan sesi { id, ditinggal }: ditinggal = halaman tab ini ditutup / dimuat ulang dengan wajar
 * (pagehide) → tab yang SAMA, id dipertahankan. Tanda yang masih "dipakai" = penyimpanan sesi disalin dari tab yang masih terbuka (Duplikat tab), atau halaman tadi
 * mati tidak wajar → id BARU (simpanan tab asal tidak dipulihkan di sini). Tanpa tanda = tab baru. mandiri = web app layar penuh (Tambahkan ke Layar Utama):
 * tidak punya tab untuk digandakan, jadi tanda "dipakai" = halaman yang dimatikan sistem di latar (iOS) → tetap tab yang sama.
 */
export function bacaTandaTab(v, idBaru, mandiri) {
  const t = v && typeof v === 'object' && v.id ? v : null;
  const asal = !t ? 'baru' : t.ditinggal === true || mandiri === true ? 'muatUlang' : 'salinan';
  return { asal, id: asal === 'muatUlang' ? String(t.id) : String(idBaru) };
}
/** Patch pemulihan dari simpanan bila akun, tanggal & TAB sama dan layar belum memegang keranjang / parkir apa pun; selain itu null (tab lain: kabar saja). */
export function pulihSimpanKeranjang(simpanan, uid, tanggal, s, tab) {
  const v = simpanan; if (!v || v.v !== 1 || !uid || String(v.uid) !== String(uid) || String(v.tanggal) !== String(tanggal) || !v.isi) return null;
  if ((s.keranjang || []).length || (s.antrean || []).length) return null;
  if (String(v.tab || '') !== String(tab || '')) return { kabar: 'Keranjang yang tersimpan tidak dipulihkan di tab ini: tab ini salinan dari tab lain (atau halaman tadi tertutup tidak wajar) — supaya satu keranjang tidak tercatat dua kali. Lanjutkan di tab asalnya, atau masukkan barangnya lagi di sini.', kabarAwas: true };
  const i = v.isi; const daftar = (x) => (Array.isArray(x) ? x.filter((b) => b && b.trx && typeof b.trx === 'object') : []);
  const m = i.mencatat && typeof i.mencatat === 'object' && i.mencatat.trxId ? i.mencatat : null;
  const keranjang = m ? [] : daftar(i.keranjang); const antrean = (Array.isArray(i.antrean) ? i.antrean : []).filter((a) => a && a.beku && daftar(a.beku.items).length)
    .map((a) => ({ id: a.id, beku: Object.assign({}, a.beku, { items: daftar(a.beku.items), uang: 0, kreditDibuka: false, tukar: null }) }));
  if (!keranjang.length && !antrean.length && !m) return null;
  const angka = (x, cadang) => (Number.isFinite(Number(x)) && Number(x) > 0 ? Number(x) : cadang);
  const ids = antrean.map((a) => Number(a.id) || 0); const aktifId = angka(i.aktifId, 1); const idBerikut = Math.max(angka(i.idBerikut, 2), aktifId + 1, ids.length ? Math.max.apply(null, ids) + 1 : 0);
  const pulihPeriksa = keranjang.concat(antrean.reduce((a, x) => a.concat(x.beku.items), [])).map((b) => String(b.id));
  const parkirTeks = antrean.length ? antrean.length + ' struk parkir' : '';
  let kabar, kabarAwas = false;
  if (m) {
    const ringkas = m.ringkas ? ' (' + String(m.ringkas) + ')' : '';
    const sudah = ambilPenjualanSemua().some((p) => String(p.trxId) === String(m.trxId));
    kabar = (sudah ? 'Nota yang sedang dicatat saat halaman dimuat ulang SUDAH tercatat' + ringkas + ' — keranjangnya tidak dipulihkan supaya tidak tercatat dua kali'
      : 'Halaman dimuat ulang saat nota sedang dicatat' + ringkas + ' — keranjang itu TIDAK dipulihkan supaya tidak tercatat dua kali. Periksa Riwayat dulu: kalau notanya belum ada, masukkan barangnya lagi')
      + (parkirTeks ? ' · ' + parkirTeks + ' dipulihkan' : '');
    kabarAwas = !sudah;
  } else kabar = 'Keranjang dipulihkan sesudah halaman dimuat ulang: ' + (keranjang.length ? keranjang.length + ' barang' : 'keranjang kosong') + (parkirTeks ? ' · ' + parkirTeks : '') + ' — stok, harga & modal diperiksa lagi dengan katalog sekarang saat nota dicatat';
  return { keranjang, antrean, aktifId, idBerikut, urutBaris: angka(i.urutBaris, keranjang.length), pelanggan: keranjang.length ? String(i.pelanggan || '') : '', cara: keranjang.length ? bakuCaraBayar(i.cara || 'Tunai') : 'Tunai',
    potongan: keranjang.length ? Math.max(0, Math.round(Number(i.potongan) || 0)) : 0, pesananId: keranjang.length ? (i.pesananId || null) : null, uang: 0, kreditDibuka: false, lembar: null, pulihPeriksa,
    antar: keranjang.length && i.antar && typeof i.antar === 'object' ? i.antar : null,
    kabar, kabarAwas };
}
// uang yang dibayar pembeli untuk satu baris — berubah = nota DITAHAN supaya kasir melihat totalnya lagi
const UANG_BARIS = ['hargaAsli', 'hargaSatuan', 'hargaTotal', 'nilaiBarangPengganti', 'negoStatus'];
/**
 * Tinjauan 7 Okt: baris keranjang yang DIPULIHKAN (s.pulihPeriksa) dibangun ulang dari katalog SEKARANG (bangunUlang + negoUlang — rumus yang sama dengan ubah
 * jumlah / bonus) sebelum nota dicatat. Harga katalog, harga baris, total, atau status nego berubah → { tolak, perbarui } (keranjang diganti hasil bangun ulang,
 * uang diterima dikosongkan supaya diperiksa lagi); nego yang tidak sah lagi dilepas ke harga katalog dan DISEBUT. Cuma modal yang berubah → { keranjang } (dipakai
 * diam-diam: modal tidak ditagih ke pembeli). Barang yang tidak ada lagi di rak → { tolak }. Tidak ada baris pulihan → null.
 */
export function periksaPulih(s) {
  const tanda = {}; (s.pulihPeriksa || []).forEach((id) => { tanda[String(id)] = 1; });
  if (!(s.keranjang || []).some((b) => tanda[String(b.id)])) return null;
  const ubah = [], hilang = [];
  const keranjang = s.keranjang.map((b) => {
    if (!tanda[String(b.id)]) return b;
    const chip = chipDariBaris(b.trx); const dasar = chip ? bangunUlang(b, chip, b.trx.jumlah, s) : null;
    if (!dasar) { hilang.push(b.trx.label); return b; }
    let nu = negoUlang(s, dasar, b.id); let lepas = '';
    let lp = 'nego'; if (nu.tolak) { lepas = nu.tolak; const L2 = lepasTakSah(s, b, chip, b.id); lp = L2.lepas; nu = { trx: L2.trx }; }
    const t = nu.trx; if (!t) { hilang.push(b.trx.label); return b; }
    if (UANG_BARIS.some((k) => String(b.trx[k]) !== String(t[k]))) {
      ubah.push(b.trx.label + (b.trx.hargaSatuan !== t.hargaSatuan ? ' ' + RP(b.trx.hargaSatuan) + ' → ' + RP(t.hargaSatuan) + '/' + t.satuan : ' (katalog ' + RP(b.trx.hargaAsli) + ' → ' + RP(t.hargaAsli) + ', harga ' + RP(t.hargaSatuan) + '/' + t.satuan + ' tetap)')
        + (lepas ? ' — ' + lp + ' dilepas: ' + lepas : ''));
    }
    return { id: b.id, trx: t };
  });
  if (hilang.length) return { tolak: hilang.join(', ') + ' tidak ada lagi di rak sekarang (harga & modalnya tidak terbaca) — hapus barisnya lalu masukkan barangnya lagi' };
  if (!ubah.length) return { keranjang };
  const sisa = (s.pulihPeriksa || []).filter((id) => !s.keranjang.some((b) => String(b.id) === String(id)));
  return { tolak: 'Harga berubah sejak keranjang disimpan: ' + ubah.join('; ') + ' — keranjang sudah memakai katalog sekarang; periksa totalnya lalu terima uangnya lagi', perbarui: { keranjang, uang: 0, pulihPeriksa: sisa } };
}

/** B1: keterangan harga pembeli ini untuk layar Jual → null (eceran) atau { nama, teks }. */
export function tingkatPembeli(nama, kini) {
  const T = htTingkatOrang(nama); const nK = htPapanKhusus(nama, hariIniIso(kini)).filter((x) => x.keadaan === 'berlaku').length; if (!T && !nK) return null;
  return { nama: T ? T.nama : 'khusus', teks: (T ? (T.potKg > 0 ? 'eceran − ' + RP(T.potKg) + '/kg' : 'potongan tingkat masih Rp0 — sama dengan eceran') : 'tanpa tingkat') + (nK ? ' · ' + nK + ' harga khusus berlaku' : '') };
}
/**
 * B1 (owner 16 Nov 2026): PEMBELI diganti (pilih nama, tanpa nama, benang, pesanan) → patch keadaan. Baris yang sudah di keranjang dibangun ulang dengan
 * harga pelanggan yang baru (tingkat / harga khusus / eceran); nego dihitung ulang di atas harga barunya — yang tidak sah lagi dilepas dan disebut.
 * Uang yang sudah diterima dikosongkan kalau ada harga yang berubah (totalnya berubah).
 */
export function gantiPelanggan(s, nama) {
  const nm = String(nama || '').trim(); const patch = { pelanggan: nm, capTukar: false };   // cap langganan: tanda hadiah melekat pada pembeli yang ditandai
  // B3: alamat antar yang masih kosong diisi dari kartu pembeli yang baru dipilih
  if (s.antar && !String(s.antar.alamat || '').trim()) { const al = ajDrafBaru(nm).alamat; if (al) patch.antar = Object.assign({}, s.antar, { alamat: al }); }
  if (!(s.keranjang || []).length) return patch;
  const s2 = Object.assign({}, s, { pelanggan: nm }); const ubah = [];
  const keranjang = s.keranjang.map((b) => {
    const chip = chipDariBaris(b.trx); const dasar = chip ? bangunUlang(b, chip, b.trx.jumlah, s2) : null; if (!dasar) return b;
    let nu = negoUlang(s2, dasar, b.id); let lepas = '';
    if (nu.tolak) { const L2 = lepasTakSah(s2, b, chip, b.id); lepas = L2.lepas; nu = { trx: L2.trx }; }
    const t = nu.trx; if (!t) return b;
    if (t.hargaSatuan !== b.trx.hargaSatuan || t.hargaTotal !== b.trx.hargaTotal || (b.trx.bonusUnit || 0) !== (t.bonusUnit || 0)) ubah.push(b.trx.label + ' ' + RP(b.trx.hargaSatuan) + ' → ' + RP(t.hargaSatuan) + '/' + t.satuan + (lepas ? ' (' + lepas + ' dilepas)' : ''));
    return { id: b.id, trx: t };
  });
  if (!ubah.length) return Object.assign(patch, { keranjang });
  const T = htTingkatOrang(nm);
  return Object.assign(patch, { keranjang, uang: 0, kabar: 'Harga ikut pembeli ' + (nm ? nm + (T ? ' (harga ' + T.nama + ')' : '') : 'tanpa nama (eceran)') + ': ' + ubah.join('; '), kabarAwas: false });
}

// ---------- GANTI ORANG (putaran 23c, owner 24 Sep): keranjang TIDAK boleh terbawa ke akun berikutnya ----------
/** Baris yang belum disimpan = keranjang yang sedang jalan + keranjang yang diparkir. */
export function barisBelumDisimpan(s) {
  const aktif = (s.keranjang || []).length;
  const parkir = (s.antrean || []).filter((a) => a.id !== s.aktifId).reduce((n, a) => n + (((a.beku || {}).items) || []).length, 0);
  return { aktif, parkir, total: aktif + parkir };
}
export const kalimatKeranjangKeluar = (n) => 'Keranjang berisi ' + n + ' baris belum disimpan — simpan atau kosongkan?';
// putaran 23d: isian Jual SELAIN keranjang — pesanan yang sedang diketik, retur (tanpa/dengan nota), repack, setelan struk/wadah yang terbuka, karcis yang dirinci, tukar
// owner 7 Okt (JS2-C): alasan nego di bawah modal & alasan owner menolak permintaan nego = isian ketik juga
const ISIAN_JUAL_LAIN = ['psNama', 'psIsi', 'psAlamat', 'psNilai', 'aturStruk', 'aturWadah', 'karcis', 'kcBatal', 'bnBuka', 'tukar', 'namaRepack', 'rpWadah', 'rpLembar', 'rpUpah', 'setengahHarga',
  'rtNotaId', 'rtAlasan', 'rtNominal', 'rtAlasanTimpa', 'rtBarang', 'rtSelisih', 'rtPengganti', 'negoAlasan', 'ngAlasanTolak', 'ajTerima', 'ajAlasan', 'ajSetor', 'psDraf', 'psBuka', 'psDp', 'psAlasan', 'psJumlah', 'gpBuka', 'lbAtur', 'abIsi', 'abCatatan'];   // 27 Nov 2026: ketikan serah barang titipan   // 26 Nov 2026: draf Atur label (owner)   // B3: isian Antar · B4: isian Pesanan · 24 Nov: ganti pembeli
export function adaIsianLain(s) { const a = keadaanAwal(); return ISIAN_JUAL_LAIN.some((k) => JSON.stringify(s[k] === undefined ? null : s[k]) !== JSON.stringify(a[k] === undefined ? null : a[k])); }
/** Keadaan Jual untuk orang berikutnya: keranjang, parkir, nama pembeli, potongan, retur tukar, karcis, pesanan, isian — dibuang semua; yang tinggal cuma
 *  "sekarang" (mode cadangan). Kunci yang tidak ada di keadaanAwal ikut dikosongkan. Cermin keranjang di lapisan data (stok yang dipegang) ikut dilepas. */
export function keadaanOrangBerikutnya(s) {
  const baru = Object.assign(keadaanAwal(), { sekarang: (s && s.sekarang) || null });
  Object.keys(s || {}).forEach((k) => { if (!(k in baru)) baru[k] = undefined; });
  sinkronKeranjang(baru);
  return baru;
}

// ---------- pesanan: BUKAN uang sampai dicatat jual (G5, 21 Agu) ----------
export function daftarPesanan(saring) {
  const k = kunciPelanggan(saring);
  return ambilPesanan().slice().sort((a, b) => String(b.id).localeCompare(String(a.id)))
    .filter((p) => pesananBelumTuntas(p) && (!k || kunciPelanggan(p.namaPelanggan) === k))
    .map((p) => ({ id: String(p.id), nama: p.namaPelanggan || '', isi: poBarisSah(p.baris).length ? poIsiTeks(p.baris) : (p.isi || ''), alamat: p.alamat || '', nilai: p.nilaiPerkiraan || 0, status: p.status || 'dipesan', tanggal: p.tanggal || '', jam: p.jam || '' }));
}
export function ambilPesananDoc(id) { return ambilPesanan().find((p) => String(p.id) === String(id)) || null; }
/**
 * Keadaan uang nota sebuah pesanan yang sudah JADI NOTA (owner 18 Nov 2026): { lunas, kata, sisa, tanggal }. Tunai / QRIS / transfer = LUNAS; bayar di
 * tempat = sisa tagihan surat jalannya (antar-logika, sama dengan daftar Antar); bon = bagian sisa buku bon yang jatuh ke baris-baris nota itu (fkRincian —
 * sama dengan rincian "belum lunas" di layar Bon). Nota tidak ditemukan / dibatalkan = tidak lunas, katanya menyebut itu.
 */
export function uangNotaPesanan(ps, hariIso) {
  const trx = String((ps && ps.trxIdJual) || ''); if (!trx) return { lunas: false, kata: 'belum jadi nota', sisa: 0, tanggal: '' };
  const baris = (ambilPenjualanSemua() || []).filter((p) => String(p.trxId || '') === trx && !p.dibatalkan);
  if (!baris.length) return { lunas: false, kata: 'notanya tidak ditemukan', sisa: 0, tanggal: '' };
  const tanggal = baris[0].tanggal || ''; const lunas = { lunas: true, kata: 'LUNAS', sisa: 0, tanggal };
  if (baris.some((p) => p.bayarDiTempat)) {
    const sj = ajUntukNota(trx).filter((x) => x.status !== 'batal')[0]; const K = sj ? ajKeadaan(sj, hariIso) : null;
    if (K && K.sisaTagih > 0) return { lunas: false, kata: (K.lewatHari ? 'BON (bayar di tempat lewat hari) — sisa ' : 'BAYAR DI TEMPAT — belum setor ') + RP(K.sisaTagih), sisa: K.sisaTagih, tanggal };
    if (K) return lunas;
  }
  if (baris.every((p) => caraBayarKunci(p) !== 'kredit')) return lunas;
  const kunci = kunciPelanggan(baris[0].namaPelanggan); const d = hitungPiutang().find((x) => x.kunci === kunci); const id = {}; baris.forEach((p) => { id[String(p.id)] = 1; });
  const sisa = Math.round(d ? fkRincian(d).filter((x) => id[String(x.idTrx)]).reduce((a, x) => a + (Number(x.sisa) || 0), 0) : 0);
  return sisa > 0 ? { lunas: false, kata: 'BON — sisa ' + RP(sisa), sisa, tanggal } : lunas;
}
/** Pesanan yang sudah JADI NOTA untuk lembar Pesanan: semua yang uangnya belum masuk + yang lunas 30 hari terakhir (tanggal nota), terbaru dulu, ≤ 20. */
export function daftarPesananJadiNota(saring, hariIso) {
  const k = kunciPelanggan(saring); const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(hariIso || ''));
  const batas = m ? new Date(Date.UTC(+m[1], +m[2] - 1, +m[3] - 30)).toISOString().slice(0, 10) : '';
  return ambilPesanan().filter((p) => p && p.status === 'dibayar' && p.trxIdJual && (!k || kunciPelanggan(p.namaPelanggan) === k))
    .map((p) => ({ id: String(p.id), nama: p.namaPelanggan || '', isi: p.isi || '', alamat: p.alamat || '', uang: uangNotaPesanan(p, hariIso) }))
    .filter((o) => !o.uang.lunas || String(o.uang.tanggal || '') >= batas)
    .sort((a, b) => String(b.uang.tanggal).localeCompare(String(a.uang.tanggal)) || b.id.localeCompare(a.id)).slice(0, 20);
}
/** Pesanan baru — bentuk simpanPesanan() index.html 16224. */
export function susunPesananBaru(s, w) {
  const nama = String(s.psNama || '').trim(); const isi = String(s.psIsi || '').trim();
  if (!nama) return { tolak: 'Isi nama pemesannya' };
  if (!isi) return { tolak: 'Isi pesanannya apa' };
  const data = { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, namaPelanggan: nama, isi, alamat: String(s.psAlamat || '').trim(),
    nilaiPerkiraan: angkaRupiah(s.psNilai), status: 'dipesan', trxIdJual: null, riwayatStatus: [{ status: 'dipesan', pada: w.kini }] };
  return { dokumen: [{ koleksi: 'pesanan', data }], patch: { psNama: '', psIsi: '', psAlamat: '', psNilai: '', kabar: 'Pesanan ' + nama + ' dicatat — belum uang, belum stok; jadi NOTA begitu notanya dicatat (lunas kalau dibayar penuh; bon / bayar di tempat lunas setelah uangnya masuk)', kabarAwas: false } };
}
function pesananGanti(ps, status, w, trxId) {
  const d = Object.assign({}, ps, { status, riwayatStatus: (ps.riwayatStatus || []).concat([{ status, pada: w.kini }]) });
  if (trxId !== undefined) d.trxIdJual = trxId;
  return { koleksi: 'pesanan', data: d };
}
/** dipesan → diantar (majukanPesanan 16243); JADI NOTA (data 'dibayar') hanya lewat catat jual. */
export function susunPesananAntar(id, w) {
  const ps = ambilPesananDoc(id); if (!ps) return { tolak: 'Pesanan tidak ditemukan' };
  if (ps.status !== 'dipesan') return { tolak: 'Pesanan ini sudah ' + (STATUS_PESANAN[ps.status] || ps.status) };
  return { dokumen: [pesananGanti(ps, 'diantar', w)], patch: { kabar: 'Pesanan ' + ps.namaPelanggan + ' → DIANTAR. Uang & stok baru bergerak saat notanya dicatat.', kabarAwas: false } };
}
/** B4: batal lewat pesanan-logika (uang muka → pilih jadi saldo / dikembalikan owner). Tanpa uang muka bentuknya sama dengan dulu. */
export function susunPesananBatal(id, w, pilihan, alasan, opsi) {
  const ps = ambilPesananDoc(id); if (!ps) return { tolak: 'Pesanan tidak ditemukan' };
  if (!pesananBelumTuntas(ps)) return { tolak: 'Pesanan ini sudah ' + (STATUS_PESANAN[ps.status] || ps.status) };
  return poSusunBatal(ps, pilihan, alasan, w, opsi);
}
/** Ikat keranjang ke pesanan (catatJualPesanan 16284): nama ikut, begitu nota dicatat pesanan JADI NOTA. */
export function ikatPesanan(s, id) {
  const ps = ambilPesananDoc(id); if (!ps || !pesananBelumTuntas(ps)) return { kabar: 'Pesanan itu sudah tuntas atau tidak ada', kabarAwas: true };
  if (s.tukar) return { kabar: 'Keranjang sedang terikat TUKAR (' + s.tukar.ringkas + '). Catat notanya atau batal tukar dulu, baru catat jual pesanan.', kabarAwas: true };
  const g = gantiPelanggan(s, String(ps.namaPelanggan || '').trim());   // B1: harga ikut tingkat pemesan
  const dasar = { pesananId: String(ps.id), lembar: null };
  // B4 (owner 18 Nov 2026): pesanan dari katalog mengisi keranjang KOSONG sendiri (harga pembeli itu, stok diperiksa seperti ketukan biasa); yang tidak bisa
  // dimasukkan disebut. Keranjang yang sudah berisi tidak ditambah (barangnya bisa dobel).
  const baris = poBarisSah(ps.baris); const isiTeks = baris.length ? poIsiTeks(baris) : (ps.isi || '');
  const um = poUangMuka(ps.id).total; const kataUm = um > 0 ? ' · uang muka ' + RP(um) + ' dipotong dari totalnya' : '';
  if (baris.length && !(s.keranjang || []).length) {
    let s2 = Object.assign({}, s, g, dasar); const rak = susunRak(s2); const gagal = [];
    baris.forEach((b) => {
      const chip = poChipCocok(rak, b); if (!chip) { gagal.push(b.nama + ' tidak ada di rak (harga / stoknya kosong)'); return; }
      const p = masukkan(Object.assign({}, s2, { pilih: chip, ketik: '' }), b.jumlah);
      if (p && p.keranjang) s2 = Object.assign({}, s2, p); else gagal.push(b.nama + ': ' + ((p && p.kabar) || 'tidak bisa dimasukkan'));
    });
    const masuk = s2.keranjang.length;
    return Object.assign(g, dasar, { keranjang: s2.keranjang, urutBaris: s2.urutBaris, pilih: null, ketik: '', uang: 0,
      kabar: 'Pesanan ' + ps.namaPelanggan + ': ' + masuk + ' dari ' + baris.length + ' barang masuk keranjang' + kataUm + (gagal.length ? '. BELUM MASUK — ' + gagal.join('; ') + ' (masukkan sendiri / ubah jumlahnya)' : '') + '. Periksa lalu catat notanya — pesanan otomatis JADI NOTA.',
      kabarAwas: gagal.length > 0 });
  }
  return Object.assign(g, dasar, { kabar: 'Susun keranjang untuk pesanan ' + ps.namaPelanggan + ' (' + isiTeks + ')' + kataUm + ' — begitu notanya dicatat, pesanan otomatis JADI NOTA'
    + (baris.length && (s.keranjang || []).length ? '. Keranjang sudah berisi, barang pesanan TIDAK ditambahkan sendiri' : '') + (g.kabar ? '. ' + g.kabar : ''), kabarAwas: false });
}
export function lepasPesanan(s) { return { pesananId: null, kabar: 'Ikatan pesanan dilepas — barang di keranjang tetap, pesanan tetap belum jadi nota' }; }

// ---------- bayar ----------
export function pilihCara(s, cara) {
  const c = bakuCaraBayar(cara); const p = { cara: c, uang: 0, kabar: '' };
  if (s.antar && s.antar.cod && c !== 'Kredit') p.antar = Object.assign({}, s.antar, { cod: false });   // B3: pilih Tunai / QRIS / Transfer = bukan bayar di tempat lagi
  return p;
}
export function tambahUang(s, pecahan) { return { uang: (s.uang || 0) + pecahan }; }
export function uangPas(s) { return { uang: hitungTagihan(s).perlu }; }
export function uangKetik(s) { const n = angkaKetik(s.ketik); return n > 0 ? { uang: n, ketik: '' } : {}; }

/** KR1 murni (tanpa pintu owner / persetujuan) — sama dengan wzKreditTerkunci() index.html; B2: batas = angka owner di kartu, kosong = rumus. null = boleh. */
export function kunciKr1(nama, totalKredit) {
  const info = fkInfoKredit(nama);   // siap 2027 (owner 7 Okt, A7): 90 hari menyeberang tutup buku lewat ringkasan tahun lalu (kreditLintas di dalamnya)
  if (!info || !info.ada) return 'Isi nama pelanggan untuk penjualan kredit.';
  const HB = fkHentiBon(nama); if (HB) return fkHentiBonTeks(nama, HB) + '.';   // paket P7 (owner 27 Nov 2026, A108): bon dihentikan owner — sebelum batas & syarat
  if (!info.terdaftar) return nama + ' belum terdaftar di buku Pelanggan — kredit dimatikan (KR1). Isi ciri, catatan, atau rute di kartunya dulu.';
  // owner 26 Nov 2026 (A101): syarat bon baru — batas kredit yang diisi owner di kartu = lolos (owner sudah memutuskan orangnya)
  if (info.sumber !== 'owner') { const Y = fkSyaratBon(nama, hariIniIso(new Date(Date.now()))); if (Y) return fkSyaratBonTeks(nama, Y) + '.'; }
  if (info.batas <= 0) return 'Belum ada riwayat belanja — batas kredit belum terbentuk (KR1).';
  if (info.sisa + totalKredit > info.batas) return 'Melewati batas kredit ' + RP(info.batas) + ' (bon ' + RP(info.sisa) + ' + nota ini ' + RP(totalKredit) + ')' + (info.sumber === 'owner' ? ' — batas ' + fkSumberBatas(info) : '') + '.';
  return stopBon(nama);
}
/** STOP BON (owner 24 Nov 2026): bon tertua yang belum lunas sudah lewat N hari (Pelanggan › Atur, 0 = mati) → bon baru ditahan. null = boleh.
 *  Hitungannya satu tempat: faktur-logika fkStopBon (papan owner memakai yang sama). */
export function stopBon(nama) { const S = fkStopBon(nama); return S ? fkStopBonTeks(nama, S) + ' — bon baru ditahan sampai dibayar.' : null; }
/** KR1 — null = boleh. Pintu: owner membuka sekali (kreditDibuka), atau persetujuan owner atas permintaan bon (B2: hari ini, nominal ≥ bon nota ini, belum dipakai). */
export function alasanKunciKredit(s, totalKredit) {
  const nama = String(s.pelanggan || '').trim();
  if (!nama) return 'Isi nama pelanggan untuk penjualan kredit.';
  if (s.kreditDibuka) return null;   // owner membuka kredit sekali untuk nota ini (jejaknya kreditDibukaOwner)
  const k = kunciKr1(nama, totalKredit); if (!k) return null;
  return fkSetujuUntuk(null, nama, totalKredit, hariIniIso(s.sekarang || new Date())) ? null : k;
}
/** Bon yang kena KR1 untuk keranjang ini: nota bon = total, bayar kurang = kekurangannya (B2, owner 17 Nov: ikut batas). 0 = tidak ada bon. */
export function bonKeranjang(s, t0) {
  if (s.antar && s.antar.cod) return 0;   // B3: bayar di tempat bebas batas hari itu
  const t = t0 || hitungTagihan(s);
  if (!(t.muka > 0)) return s.cara === 'Kredit' ? t.total : t.sisaJadiBon ? t.kurang : 0;
  // B4: dengan uang muka — utang BARU = bagian yang tidak tertutup DP & uang sekarang; yang tertutup penuh tidak kena KR1. DP sudah ada di sisa buku orang
  // itu (mesin), KR1 membaca sisa ≥ 0 → yang dibawa = kenaikan utang akhir yang sesungguhnya
  const baru = s.cara === 'Kredit' ? t.total - t.muka : t.kurang; if (!(baru > 0)) return 0;
  const r = hitungPiutang().find((x) => x.kunci === kunciPelanggan(s.pelanggan)); const sisa = r ? Number(r.sisa) || 0 : 0;
  return Math.max(0, Math.max(0, sisa + t.muka + baru) - Math.max(0, sisa));
}
/** B4 (owner 18 Nov 2026): uang muka pesanan yang diikat ke keranjang ini → { dp, nama, id }; 0 kalau tidak terikat / tukar / pesanan sudah tuntas. */
export function uangMukaKeranjang(s) {
  if (!s || !s.pesananId || s.tukar) return { dp: 0, nama: '', id: '' };
  const ps = ambilPesananDoc(s.pesananId); if (!ps || !pesananBelumTuntas(ps)) return { dp: 0, nama: '', id: '' };
  return { dp: poUangMuka(ps.id).total, nama: String(ps.namaPelanggan || '').trim(), id: String(ps.id) };
}
/** Id persetujuan owner yang DIPAKAI nota ini (ditulis ke baris: kreditSetujuId) — hanya kalau KR1 memang menahan dan pintu owner tidak dipakai. */
export function setujuDipakai(s, nominalBon, tanggal) {
  const nama = String(s.pelanggan || '').trim(); if (!nama || s.kreditDibuka || !(nominalBon > 0) || !kunciKr1(nama, nominalBon)) return null;
  const m = fkSetujuUntuk(null, nama, nominalBon, tanggal); return m ? String(m.id) : null;
}
/** Stok dicek ULANG saat mencatat (bisa berubah sejak dimasukkan): baris pertama yang melampaui langit-langit. */
export function periksaStokKeranjang(s) {
  for (const b of s.keranjang) {
    const chip = chipDariBaris(b.trx); if (!chip) continue;
    const maks = maksTanpaBaris(s, b.id, chip);
    if (maks !== null && butuhStok(b.trx) > maks) return b.trx.label + ': yang bebas dijual tinggal ' + tulisJumlah(maks, chip) + ', di keranjang ' + tulisJumlah(butuhStok(b.trx), chip) + (b.trx.bonusUnit ? ' (termasuk bonus)' : '');
    // wadah yang ditanggung toko di baris repack juga memakai buku kantong
    if (b.trx.kemasanRepack) { const bebas = bebasWadah(b.trx.kemasanRepack, wadahDipegang(b.trx.kemasanRepack, b.id)); if (bebas !== null && (b.trx.jumlahKemasanRepackDipakai || 0) > bebas) return b.trx.label + ': wadah yang ditanggung toko (' + b.trx.jumlahKemasanRepackDipakai + ' lembar) melebihi buku kantong ' + bebas + ' lembar'; }
  }
  return '';
}
// PUTARAN 31b (keputusan owner 28 Sep, docs/peta-jual-tandai-cocok.md §6): "jual dulu, tandai untuk dicocokkan". Pemeriksaan ulang stok TIDAK berubah;
// kalau gagal dan yang masuk OWNER, ketukan kedua mencatat nota apa adanya: baris yang melampaui buku diberi kolom `perluCocokkan: true` + `selisihKg`,
// buku dibiarkan minus. Tanda tuntas = Cocokkan nama itu bertanggal ≥ tanggal nota. Akun staf tetap ditahan.
const kgTembus = (t, chip, sel) => (chip.jalur === 'karung' ? sel * (chip.berat || Number(t.beratKarungAcuan) || 50) : chip.jalur === 'kemasan' ? sel * (Number(t.ukuranKemasan) || 0) : chip.jalur === 'literan' ? sel * rasioMerk(t.merkSumber || chip.kunci) : sel);
/** Baris keranjang yang melampaui langit-langit buku (bukan kantong repack), dengan selisih dalam satuan chip dan kg. */
export function barisTembus(s) {
  const out = [];
  s.keranjang.forEach((b, i) => {
    const chip = chipDariBaris(b.trx); if (!chip) return; const maks = maksTanpaBaris(s, b.id, chip); const butuh = butuhStok(b.trx);
    if (maks === null || butuh <= maks) return;
    // 39b no. 14 (J3): dua baris satu buku sama-sama "melampaui" (tiap baris dibanding buku dikurangi baris lain) — kekurangannya dibagi SEKALI: baris
    // sebelumnya memakai buku lebih dulu, baris ini menanggung sisanya (0 = tidak diberi tanda). Kalimat pemeriksaan ulang tetap dari `maks`.
    const maksUrut = maksSebelum(s, i, chip); const sel = Math.max(0, Math.round((butuh - (maksUrut === null ? maks : maksUrut)) * 100) / 100);
    // tinjauan T2: literan dari wadah campuran — yang kurang adalah BUKU merek asal tertentu (bukan pecahan pertama); nama & kg dari situ (sama dengan pecahItemsWadah)
    const kp = b.trx.dariWadah && Array.isArray(b.trx.pecahan) && b.trx.pecahan.length > 1 ? kurangPecahan(b.trx.pecahan, s.keranjang.slice(0, i)) : null;
    out.push({ id: b.id, label: b.trx.label, kunci: chip.kunci, nama: kp && kp.length ? kp.map((x) => x.merk).join(' + ') : b.trx.jenis === 'kemasan' ? String(b.trx.namaProduk) + ' ' + String(b.trx.ukuranKemasan).replace('.', ',') + ' kg' : String(b.trx.merkSumber || chip.kunci), jalur: chip.jalur, maks, butuh, selisih: sel,
      selisihKg: kp && kp.length ? Math.round(kp.reduce((a, x) => a + x.kg, 0) * 100) / 100 : Math.round(kgTembus(b.trx, chip, sel) * 100) / 100,
      teks: b.trx.label + ': yang bebas dijual tinggal ' + tulisJumlah(maks, chip) + ', di keranjang ' + tulisJumlah(butuh, chip) + (b.trx.bonusUnit ? ' (termasuk bonus)' : '') });
  });
  return out;
}
/** Kekurangan BUKU per merek asal satu literan wadah campuran: bagian − buku yang tersisa sesudah baris-baris sebelumnya (karung / literan / pecahan) — 39b no. 14. */
function kurangPecahan(pecahan, sebelum) {
  const stok = hitungStokKarungPerMerk(); const pakai = {};
  (sebelum || []).forEach((b) => { const t = b.trx || {}; if (t.dariWadah && Array.isArray(t.pecahan)) t.pecahan.forEach((x) => { pakai[x.merk] = (pakai[x.merk] || 0) + (Number(x.kg) || 0); }); else if (t.merkSumber) pakai[t.merkSumber] = (pakai[t.merkSumber] || 0) + (Number(t.totalKg) || 0); });
  return pecahan.map((x) => ({ merk: x.merk, kg: Math.round(Math.max(0, Math.min(x.kg, x.kg - Math.max(0, ((stok[x.merk] || {}).sisaKg || 0) - (pakai[x.merk] || 0)))) * 100) / 100 })).filter((x) => x.kg > 0.004);
}
/** Langit-langit chip bila hanya baris-baris SEBELUM baris ke-i yang ada di keranjang (untuk membagi kekurangan satu buku sekali — 39b no. 14). */
function maksSebelum(s, i, chip) {
  const lain = Object.assign({}, s, { keranjang: s.keranjang.slice(0, i) }); sinkronKeranjang(lain);
  const maks = maksUntuk(chip); sinkronKeranjang(s);
  return maks;
}
const kgTeks = (n) => String(Math.round(n * 10) / 10).replace('.', ',') + ' kg';
// 39b no. 27: pertanyaan "jual dulu, tandai" milik keranjang & buku SAAT ditanya. Ketukan kedua hanya sah untuk daftar yang sama (baris · nama · kg);
// patch yang mengganti keranjang (tambah, hapus, ubah, nego, bonus, parkir, buka struk lain, karcis) membuang pertanyaannya.
const sidikTembus = (d) => (d || []).filter((t) => t.selisihKg > 0.004).map((t) => t.id + '|' + t.nama + '|' + t.selisihKg).join(';');
export function lepasTembusBasi(s, patch) {
  return patch && typeof patch === 'object' && patch.keranjang && patch.keranjang !== s.keranjang && !('tembusTanya' in patch) ? Object.assign({}, patch, { tembusTanya: null }) : patch;
}
/** Nota bertanda `perluCocokkan` yang belum tuntas: belum ada cocokkan nama itu bertanggal ≥ tanggal nota (karung/literan/repack: penyesuaianStok bukan rework; kemasan: penyesuaianKemasan). */
export function notaTembusBelumCocok() { return ingatPerVersi('jlNotaTembus', notaTembusHitung); }
function notaTembusHitung() {
  const PS = ambilPenyesuaianStok().filter((q) => !q.dariRework); const PK = ambilPenyesuaianKemasan(); const out = [];
  ambilPenjualan().forEach((p) => { if (!p.perluCocokkan) return; const tgl = String(p.tanggal || '');
    const nama = p.jenis === 'kemasan' ? String(p.namaProduk) + ' ' + String(p.ukuranKemasan).replace('.', ',') + ' kg' : String(p.merkSumber || '');
    const tuntas = p.jenis === 'kemasan' ? PK.some((q) => String(q.namaProduk) === String(p.namaProduk) && Number(q.ukuranKemasan) === Number(p.ukuranKemasan) && String(q.tanggal || '') >= tgl) : PS.some((q) => String(q.merk) === String(p.merkSumber) && String(q.tanggal || '') >= tgl);
    if (!tuntas) out.push({ id: p.id, trxId: p.trxId, tanggal: tgl, jam: String(p.jam || ''), nama, jenis: p.jenis, selisihKg: Number(p.selisihKg) || 0, namaPelanggan: String(p.namaPelanggan || '') }); });
  // putaran 39 (owner d): pindah buku isi ulang / aktivasi wadah yang ditandai "untuk dicocokkan" (buku merek asal minus) ikut di daftar yang sama — satu pita, satu kartu
  wbPindahTembusBelumCocok().forEach((x) => out.push(Object.assign({}, x, { trxId: 'takar' + x.id })));   // trxId di belakang: yang dari wadah kosong, jangan menimpa
  const per = {}; out.forEach((x) => { per[x.nama] = per[x.nama] || { nama: x.nama, kg: 0, n: 0 }; per[x.nama].kg = Math.round((per[x.nama].kg + x.selisihKg) * 100) / 100; per[x.nama].n += 1; });
  const nama = Object.keys(per).sort((a, b) => a.localeCompare(b)).map((k) => per[k]);
  const trx = {}; out.forEach((x) => { trx[String(x.trxId)] = 1; });
  return { baris: out.sort((a, b) => String(a.tanggal + a.jam).localeCompare(String(b.tanggal + b.jam))), nama, n: Object.keys(trx).length, ringkas: nama.map((x) => x.nama + ' ' + kgTeks(x.kg)).join(', ') };
}
/** Alasan nota belum bisa dicatat — '' kalau sah. */
export function alasanTolak(s) {
  if (s.karcis) return 'Keranjang ini sedang merinci karcis — pakai SIMPAN RINCIAN (atau lepas karcisnya)';
  if (!s.keranjang.length) return 'Keranjang kosong';
  const lewat = alasanBatasBaris(s, s.keranjang.length) || alasanBatasDokumen(s, s.keranjang); if (lewat) return lewat;   // keranjang dari antrean / ulangi nota juga tertangkap di sini
  const t = hitungTagihan(s);
  const nama = kunciPelanggan(s.pelanggan);
  if (s.tukar && s.tukar.susulanReturId) {   // PUTARAN 20: susulan pengganti tukar yatim (tkCekSusulan, tkLebihSusulanBoleh)
    if (s.cara === 'Kredit') return 'Susulan tukar tidak bisa BON — uangnya sudah diterima saat tukar';
    if (t.uang > 0 && t.uang < t.total) return 'Susulan tukar tidak bisa dibayar sebagian';
    const cek = cekSusulan(s.tukar.susulanReturId, t.subtotal - t.potongan, !!s.tukar.yakinLebih); if (cek) return cek;
  } else if (s.tukar) {   // simpanKeranjangJual 19103–19123
    if (s.cara === 'Kredit') return 'Tukar tidak bisa dicatat BON — barangnya dibayar dengan barang yang kembali, bukan dengan utang. Pilih Tunai atau QRIS.';
    if (t.bersih < 0) return 'Nilai retur ' + RP(t.kredit) + ' lebih besar dari keranjang pengganti ' + RP(t.subtotal - t.potongan) + ' — tambah barang, atau batal tukar lalu catat sebagai uang kembali';
    if (t.uang > 0 && t.uang < t.total) return 'Tukar tidak bisa dibayar sebagian: diterima ' + RP(t.uang) + ', yang harus dibayar ' + RP(t.total);
    const cek = cekDrafTukar(s.tukar.returDraf); if (cek) return cek;
  }
  // B3 (owner 18 Nov 2026): nota yang diantar — draf antar sah dulu (ongkir, pengantar, bayar di tempat = bon bernama)
  const tolakAntar = ajAlasanTolak(s); if (tolakAntar) return tolakAntar;
  // B4 (owner 18 Nov 2026): uang muka atas nama pemesan — nota yang memotongnya wajib atas nama yang sama (bon & DP satu buku)
  if (s.pesananId && s.tukar && poUangMuka(s.pesananId).total > 0) return 'Pesanan ini punya uang muka — tidak bisa dicatat sebagai TUKAR. Batal tukar dulu.';
  const UM = uangMukaKeranjang(s);
  if (UM.dp > 0 && kunciPelanggan(s.pelanggan) !== kunciPelanggan(UM.nama)) return 'Pesanan ini punya uang muka ' + RP(UM.dp) + ' atas nama ' + UM.nama + ' — nama pembelinya harus ' + UM.nama;
  if (s.cara === 'Kredit' && !nama) return 'Bon harus ada nama pembelinya';
  if (t.sisaJadiBon && !nama) return 'Uangnya kurang ' + RP(t.kurang) + ' — sisanya jadi bon, pilih nama pembelinya dulu';
  if (s.cara === 'Tunai' && t.uang <= 0 && t.perlu > 0) return 'Ketuk uang yang diterima (atau PAS)';
  // B3: bayar di tempat BEBAS batas kredit hari itu (keputusan owner 18 Nov) — belum disetor sampai tutup hari = peringatan merah atas nama pengantar
  // B4: bagian yang tertutup uang muka bukan utang baru (bonKeranjang)
  if (s.cara === 'Kredit' && !(s.antar && s.antar.cod)) { const nb = bonKeranjang(s, t); const k = nb > 0 ? alasanKunciKredit(s, nb) : null; if (k) return k; }
  // B2 (owner 17 Nov 2026): bayar kurang yang sisanya jadi bon IKUT KR1 / batas kredit — dulu lolos (celah KR1 bayar-kurang-Rp1.000)
  if (s.cara !== 'Kredit' && t.sisaJadiBon) { const nb = bonKeranjang(s, t); const k = nb > 0 ? alasanKunciKredit(s, nb) : null; if (k) return 'Uangnya kurang ' + RP(t.kurang) + ' (jadi bon): ' + k; }
  if (s.pesananId) { const ps = ambilPesananDoc(s.pesananId); if (!ps || !pesananBelumTuntas(ps)) return 'Pesanan yang diikat sudah tuntas/tidak ada — lepas ikatannya dulu'; }
  return '';
}

/**
 * Susun dokumen nota — bentuk & urutan angka PERSIS simpanKeranjangJual() index.html:
 *   potongan proporsional (sisa ke baris terakhir) → pembulatan melekat ke baris terakhir bernilai →
 *   uang kurang: semua baris KREDIT + satu pelunasan piutang sebesar uang yang diterima →
 *   literan berkantong: dokumen stokBahanLiteran {id: id+1, tipe 'pakai'}.
 * w = { tanggal, jam, idUnik } supaya bisa diuji tanpa jam dinding.
 */
export function susunNotaDokumen(s, w) {
  const items = pecahItemsWadah(s.keranjang.map((b) => Object.assign({}, b.trx)), s);   // putaran 27: satu takaran wadah → baris internal per merek asal
  const nama = String(s.pelanggan || '').trim();
  const dilayani = String(s.dilayani || '').trim().slice(0, 40);   // owner 17 Nov: dilayaniOleh = yang melayani (struk); oleh tetap = yang mencatat (jejak)
  const subtotal = items.reduce((a, t) => a + t.hargaTotal, 0);
  const pot = Math.max(0, Math.round(s.potongan || 0));
  const potDipakai = Math.min(pot, subtotal);
  const totalSetelahPot = subtotal - potDipakai;
  let cara = bakuCaraBayar(s.cara); const caraAsli = cara;
  const tk = s.tukar || null; const kreditTukar = tk ? Math.round(tk.kredit || 0) : 0;
  // B3 (owner 18 Nov 2026): ongkir antar — sesudah potongan, sebelum pembulatan; bayar di tempat = bon sementara (tanpa uang diterima)
  const antar = s.antar && !tk ? s.antar : null; const ongkir = antar ? ajOngkir(antar) : 0;
  if (antar && antar.cod) cara = 'Kredit';
  const bulatNota = bulatKeranjang(Object.assign({}, s, { cara }), totalSetelahPot - kreditTukar + ongkir);   // atas SELISIH BERSIH bila tukar; susulan gabung punya rumusnya sendiri
  const tagihan = totalSetelahPot - kreditTukar + ongkir + bulatNota;
  let bayarSebagian = 0;
  const uang = cara === 'Tunai' ? Math.round(s.uang || 0) : 0;
  // B4 (owner 18 Nov 2026): UANG MUKA pesanan yang diikat — nota jadi BON sebesar totalnya, yang dibayar sekarang (tunai / QRIS) = total − DP lewat satu
  // pelunasan saat beli; DP (pelunasan sebelumnya ber-untukPesanan) menutup sisanya. Mesin beku membaca semuanya apa adanya: omzet = nota, kas = DP dulu +
  // uang sekarang, sisa bon orang itu kembali seperti sebelum DP. Bayar di tempat: tagihan surat jalan = total − DP.
  const UM = tk ? { dp: 0, nama: '', id: '' } : uangMukaKeranjang(s); const muka = Math.min(UM.dp, Math.max(0, tagihan)); let kembaliMuka = 0;
  if (muka > 0) {
    const perlu = tagihan - muka;
    if (!(antar && antar.cod)) { if (cara === 'Tunai') { bayarSebagian = Math.min(uang, perlu); kembaliMuka = Math.max(0, uang - perlu); } else if (cara === 'QRIS' || cara === 'Transfer') bayarSebagian = perlu; }
    cara = 'Kredit';
  } else if (cara !== 'Kredit' && uang > 0 && uang < tagihan) { bayarSebagian = uang; cara = 'Kredit'; }
  const psIkat = s.pesananId ? ambilPesananDoc(s.pesananId) : null; const noPO = psIkat && pesananBelumTuntas(psIkat) ? String(psIkat.noPO || '').trim() : '';
  let terpakai = 0;
  items.forEach((t, i) => {
    const bagian = i === items.length - 1 ? potDipakai - terpakai : Math.min(t.hargaTotal, Math.round(potDipakai * t.hargaTotal / (subtotal || 1)));
    terpakai += bagian;
    if (bagian > 0) { t.potonganTransaksi = bagian; t.hargaTotal -= bagian; }
  });
  // B3: ongkir MELEKAT di satu baris (kolom ongkirAntar, ikut hargaTotal — pola upahRepack): kas, bon, laba & pajak dibaca mesin beku apa adanya; Laporan
  // per merek, nilai retur, struk & riwayat memisahkannya lewat kolom itu (antar-logika.js)
  if (ongkir > 0) { const ip = ajBarisPembawa(items); if (ip >= 0) { items[ip].ongkirAntar = ongkir; items[ip].hargaTotal += ongkir; } }
  if (bulatNota > 0) { for (let i = items.length - 1; i >= 0; i--) { if (items[i].hargaTotal > 0) { items[i].pembulatan = bulatNota; items[i].hargaTotal += bulatNota; break; } } }
  const totalBayar = items.reduce((a, t) => a + t.hargaTotal, 0);
  const trxId = w.idUnik();
  // B2 (owner 17 Nov 2026): faktur & persetujuan bon — dihitung SEKALI per nota, sesudah cara akhirnya diketahui (bayar kurang = Kredit)
  const faktur = fkKolomNota(nama, cara, w.tanggal, w.kodePerangkat);
  const nBonKr1 = muka > 0 ? bonKeranjang(s) : bayarSebagian > 0 ? totalBayar - bayarSebagian : totalBayar;
  const setujuId = cara === 'Kredit' && !tk && !(antar && antar.cod) && nBonKr1 > 0 ? setujuDipakai(s, nBonKr1, w.tanggal) : null;
  const noSJ = antar ? ajNomorBaru(w.tanggal, w.kodePerangkat) : '';
  const dokumen = []; let tolakPecah = ''; const takaranPertama = {};
  items.forEach((t) => {
    const d = Object.assign({}, t);
    KOLOM_LAYAR_BARIS.forEach((k) => { delete d[k]; });
    // putaran 27 (Bagian 4): ½ karung — 1 × 50 kg dipecah jadi 2 × 25 kg (penyusun Adukan) di kiriman yang sama; modal baris = modal 25 kg hasil pecahan
    if (t.setengahDari) { const pc = skPecah(t, w); if (pc.tolak) tolakPecah = tolakPecah || pc.tolak; else { d.dariSetengah = pc.idProduksi; d.hppTotalSaatJual = Math.round(pc.hppPerUnit); pc.dokumen.forEach((x) => dokumen.push(x)); } }
    d.id = w.idUnik(); d.trxId = trxId; d.tanggal = w.tanggal; d.jam = w.jam; d.caraBayar = cara; d.namaPelanggan = nama;
    if (dilayani) d.dilayaniOleh = dilayani;
    if (t._takaran) d.takaranId = takaranPertama[t._takaran] || (takaranPertama[t._takaran] = String(d.id));   // pengikat baris internal satu takaran (struk menggabung)
    d.hargaAsliSatuan = t.hargaAsli;                                   // harga daftar sebelum tawar (kebal riwayat)
    if (t.nego) d.negoSelisih = t.hargaSatuan - t.hargaAsli;          // jejak tawar (NG1)
    if (tk) d.tukarReturId = String(tk.susulanReturId || tk.returDraf.id);   // tautan ke retur tukarnya (19175); susulan menunjuk retur yatim yang sudah ada
    if (cara === 'Kredit' && s.kreditDibuka) d.kreditDibukaOwner = true;
    if (setujuId) d.kreditSetujuId = setujuId;   // B2: nota bon yang lewat batas atas persetujuan owner
    if (faktur) Object.assign(d, faktur);   // B2: nota bon pelanggan usaha = faktur (noFaktur, jatuhTempo, tempoHari)
    if (noSJ) { d.noSJ = noSJ; if (antar.cod) d.bayarDiTempat = true; }   // B3: nota yang diantar (semua baris) · bayar di tempat = bon sementara
    if (noPO) d.noPO = noPO;   // B4: nomor PO dari pelanggan (semua baris — struk, faktur, surat jalan, riwayat membacanya)
    if (s.capTukar && nama) d.capDitukar = 1;   // owner 26 Nov 2026 (cap langganan): hadiah cap diberikan di nota ini (cap-logika menghitung per nota)
    if (muka > 0 && !dokumen.some((x) => x.koleksi === 'penjualan')) d.uangMukaPesanan = muka;   // B4: baris pertama membawa DP yang dipotong (struk)
    if (uang > 0 && cara === 'Tunai') { d.uangDiterima = uang; d.kembalian = Math.max(0, uang - (totalBayar - kreditTukar)); }
    dokumen.push({ koleksi: 'penjualan', data: d });
    if (d.kemasanLiteran && d.jumlahKemasanLiteranDipakai > 0) {
      dokumen.push({ koleksi: 'stokBahanLiteran', data: { id: d.id + 1, tipe: 'pakai', jenis: d.kemasanLiteran, jumlah: d.jumlahKemasanLiteranDipakai,
        hargaTotal: 0, tanggal: w.tanggal, catatan: 'Otomatis dari penjualan literan id ' + d.id } });
    }
    // PUTARAN 15: wadah yang DIJUAL memotong buku kantong/karung bekas (pola yang sama: dokumen pakai id+1 di koleksi bahannya)
    if (d.jenis === 'wadah' && d.jenisWadah && d.jumlahUnit > 0) {
      dokumen.push({ koleksi: koleksiWadah(d.jenisWadah), data: { id: d.id + 1, tipe: 'pakai', jenis: d.jenisWadah, jumlah: d.jumlahUnit,
        hargaTotal: 0, tanggal: w.tanggal, catatan: 'Dijual sebagai barang di nota id ' + d.id } });
    }
    // wadah yang DITANGGUNG toko pada repack: biayanya sudah di hppTotalSaatJual baris repack, bukunya dipotong di sini
    if (d.kemasanRepack && d.jumlahKemasanRepackDipakai > 0) {
      dokumen.push({ koleksi: koleksiWadah(d.kemasanRepack), data: { id: d.id + 1, tipe: 'pakai', jenis: d.kemasanRepack, jumlah: d.jumlahKemasanRepackDipakai,
        hargaTotal: 0, tanggal: w.tanggal, catatan: 'Otomatis dari repack id ' + d.id + ' (wadah ditanggung toko)' } });
    }
  });
  // B3: SURAT JALAN lahir dalam batch yang sama dengan notanya (nota tanpa surat jalan / surat jalan tanpa nota tidak pernah setengah jadi)
  let suratJalan = null;
  if (noSJ) {
    // paket tanggal janji (owner 27 Nov 2026): janji sampai = isian Antar, atau tanggal kirim pesanan yang diikat, atau hari itu
    const psJanji = s.pesananId ? ambilPesananDoc(s.pesananId) : null;
    suratJalan = ajDokumenSJ(s, w, { trxId, nama, total: totalBayar, ongkir, noFaktur: faktur ? faktur.noFaktur : '', keranjang: s.keranjang, noSJ, uangMuka: muka, noPO, janji: ajJanjiAntar(s.antar, psJanji && psJanji.tanggalKirim, w.tanggal).tanggal });
    dokumen.push({ koleksi: 'suratJalan', data: suratJalan });
  }
  let piutangId = null;
  if (bayarSebagian > 0) {
    piutangId = w.idUnik();
    const pb = { id: piutangId, tipe: 'bayar', namaPelanggan: nama, nominal: bayarSebagian, tanggal: w.tanggal, jam: w.jam,
      caraBayar: caraAsli, dicatatDi: 'sistem', notaTrxId: String(trxId), catatan: 'Dibayar langsung saat beli — sisa ' + RP(totalBayar - bayarSebagian) + (muka > 0 ? ' ditutup uang muka pesanan' : ' jadi piutang') };   // audit 39b no. 8: struk menemukan uang yang diterima lewat notaTrxId
    // B4: pelunasan nota pesanan ber-DP menunjuk pesanannya (faktur-logika: menutup baris nota itu, bukan bon tertua) + uang tunai yang diterima & kembaliannya
    if (muka > 0) { pb.untukPesanan = UM.id; if (caraAsli === 'Tunai') { pb.uangDiterima = uang; pb.kembalian = kembaliMuka; } }
    dokumen.push({ koleksi: 'piutangMutasi', data: pb });
  }
  // RETUR TUKAR lahir BERSAMA penjualan penggantinya — satu batch (index.html menulis penjualan dulu lalu retur, dijaga jurnal
  // localStorage kalau halaman mati di antaranya; di sini keduanya masuk atau tidak sama sekali). Bentuk: 19165.
  let retur = null;
  if (tk && !tk.susulanReturId) {
    const rd = Object.assign({}, tk.returDraf, { tanggal: w.tanggal, jam: w.jam, penjualanPenggantiTrxId: String(trxId),
      hitunganTukarSistem: { pengganti: totalSetelahPot, kredit: kreditTukar, bersih: totalSetelahPot - kreditTukar, pembulatan: bulatNota, caraBayar: cara, dibayarPembeli: tagihan, dikembalikanToko: 0 } });
    dokumen.push({ koleksi: 'retur', data: capModalKembali(rd) });
    if (rd.kondisi === 'tidak_utuh') dokumen.push(dokumenKarantina(rd));
    retur = { id: rd.id, karantina: rd.kondisi === 'tidak_utuh' };
  }
  // PESANAN yang diikat ikut JADI NOTA (data 'dibayar') dalam satu tulisan (tutupPesananDariJual 16272 menulisnya terpisah sesudah nota — di sini satu batch)
  let pesanan = null;
  if (s.pesananId) {
    const ps = ambilPesananDoc(s.pesananId);
    if (ps && pesananBelumTuntas(ps)) { dokumen.push(pesananGanti(ps, 'dibayar', w, trxId)); pesanan = { id: String(ps.id), statusSebelum: ps.status || 'dipesan', nama: ps.namaPelanggan || '' }; }
  }
  // owner 26 Nov 2026 (karcis ambil nanti, rules v23): karung & kemasan nota ini DITITIP di toko — nota, stok & uang seperti biasa (keputusan owner: stok
  // berkurang saat bayar); catatan titipnya (ambil-logika) ikut kiriman yang SAMA, jadi nota & titipannya masuk atau tidak sama sekali. Nota yang diantar tidak dititip.
  const isiTitip = s.ambilNanti && !antar ? abIsiTitip(dokumen.filter((x) => x.koleksi === 'penjualan').map((x) => x.data)) : [];
  if (isiTitip.length) dokumen.push(abSusunTitip(trxId, nama, isiTitip, w));
  const nPengganti = items.filter((t) => t.penggantiRetur).length;
  const nBarang = items.filter((t, i) => !t._takaran || items.findIndex((x) => x._takaran === t._takaran) === i).length;   // satu takaran wadah = satu barang
  const ket = [nBarang + ' barang · ' + RP(totalBayar)];
  if (nPengganti) ket.push(nPengganti + ' pengganti retur Rp0');
  const lembarWadah = items.reduce((a, t) => a + (t.jenis === 'wadah' ? (t.jumlahUnit || 0) : 0), 0); if (lembarWadah) ket.push(lembarWadah + ' lembar wadah dijual');
  const tanggung = items.reduce((a, t) => a + (t.jumlahKemasanRepackDipakai || 0), 0); if (tanggung) ket.push(tanggung + ' lembar wadah ditanggung toko');
  const upahSemua = items.reduce((a, t) => a + (t.upahRepack || 0), 0); if (upahSemua) ket.push('upah repack ' + RP(upahSemua));
  if (potDipakai > 0) ket.push('potongan ' + RP(potDipakai));
  if (bulatNota > 0) ket.push('dibulatkan +' + RP(bulatNota));
  if (muka > 0) ket.push('uang muka ' + RP(muka) + ' dipotong' + (bayarSebagian > 0 ? ' · dibayar sekarang ' + RP(bayarSebagian) + (kembaliMuka > 0 ? ' (kembalian ' + RP(kembaliMuka) + ')' : '') : '')
    + (totalBayar - muka - bayarSebagian > 0 ? ' · BON ' + RP(totalBayar - muka - bayarSebagian) + ' atas nama ' + nama : ' · LUNAS') + (UM.dp > muka ? ' · sisa uang muka ' + RP(UM.dp - muka) + ' jadi saldo ' + nama : ''));
  else if (bayarSebagian > 0) ket.push('dibayar ' + RP(bayarSebagian) + ' · BON ' + RP(totalBayar - bayarSebagian) + ' atas nama ' + nama);
  else if (cara === 'Kredit') ket.push('BON atas nama ' + nama);
  else if (uang > totalBayar - kreditTukar) ket.push('kembalian ' + RP(uang - (totalBayar - kreditTukar)));
  if (tk && tk.susulanReturId) ket.push(tk.ringkas + ' — dicatat penuh, retur tidak ditulis lagi'); else if (tk) ket.push('TUKAR: barang kembali ' + RP(kreditTukar) + ' · pembeli bayar ' + RP(tagihan));
  if (pesanan) ket.push('pesanan ' + pesanan.nama + ' JADI NOTA · ' + (s.antar && s.antar.cod ? 'bayar di tempat — lunas setelah uangnya pulang' : muka > 0 && totalBayar - muka - bayarSebagian <= 0 ? 'LUNAS (uang muka + bayar sekarang)' : cara === 'Kredit' ? (bayarSebagian > 0 ? 'sisanya bon' : 'bon') + ' — lunas setelah dibayar' : 'LUNAS'));
  const nSetengah = items.filter((t) => t.setengahDari).length; if (nSetengah) ket.push(nSetengah + ' × ½ karung (dipecah dari 50 kg)');
  if (isiTitip.length) ket.push('DITITIP di toko · ' + isiTitip.length + ' barang diambil nanti dengan struk ini');
  if (suratJalan) ket.push('DIANTAR · surat jalan ' + suratJalan.noSJ + (ongkir ? ' · ongkir ' + RP(ongkir) : ' · tanpa ongkir') + (suratJalan.pengantar ? ' · ' + suratJalan.pengantar : '') + (antar.cod ? ' · BAYAR DI TEMPAT ' + RP(totalBayar) : ''));
  return { tolak: tolakPecah, dokumen, trxId, totalBayar, tagihan, bulatNota, potDipakai, bayarSebagian, cara, ringkas: ket.join(' · '), uangMuka: muka, kembaliMuka,
    idPenjualan: dokumen.filter((x) => x.koleksi === 'penjualan').map((x) => x.data.id), piutangId, pesanan, retur, suratJalan: suratJalan ? { id: suratJalan.id, noSJ: suratJalan.noSJ } : null, titip: isiTitip.length > 0 };
}

/**
 * putaran 27 (Bagian 5): tiap baris literan WADAH dipecah jadi baris internal SATU PER MEREK ASAL menurut komposisi wadah SAAT DICATAT (baris sebelumnya di
 * nota ini & struk yang diparkir ikut dikurangi): kg & liter & rupiah dibagi sebanding kg, sisa pembulatan ke baris terakhir (Σ persis); modal tiap baris =
 * kg × modal merek asalnya; kantong literan hanya di baris pertama. Nama tampil tetap nama wadah (namaProduk), dariWadah = wadah, _takaran = pengikat sementara.
 * Baris lain dikembalikan apa adanya. Dipakai nota Jual dan rinci karcis kasir.
 */
export function pecahItemsWadah(items, s) {
  const out = []; const stok = hitungStokKarungPerMerk(); const sudah = []; const antrean = (s && s.antrean) || []; const pakai = {};
  items.forEach((t, i) => {
    if (!(t.jenis === 'literan' && t.dariWadah)) {
      // Tahap 6 (owner 25 Nov 2026): kg PASTI nota karung utuh = berat asli karung yang keluar berikutnya dari buku (karung kedatangan terlama dulu), sesudah
      // baris nota ini yang lebih dulu. Buku tanpa kedatangan ikut timbang tidak disentuh (byte-sama). Modal FIFO di bawah membaca kg baru ini.
      if (t.jenis === 'karung' && t.merkSumber && baAda(t.merkSumber)) { const kg = baKgKarung(t.merkSumber, Number(t.beratKarungAcuan) || 50, Number(t.jumlahKarung) || 0, pakai[t.merkSumber] || 0);
        if (Math.abs(kg - (Number(t.totalKg) || 0)) > 0.0001) { const st0 = stok[t.merkSumber]; t = Object.assign({}, t, { totalKg: kg }); if (!st0 || st0.metode !== 'fifo') t.hppTotalSaatJual = Math.round(((st0 && st0.hppTerakhirPerKg) || 0) * kg); } }
      out.push(t); if (t.merkSumber) pakai[t.merkSumber] = (pakai[t.merkSumber] || 0) + (Number(t.totalKg) || 0); return; }
    const pc = wbPecah(t.dariWadah, t.totalKg || 0, { keranjang: sudah, antrean }); const bag = pc.bagian.length ? pc.bagian : [{ merk: wbMerkCadangan(t.dariWadah), kg: t.totalKg || 0 }];
    const kgTot = bag.reduce((a, x) => a + x.kg, 0) || 1; const n = bag.length; let rp = 0, lt = 0, nb = 0;
    // 39b no. 14 (J4): tanda "jual dulu, tandai untuk dicocokkan" di literan wadah campuran — kekurangannya jatuh ke merek asal yang bukunya MEMANG kurang
    // (bagian > buku yang tersisa sesudah baris nota sebelumnya), Σ = kekurangan baris; tidak ada yang kurang di buku → ke merek yang bukunya paling tipis.
    // Dulu tanda & selisihKg penuh disalin ke tiap merek asal: pita & kartu Gudang menagih merek yang tidak kurang.
    const kurangM = {}; if (t.perluCocokkan && n > 1) { const sisa = (m) => ((stok[m] || {}).sisaKg || 0) - (pakai[m] || 0); const sel = Number(t.selisihKg) || 0;
      bag.forEach((x) => { kurangM[x.merk] = Math.max(0, Math.min(x.kg, x.kg - Math.max(0, sisa(x.merk)))); });
      const tot = Object.keys(kurangM).reduce((a, m) => a + kurangM[m], 0);
      if (tot < 0.005) { const tipis = bag.slice().sort((a, b) => (sisa(a.merk) - a.kg) - (sisa(b.merk) - b.kg))[0]; Object.keys(kurangM).forEach((m) => { kurangM[m] = 0; }); kurangM[tipis.merk] = sel; }
      else bag.forEach((x) => { kurangM[x.merk] = Math.round(kurangM[x.merk] * 100) / 100; }); }   // tinjauan T1: kekurangan BUKU sebenarnya, tidak dibesarkan ke selisih liter wadah
    bag.forEach((x, k) => { const akhir = k === n - 1; const r = Object.assign({}, t);
      r.merkSumber = x.merk; r.totalKg = x.kg;
      r.hargaTotal = akhir ? t.hargaTotal - rp : Math.round(t.hargaTotal * x.kg / kgTot); rp += r.hargaTotal;
      r.jumlahLiter = akhir ? Math.round((t.jumlahLiter - lt) * 1000) / 1000 : Math.round(t.jumlahLiter * x.kg / kgTot * 1000) / 1000; lt += r.jumlahLiter;
      if (t.nilaiBarangPengganti !== undefined) { r.nilaiBarangPengganti = akhir ? t.nilaiBarangPengganti - nb : Math.round(t.nilaiBarangPengganti * x.kg / kgTot); nb += r.nilaiBarangPengganti; }
      r.hppTotalSaatJual = Math.round(x.kg * modalRataPerKg(stok[x.merk])) + (k === 0 ? (t.biayaKemasanLiteran || 0) : 0);   // wadah campuran = rata-rata (owner 9 Okt)
      if (k > 0) { delete r.kemasanLiteran; delete r.biayaKemasanLiteran; delete r.jumlahKemasanLiteranDipakai; }
      r._takaran = 't' + i;
      if (t.perluCocokkan && n > 1) { if (kurangM[x.merk] > 0.004) r.selisihKg = kurangM[x.merk]; else { delete r.perluCocokkan; delete r.selisihKg; } }
      pakai[x.merk] = (pakai[x.merk] || 0) + x.kg;
      out.push(r); });
    sudah.push({ trx: { jenis: 'literan', dariWadah: t.dariWadah, pecahan: bag } });
  });
  // modal FIFO (owner 9 Okt 2026, saklar aturanToko/catatStok.modalFifoMulai): baris karung / literan langsung / repack dari merek KARUNG = modal kedatangan
  // TERLAMA yang masih ada (mesin/modal-fifo.js); dua baris merek sama di satu nota mengambil berurutan. Wadah (kunci 'Wadah …' & pecahan wadah model lama)
  // tetap rata-rata. Saklar mati → angka bangunBaris apa adanya. Kantong literan & wadah repack tetap ditambahkan seperti di bangunBaris.
  const fifoAmbil = {};
  out.forEach((r) => {
    const st = stok[r.merkSumber]; if (!st || st.metode !== 'fifo' || r.dariWadah || ['karung', 'literan', 'repacking'].indexOf(r.jenis) < 0) return;
    const kg = Number(r.totalKg) || 0;
    r.hppTotalSaatJual = Math.round(hppKeluar(st, kg, fifoAmbil[r.merkSumber])) + (r.biayaKemasanLiteran || 0) + (r.biayaKemasanRepack || 0);
    fifoAmbil[r.merkSumber] = (fifoAmbil[r.merkSumber] || 0) + kg;
  });
  return out;
}
/** Jam dinding untuk mencatat (dipisah supaya uji bisa memberi jam tetap). */
let _idTerakhir = 0;
/** Id unik yang MENAIK: dalam satu milidetik pecahan acaknya bisa membalik urutan baris — struk & riwayat mengurutkan baris nota menurut id. */
export function idUnikMenaik() { let v = Date.now() + Math.random(); if (v <= _idTerakhir) v = _idTerakhir + 0.001; _idTerakhir = v; return v; }
export function waktuSekarang(d) {
  d = d || new Date();
  return { tanggal: hariIniIso(d), jam: d.toTimeString().slice(0, 5), kini: new Date().toISOString(), idUnik: idUnikMenaik };
}

/** Siapkan pencatatan: {tolak} atau {dokumen, patch, ringkas}. Menulisnya urusan layar (lewat toko.tulisDokumen). */
export function simpanNota(s0, w) {
  // tinjauan 7 Okt: baris yang dipulihkan sesudah halaman dimuat ulang dibangun ulang dari katalog sekarang SEBELUM apa pun (uang, stok) diperiksa
  const pp = periksaPulih(s0); if (pp && pp.tolak) return { tolak: pp.tolak, perbarui: pp.perbarui || null };
  const s = pp ? Object.assign({}, s0, { keranjang: pp.keranjang }) : s0;
  const tolak0 = alasanTolak(s); if (tolak0) return { tolak: tolak0 };
  const stok = periksaStokKeranjang(s); let tembus = [];   // pemeriksaan ulang TIDAK berubah (31b)
  if (stok) {
    tembus = s.tembusBoleh ? barisTembus(s) : [];
    if (!tembus.length || tembus[0].teks !== stok) return { tolak: stok };   // staf, atau masalahnya bukan langit-langit buku (kantong repack)
    const basi = s.tembusYakin && sidikTembus(tembus) !== sidikTembus(s.tembusTanya);   // 39b no. 27: keranjang / buku berubah sejak ditanya → tanya ulang
    if (!s.tembusYakin || basi) return { tolak: (basi ? 'Berubah sejak ditanyakan — ' : '') + stok + '. Buku ' + tembus.filter((t) => t.selisihKg > 0.004).map((t) => t.nama + ' kurang ' + kgTeks(t.selisihKg)).join(', ') + ' — jual dulu, tandai untuk dicocokkan? Buku dibiarkan minus sampai dicocokkan', perluTembus: tembus.filter((t) => t.selisihKg > 0.004) };
  }
  const ids = {}; tembus.forEach((t) => { if (t.selisihKg > 0.004) ids[t.id] = t; });   // baris yang kekurangannya sudah ditanggung baris lain tidak ditandai
  const s2 = tembus.length ? Object.assign({}, s, { keranjang: s.keranjang.map((b) => (ids[b.id] ? Object.assign({}, b, { trx: Object.assign({}, b.trx, { perluCocokkan: true, selisihKg: ids[b.id].selisihKg }) }) : b)) }) : s;
  const n = susunNotaDokumen(s2, w || waktuSekarang(s.sekarang || undefined));
  if (n.tolak) return { tolak: n.tolak };
  const patch = { keranjang: [], pelanggan: '', cara: 'Tunai', uang: 0, potongan: 0, capTukar: false, ambilNanti: false, negoId: null, negoMinta: null, bonusMinta: null, negoAlasan: '', lembar: null, ketik: '', kreditDibuka: false, pesananId: null, penggantiTanya: null, tukar: null, tembusTanya: null, tembusYakin: false, antar: null,
    pulihPeriksa: (s.pulihPeriksa || []).filter((id) => !s.keranjang.some((b) => String(b.id) === String(id))),
    notaTerakhir: { trxId: n.trxId, idPenjualan: n.idPenjualan, piutangId: n.piutangId, pesanan: n.pesanan, retur: n.retur, pada: Date.now(), ringkas: n.ringkas, nama: String(s.pelanggan || '').trim() },
    kabar: 'Tersimpan — ' + n.ringkas + (tembus.length ? ' · TEMBUS STOK, tandai dicocokkan: ' + tembus.filter((t) => t.selisihKg > 0.004).map((t) => t.nama + ' ' + kgTeks(t.selisihKg)).join(', ') : ''), kabarAwas: false };
  return { dokumen: n.dokumen, patch, ringkas: n.ringkas, nota: n, tembus };
}

/** Batalkan nota barusan: tiap baris ditandai dibatalkan (tidak dihapus, seperti mulaiBatalkanTrx live); kantong literan, pelunasan sebagian, dan status pesanan dipulihkan. */
export function susunPembatalan(notaTerakhir, alasan, w) {
  if (!notaTerakhir) return null;
  const ids = notaTerakhir.idPenjualan.map(String);
  const baris = ambilPenjualanSemua().filter((p) => ids.indexOf(String(p.id)) >= 0 && !p.dibatalkan);
  if (!baris.length) return null;
  // audit 39b no. 37 tinjauan U37-U1: barang nota ini sudah kembali lewat retur nota bon → tidak dibatalkan (retur & mutasi retur tetap tinggal, bon jadi minus)
  const tolakRb = tolakBatalReturBon(baris.map((p) => p.id)); if (tolakRb) return { tolak: tolakRb };
  const kini = (w && w.kini) || new Date().toISOString();
  const dokumen = baris.map((p) => ({ koleksi: 'penjualan', data: Object.assign({}, p, { dibatalkan: true, alasanKoreksi: alasan || 'Diurungkan dari sistem baru', dikoreksiPada: kini, dibatalkanPada: kini }) }));
  const hapus = baris.filter((p) => p.jenis === 'literan' && p.kemasanLiteran).map((p) => ({ koleksi: 'stokBahanLiteran', id: p.id + 1 }));
  // wadah yang dijual / ditanggung toko: dokumen pakai id+1 ikut dicabut supaya buku kantongnya pulih
  baris.forEach((p) => { if (p.jenis === 'wadah' && p.jenisWadah) hapus.push({ koleksi: koleksiWadah(p.jenisWadah), id: p.id + 1 }); if (p.kemasanRepack && p.jumlahKemasanRepackDipakai > 0) hapus.push({ koleksi: koleksiWadah(p.kemasanRepack), id: p.id + 1 }); });
  [].concat(notaTerakhir.piutangId || []).forEach((id) => hapus.push({ koleksi: 'piutangMutasi', id }));   // owner 17 Nov: Riwayat menyusun ulang tautan dari data — pelunasan saat beli bisa lebih dari satu
  skHapusPemecah(baris).forEach((x) => hapus.push(x));   // putaran 27: ½ karung — pemecah 50 → 2 × 25 ikut dicabut bila sisanya belum terpakai
  // nota TUKAR: retur (+ karantina) lahir bersama nota ini, jadi ikut dicabut — kalau tidak, barang tercatat kembali tanpa penggantinya
  if (notaTerakhir.retur) { hapus.push({ koleksi: 'retur', id: notaTerakhir.retur.id }); if (notaTerakhir.retur.karantina) hapus.push({ koleksi: 'karantina', id: notaTerakhir.retur.id }); }
  if (notaTerakhir.pesanan) {
    const ps = ambilPesananDoc(notaTerakhir.pesanan.id);
    if (ps && ps.status === 'dibayar' && String(ps.trxIdJual) === String(notaTerakhir.trxId)) dokumen.push(pesananGanti(ps, notaTerakhir.pesanan.statusSebelum, { kini }, null));
  }
  // B3: surat jalan nota ini ikut batal (dokumennya tetap, berjejak — nomornya tidak dipakai ulang)
  ajBatalUntukNota(notaTerakhir.trxId, { kini }).forEach((x) => dokumen.push(x));
  return { dokumen, hapus, jumlah: baris.length };
}
export const BATAS_URUNGKAN_DETIK = 90;

// ---------- tukar: retur yang diikat ke keranjang ----------
/** Ikat draf retur tukar ke keranjang (tkIkat 16926): satu ikatan per keranjang; tukar & pesanan saling meniadakan (16957). */
export function ikatTukar(s, ikat) {
  if (s.tukar) return { kabar: 'Keranjang ini MASIH terikat tukar: ' + s.tukar.ringkas + '. Catat notanya atau batal tukar dulu.', kabarAwas: true };
  return { tukar: ikat, pesananId: null, cara: s.cara === 'Kredit' ? 'Tunai' : s.cara };
}
export function batalTukar(s) { return s.tukar ? { tukar: null, kabar: s.tukar.susulanReturId ? 'Ikatan susulan dilepas — retur yatimnya tetap menunggu pengganti; barang di keranjang tetap' : 'Tukar dibatalkan — returnya TIDAK tercatat; barang di keranjang tetap', kabarAwas: false } : {}; }
export function yakinLebihSusulan(s) { return s.tukar && s.tukar.susulanReturId ? { tukar: Object.assign({}, s.tukar, { yakinLebih: true }), kabar: 'Dicatat: nilai pengganti memang berubah — keranjang boleh melebihi yang belum tercatat', kabarAwas: false } : {}; }
/** KDM-1: tombol "nilainya memang berubah" di lembar Bayar — hanya saat susulan tukar DITOLAK karena keranjang melebihi yang belum tercatat (cekSusulan). */
export function perluYakinLebih(s) { return !!(s.tukar && s.tukar.susulanReturId && !s.tukar.yakinLebih && /MELEBIHI yang belum tercatat/.test(alasanTolak(s) || '')); }

// ---------- wadah literan: tinggi isi, takar isi ulang, karung terbuka di belakangnya ----------
const cap = (p) => (p.tanggal || '') + ' ' + (p.jam || '');
const wdAngka = (v) => Math.round(Number(String(v === undefined || v === null ? '' : v).replace(',', '.')) * 100) / 100;
const wdKG = (n) => String(Math.round(n * 10) / 10).replace('.', ',') + ' kg';
const wdB2 = (n) => Math.round(n * 100) / 100;
// wdSesudah (urutan dua catatan wadah) pindah ke kg-liter-logika.js (owner 17 Nov, butir 5) — diimpor & diekspor ulang di atas
export const wdTerbaru = (daftar) => daftar.reduce((a, x) => (!a || wdSesudah(x, a) ? x : a), null);

/**
 * Angka kebijakan wadah yang BERLAKU: dokumen wadahLiteran bertipe 'atur' yang terbaru (diatur owner dari layar Stok → Wadah literan);
 * belum pernah diatur → bawaan dari keterangan owner (rata 50 kg · menggunung sampai 60 kg · isi ulang saat sisa 10 kg · takar 1,8 kg · delapan wadah).
 * daftar = URUTAN posisi kotak di toko (W1, W2, …); resep[wadah] = campuran bawaan wadah itu (kosong = merek itu sendiri).
 */
// owner 19 Nov 2026: aturan wadah dibaca ratusan kali per gambar (tiap wadah, tiap karung belakang) dan tiap kali menyaring seluruh catatan wadah →
// diingat per versi (hanya cache). Hasil DIPAKAI BERSAMA: daftar & resepnya tidak boleh diubah di tempat.
export function aturWadah() { return ingatPerVersi('aturWadah', aturWadahHitung); }
function aturWadahHitung() {
  const a = wdTerbaru(ambilWadahLiteran().filter((w) => w.tipe === 'atur'));
  const penuhKg = a && Number(a.penuhKg) > 0 ? Number(a.penuhKg) : WADAH_PENUH_KG;
  // aturan lama (sebelum koreksi 19 Sep) belum punya batas menggunung → sebanding bawaan (60/50 dari isi rata)
  const puncakKg = a && Number(a.puncakKg) >= penuhKg ? Number(a.puncakKg) : (a ? Math.round(penuhKg * (WADAH_PUNCAK_KG / WADAH_PENUH_KG) * 10) / 10 : WADAH_PUNCAK_KG);
  const isiUlangKg = a && Number(a.isiUlangKg) >= 0 && Number(a.isiUlangKg) < penuhKg ? Number(a.isiUlangKg) : Math.min(WADAH_ISI_ULANG_KG, penuhKg - 1);
  const takarKg = a && Number(a.takarKg) > 0 ? Number(a.takarKg) : WADAH_TAKAR_KG;
  const daftar = a && Array.isArray(a.daftar) && a.daftar.length ? a.daftar.map(String) : DAFTAR_WADAH.slice();
  const resep = {}; const mentah = (a && a.resep && typeof a.resep === 'object') ? a.resep : {};
  daftar.forEach((m) => { const r = Array.isArray(mentah[m]) ? mentah[m].filter((x) => x && x.merk && Number(x.takar) > 0).map((x) => ({ merk: String(x.merk), takar: Math.round(Number(x.takar)) })) : []; if (r.length) resep[m] = r; });
  const susutWajarKg = a && a.susutWajarKg !== undefined && a.susutWajarKg !== null && Number(a.susutWajarKg) >= 0 ? Number(a.susutWajarKg) : WADAH_SUSUT_WAJAR_KG;
  // putaran 27: nama wadah yang SEKALIGUS merek karung pemasok (boleh di barang masuk); nama wadah lain = kelas mutu, ditolak barang masuk
  const merekKarung = a && Array.isArray(a.merekKarung) ? a.merekKarung.map(String) : MEREK_KARUNG_BAWAAN.slice();
  // putaran 27: merek yang dijual literan LANGSUNG dari karungnya (bukan lewat wadah); null = belum pernah ditandai owner (wbLiteranLangsung menurunkan bawaannya)
  const literanLangsung = a && Array.isArray(a.literanLangsung) ? a.literanLangsung.map(String) : null;
  const sisihKg = a && Number(a.sisihKg) > 0 ? Number(a.sisihKg) : WADAH_SISIH_KG;
  const kgl = kglBaku(a && a.kgPerLiter);
  return { penuhKg, puncakKg, isiUlangKg, takarKg, susutWajarKg, sisihKg, merekKarung, literanLangsung, daftar, resep, kgPerLiter: kgl, dariOwner: !!a, sejak: a ? (a.tanggal || '') : '' };
}
// owner 17 Nov 2026 (butir 5): berat 1 liter — penentunya di kg-liter-logika.js (kgPerLiter); setelannya ikut dokumen atur wadah (kolom kgPerLiter)
/**
 * KARUNG di belakang wadah punya NAMA dan TEMPAT (owner 21 Sep): nama = nama barang di buku gudang (Tawon, Kumala, IR64 Apex, …; "IR64 Elevate" dkk.
 * itu jenis + kelas mutu = nama JUAL wadahnya, bukan merek); tempat = di belakang wadah mana ('' = karung bahan campuran, tidak di belakang wadah mana pun).
 * Satu tempat memegang satu kolam karung per nama; dua wadah boleh sama-sama memegang karung bernama sama — dihitung TERPISAH (temuan tinjau 22 Sep).
 * Catatan sebelum 21 Sep (tanpa kolom wadah/lepas) dianggap di belakang wadah senama bila namanya nama wadah, selain itu bahan campuran.
 */
export const wdLokasiDoc = (d, daftar) => (d.wadah ? String(d.wadah) : d.lepas ? '' : (daftar.indexOf(String(d.merk)) >= 0 ? String(d.merk) : ''));
export const wdLokasiSumber = (x, daftar) => (x.dari !== undefined && x.dari !== null ? String(x.dari) : (daftar.indexOf(String(x.merk)) >= 0 ? String(x.merk) : ''));
/**
 * Karung yang sedang berdiri di belakang satu wadah. Putaran 39c (owner 30 Sep: deretan cuma 8 slot, karung habis bisa dihapus, yang dikembalikan jadi "?"):
 * per MEREK diambil catatan 'karung'/'karungIsi' terbaru di tempat itu; kolam yang sudah DITUTUP (karungIsi 0 bertanda dikembalikan / selesai / pindahAwal)
 * tidak dihitung; yang paling baru di antara yang masih hidup = karungnya. Tidak ada yang hidup → slot KOSONG: merk = nama wadahnya sendiri (dariCatatan:false),
 * kosong:true bila pernah ada karung di situ, terakhirMerk = merek asal karung terakhir yang pernah berdiri (untuk kalimat "beras berganti").
 */
// owner 3 Okt (layar lain patah-patah): diingat per versi cache — wadahPemegang / tumpukanGudang / susunWadah memanggilnya delapan wadah × tiap merek per gambar
// (Stok › Wadah literan & Dasbor ±146 wadahPemegang). Hasilnya hanya bergantung isi cache (aturan wadah, catatan karung, buku khusus), tidak pada keranjang.
export function karungUntukWadah(wadah) { return ingatPerVersi('karungUntukWadah|' + wadah, () => karungUntukWadahHitung(wadah)); }
function karungUntukWadahHitung(wadah) {
  const daftar = aturWadah().daftar; const bw = petaBukuWadah();
  const docs = ambilWadahLiteran().filter((k) => (k.tipe === 'karung' || k.tipe === 'karungIsi') && k.merk && wdLokasiDoc(k, daftar) === wadah);
  // audit 39b no. 5: catatan bertanda diamSlot (karung KEDUA dst. yang ditimbang / disamakan) tidak memindah karung terdepan — urutannya pakai catatan sebelumnya
  const perMerk = {}; const urut = {}; docs.forEach((k) => { const m = String(k.merk); if (!perMerk[m] || wdSesudah(k, perMerk[m])) perMerk[m] = k; if (!k.diamSlot && (!urut[m] || wdSesudah(k, urut[m]))) urut[m] = k; });
  const tutup = (k) => k.tipe === 'karungIsi' && !(Number(k.isiKg) > 0) && !!(k.dikembalikan || k.selesai || k.pindahAwal);
  const hidup = Object.keys(perMerk).filter((m) => !tutup(perMerk[m])).map((m) => urut[m] || perMerk[m]);
  const a = wdTerbaru(hidup); const t = wdTerbaru(docs.filter((k) => !k.diamSlot)) || wdTerbaru(docs); const asal = (m) => { const b = bw[String(m)]; return b && b.jenis === 'belakang' && b.merk ? b.merk : String(m); };
  return { wadah, merk: a ? String(a.merk) : wadah, dariCatatan: !!a, kosong: !a && !!t, terakhirMerk: t ? asal(t.merk) : '',
    alasanKosong: !a && t ? (t.dikembalikan ? 'dikembalikan ke tumpukan gudang' : t.selesai ? 'habis, dihapus dari deretan' : 'belum ada karung') : '' };
}
/**
 * DELAPAN SLOT deretan (owner 30 Sep): satu slot per wadah W1..Wn = karung yang berdiri di belakangnya sekarang, atau KOSONG ("?" garis putus: dikembalikan /
 * habis dihapus / belum pernah ada). Karung lepas & yatim TIDAK di sini (lihat karungLepasDeretan). habis = kolam diketahui dan sisanya ≤ 0,5 kg → boleh dihapus.
 */
export function slotKarungWadah() {
  const bw = petaBukuWadah();
  return aturWadah().daftar.map((w, i) => { const kn = karungUntukWadah(w); const no = 'W' + (i + 1);
    if (!kn.dariCatatan) return { no, W: w, kosong: true, merk: '', merkAsal: '', terakhirMerk: kn.terakhirMerk, alasan: kn.kosong ? kn.alasanKosong : 'belum ada karung', karung: { merk: w, lokasi: w, diketahui: false }, habis: false, label: 'belum ada karung' };
    const k = karungBelakang(kn.merk, w); const b = bw[kn.merk]; const merkAsal = b && b.jenis === 'belakang' && b.merk ? b.merk : kn.merk; const habis = k.diketahui && k.sisaMentahKg <= 0.5;
    return { no, W: w, kosong: false, merk: kn.merk, merkAsal, terakhirMerk: kn.terakhirMerk, alasan: '', karung: k, habis, bukuSendiri: !!(b && b.jenis === 'belakang'),
      label: merkAsal + (k.diketahui ? ' ±' + wdKG(k.sisaKg) : ' ?') + (habis ? ' · habis' : '') }; });
}
/** Karung terbuka di luar slot wadah: lepas, yatim (wadahnya kini memegang karung lain), sisihan wadah, kemasan adukan — masih berisi. */
export function karungLepasDeretan() { return deretanKarung().filter((k) => !k.no); }
/**
 * HAPUS karung yang sudah HABIS dari deretan (owner 30 Sep): kolamnya ditutup (karungIsi 0 bertanda `selesai`) supaya slot wadahnya kosong dan karung berikutnya —
 * merek apa pun dari pemasok — dibuka dari tumpukan lewat isi ulang. Sisa kolam > 0,5 kg → bukan habis (samakan / kembalikan dulu). Buku karung belakang masih
 * > 0,5 kg padahal karungnya habis → ketukan kedua (yakin) mencatat SUSUT sebesar bukunya (penyesuaianStok kunci buku itu, alasan "karung habis") — tidak diam.
 */
export function susunHapusKarungHabis(merk, lokasi, w, yakin, opsi) {
  const L = String(lokasi || ''); const k = karungBelakang(merk, L); const letak = L ? 'di belakang wadah ' + L : 'karung lepas';
  const bwS = petaBukuWadah()[merk]; const nama = bwS && bwS.jenis === 'belakang' && bwS.merk ? bwS.merk : merk;
  if (!k.diketahui) return { tolak: 'Karung ' + nama + ' itu belum pernah ditandai — tidak ada yang perlu dihapus' };
  if (k.sisaMentahKg > 0.5) return { tolak: 'Karung ' + nama + ' ' + letak + ' belum habis (sisa ±' + wdKG(k.sisaKg) + ') — samakan sisanya, atau kembalikan ke tumpukan gudang' };
  const st = bwS && bwS.jenis === 'belakang' ? hitungStokKarungPerMerk()[merk] : null; const buku = st ? wdB2(st.sisaKg || 0) : 0;
  const dokumen = [{ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karungIsi', merk, isiKg: 0, selesai: true, sisaSebelumKg: k.sisaKg }, L ? { wadah: L } : { lepas: true }) }];
  // audit 39b no. 5: karung sudah tidak ada → bukunya WAJIB 0. Sisa kecil (≤ 0,5 kg) ikut dicatat tanpa ketukan kedua; buku MINUS (takar melebihi buku) dicatat LEBIH — dulu tertinggal selamanya
  if (Math.abs(buku) > 0.004) {
    if (Math.abs(buku) > 0.5 && !yakin) return { tolak: 'Karung ' + nama + ' ' + letak + ' habis, tapi bukunya masih ' + (buku < 0 ? 'MINUS ' + wdKG(-buku) + ' — ketuk sekali lagi untuk menghapus sekaligus mencatat LEBIH ' + wdKG(-buku) + ' (buku karung belakang jadi 0; stok naik tanpa pembelian, modal per kg tetap)' : '±' + wdKG(buku) + ' — ketuk sekali lagi untuk menghapus sekaligus mencatat susut ' + wdKG(buku) + ' (buku karung belakang jadi 0; masuk laba sebagai susut)'), perluYakin: true };
    // modal FIFO (owner 9 Okt): susut keluar dari karung terlama (mesin/modal-fifo.js); saklar mati = rumus lama persis
    const fifo = st.metode === 'fifo'; const hpp = fifo ? Math.round(Math.abs(nilaiSelisihKg(st, -buku) / buku)) : Math.round(st.hppTerakhirPerKg || 0);
    dokumen.push({ koleksi: 'penyesuaianStok', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, merk, kgSistem: buku, kgFisik: 0, selisihKg: wdB2(-buku), alasan: 'karung habis — dihapus dari deretan', nilaiRp: fifo ? Math.round(nilaiSelisihKg(st, wdB2(-buku))) : Math.round(-buku * hpp), hppPerKgSaatOpname: hpp, bagian: 'karung', wadah: L } });
  }
  const dicatat = Math.abs(buku) > 0.004 ? (buku > 0 ? ', susut ' + wdKG(buku) + ' dicatat (buku karung belakang 0)' : ', lebih ' + wdKG(-buku) + ' dicatat (buku karung belakang minus → 0)') : '';
  // owner 7 Okt: karung di belakang wadah yang habis = karung bekas +1 (sekali saja per karung — wadah-bernama-logika.js wbKarungBekasKiriman)
  return wbSertakanKarungBekas({ dokumen, patch: { kabar: 'Karung ' + nama + ' ' + letak + ' habis — dihapus dari deretan' + dicatat + '. Karung berikutnya dibuka dari tumpukan saat isi ulang (merek apa pun).', kabarAwas: Math.abs(buku) > 0.5, drPilih: null, krKetik: '', drYakin: false } }, w, opsi);
}
/** Wadah-wadah yang karung di belakangnya bernama ini — yang TERCATAT dulu, lalu yang cuma senama (belum dicatat). */
export function wadahPemegang(merk) { const d = aturWadah().daftar.map((w) => karungUntukWadah(w)).filter((x) => x.merk === merk); return d.filter((x) => x.dariCatatan).concat(d.filter((x) => !x.dariCatatan)).map((x) => x.wadah); }
export function wadahUntukKarung(merk) { return wadahPemegang(merk)[0] || ''; }
/** Campuran bawaan satu wadah: yang disimpan owner, atau 1 takar dari KARUNG DI BELAKANGNYA. */
export function resepWadah(merk) { const r = aturWadah().resep[merk]; return r && r.length ? r.map((x) => ({ merk: x.merk, takar: x.takar })) : [{ merk: karungUntukWadah(merk).merk, takar: 1 }]; }

/** Owner mengubah aturan wadah — dokumen baru bertipe 'atur' berisi SELURUH aturan (riwayatnya tersimpan; yang terbaru berlaku). */
export function susunAturWadah(isi, w) {
  const kini = aturWadah(); const ada = (v) => v !== undefined && v !== null && String(v).trim() !== '';
  const penuh = Math.round(wdAngka(isi.penuhKg) * 10) / 10;
  const puncak = ada(isi.puncakKg) ? Math.round(wdAngka(isi.puncakKg) * 10) / 10 : Math.max(penuh, kini.puncakKg);
  const ulang = Math.round(wdAngka(isi.isiUlangKg) * 10) / 10;
  const takar = ada(isi.takarKg) ? wdAngka(isi.takarKg) : kini.takarKg;
  const susut = ada(isi.susutWajarKg) ? Math.round(wdAngka(isi.susutWajarKg) * 10) / 10 : kini.susutWajarKg;
  const sisih = ada(isi.sisihKg) ? Math.round(wdAngka(isi.sisihKg) * 10) / 10 : kini.sisihKg;
  if (!(penuh > 0)) return { tolak: 'Isi wadah saat rata harus lebih dari 0 kg' };
  if (!(puncak >= penuh)) return { tolak: 'Batas menggunung tidak boleh di bawah isi rata (' + wdKG(penuh) + ')' };
  if (!(ulang >= 0) || ulang >= penuh) return { tolak: 'Batas isi ulang harus di antara 0 dan ' + String(penuh).replace('.', ',') + ' kg' };
  if (!(takar > 0) || takar > puncak) return { tolak: 'Isi satu takar harus lebih dari 0 kg dan tidak melebihi isi wadah' };
  if (!(susut >= 0) || susut > 10) return { tolak: 'Susut wajar per wadah per hari harus 0–10 kg' };
  if (!(sisih > 0) || sisih > puncak) return { tolak: 'Yang disisihkan saat tutup toko harus lebih dari 0 kg dan tidak melebihi isi wadah' };
  // owner 17 Nov (butir 5): berat 1 liter — isi.kgPerLiter = { bawaan: teks, merek: { nama: teks } }; tanpa isian = setelan sekarang dibawa utuh
  let kgl = kini.kgPerLiter;
  if (isi.kgPerLiter) {
    const b = kglBaca(isi.kgPerLiter.bawaan, 'Berat 1 liter bawaan'); if (b.tolak) return { tolak: b.tolak };
    const merek = {}; for (const m of Object.keys(isi.kgPerLiter.merek || {})) { const x = kglBaca(isi.kgPerLiter.merek[m], 'Berat 1 liter ' + m); if (x.tolak) return { tolak: x.tolak }; if (!x.kosong) merek[m] = x.n; }
    kgl = { bawaan: b.kosong ? null : b.n, merek };
  }
  const daftar = (isi.daftar || []).map((x) => String(x).trim()).filter(Boolean);
  if (!daftar.length) return { tolak: 'Daftar wadah tidak boleh kosong' };
  const kembar = daftar.find((m, i) => daftar.indexOf(m) !== i);
  if (kembar) return { tolak: kembar + ' tertulis dua kali — satu beras satu wadah' };
  // putaran 28: wadah berstok sendiri yang dilepas / diganti berasnya — stoknya akan yatim di buku; pakai "ganti nama wadah" (stoknya ikut) atau kosongkan dulu
  const yatim = kini.daftar.filter((m) => daftar.indexOf(m) < 0 && wbAktif(m) && Math.abs(wbKomposisi(m).totalKg) > 0.004);
  if (yatim.length) return { tolak: 'Wadah ' + yatim.map((m) => m + ' (stok ±' + wdKG(wbKomposisi(m).totalKg) + ')').join(', ') + ' masih punya stok sendiri — ganti namanya lewat "ganti nama wadah" supaya stoknya ikut, atau BONGKAR dulu (isinya pindah ke karung wadahnya)' };
  const resep = {}; const asal = isi.resep === undefined ? kini.resep : (isi.resep || {});
  for (const m of daftar) {
    const r = (asal[m] || []).filter((x) => x && x.merk && Number(x.takar) > 0).map((x) => ({ merk: String(x.merk), takar: Math.round(Number(x.takar)) }));
    if (r.length > WADAH_MAKS_RESEP) return { tolak: 'Campuran ' + m + ' paling banyak ' + WADAH_MAKS_RESEP + ' karung berbeda' };
    if (r.some((x, i) => r.findIndex((y) => y.merk === x.merk) !== i)) return { tolak: 'Campuran ' + m + ' menyebut satu karung dua kali' };
    // satu baris "1 takar karung di belakang wadah" (nama wadah ATAU nama karung yang sedang terbuka) = bawaan → tidak disimpan, supaya ikut karung yang berganti
    const bawaan = karungUntukWadah(m).merk;
    if (r.length && !(r.length === 1 && (r[0].merk === m || r[0].merk === bawaan) && r[0].takar === 1)) resep[m] = r;
  }
  return { dokumen: [{ koleksi: 'wadahLiteran', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'atur', penuhKg: penuh, puncakKg: puncak, isiUlangKg: ulang, takarKg: takar, susutWajarKg: susut, sisihKg: sisih, kgPerLiter: kgl, merekKarung: Array.isArray(isi.merekKarung) ? isi.merekKarung.map(String) : kini.merekKarung,
    ...(Array.isArray(isi.literanLangsung) ? { literanLangsung: isi.literanLangsung.map(String) } : kini.literanLangsung ? { literanLangsung: kini.literanLangsung } : {}), daftar, resep } }],
    patch: { kabar: 'Aturan wadah disimpan — rata ' + wdKG(penuh) + ' · menggunung sampai ' + wdKG(puncak) + ' · isi ulang saat sisa ' + wdKG(ulang) + ' · 1 takar ' + String(takar).replace('.', ',') + ' kg · susut wajar ≤ ' + String(susut).replace('.', ',') + ' kg/wadah/hari · sisihkan ' + String(sisih).replace('.', ',') + ' kg saat tutup · ' + daftar.length + ' wadah · 1 liter ' + String(kgl.bawaan || RASIO_DEFAULT).replace('.', ',') + ' kg' + (Object.keys(kgl.merek).length ? ' (' + Object.keys(kgl.merek).map((m) => m + ' ' + String(kgl.merek[m]).replace('.', ',')).join(', ') + ')' : '') + ' untuk jualan sesudah ini', kabarAwas: false } };
}
/** Susunan posisi kotak (murni, tanpa menulis): geser satu langkah, ganti beras di satu posisi, tambah, lepas. */
export function geserWadah(daftar, i, arah) { const d = daftar.slice(); const j = i + arah; if (i < 0 || j < 0 || i >= d.length || j >= d.length) return d; const t = d[i]; d[i] = d[j]; d[j] = t; return d; }
export function gantiBerasWadah(daftar, i, merk) { if (!merk || daftar.indexOf(merk) >= 0 || i < 0 || i > daftar.length) return daftar.slice(); const d = daftar.slice(); d[i] = merk; return d; }
export function lepasWadah(daftar, i) { return daftar.filter((_, k) => k !== i); }

/**
 * Tinggi isi satu wadah SEKARANG = isi saat terakhir DISAMAKAN dengan kenyataan (dokumen 'isi') + semua TAKAR yang dituang sesudahnya
 * − literan merek itu yang terjual sesudahnya − literan merek itu yang sedang di keranjang / struk parkir (+ tambahKg = pratinjau takar yang belum dicatat).
 * null = merek ini bukan wadah (diserok dari karung). diketahui:false = belum pernah disamakan → layar MENOLAK menggambar isi.
 * Gambar: dalam 0..1 = isi di dalam kotak (1 = RATA sejajar bibir, penuhKg); gunung 0..1 = bagian di atas bibir (1 = puncakKg).
 */
export function tinggiWadah(merk, s, tambahKg) {
  const atur = aturWadah(); const WADAH_PENUH = atur.penuhKg; const WADAH_PUNCAK = atur.puncakKg; const WADAH_ULANG = atur.isiUlangKg;
  if (atur.daftar.indexOf(merk) < 0) return null;
  const semua = ambilWadahLiteran();
  const tanda = wdTerbaru(semua.filter((w) => w.wadah === merk && w.tipe === 'isi'));
  const aktif = wbAktif(merk);   // putaran 28: stok wadah sendiri — isi = buku kunci wadah (satu kebenaran), catatan isi/takar cuma jam
  if (!tanda && !aktif) return { wadah: true, diketahui: false, penuhKg: WADAH_PENUH, puncakKg: WADAH_PUNCAK, takarKg: atur.takarKg };
  // urutan nota vs tanda: tanggal+jam lalu id (wdSesudah) — SAMA dengan takar; kalau cuma menit, nota di menit yang sama sesudah samakan lolos (tinjau 22 Sep)
  // putaran 27: baris literan dari wadah = model baru (dariWadah = wadah ini, satu takaran dipecah per merek asal) ATAU model lama (merkSumber = nama wadah)
  const sejak = (x) => !tanda || wdSesudah(x, tanda);
  const terjual = aktif ? 0 : ambilPenjualan().reduce((a, p) => a + (wbDariWadah(p, merk) && wdSesudah(p, tanda) ? (p.totalKg || 0) : 0), 0);
  const dituang = semua.reduce((a, t) => a + (t.tipe === 'takar' && t.wadah === merk && sejak(t) ? (Number(t.kg) || 0) : 0), 0);
  const takarAkhir = wdTerbaru(semua.filter((t) => t.tipe === 'takar' && t.wadah === merk && sejak(t)));
  const literKeranjang = (daftar) => (daftar || []).reduce((a, b) => a + wbPecahanBaris(b.trx, merk).reduce((c, x) => c + x.kg, 0), 0);
  const dipegang = literKeranjang(s && s.keranjang) + ((s && s.antrean) || []).reduce((a, x) => a + literKeranjang(x.beku.items), 0);
  const isi = !tanda ? 0 : Number(tanda.isiKg) >= 0 && tanda.isiKg !== undefined && tanda.isiKg !== null ? Number(tanda.isiKg) : WADAH_PENUH;
  const nyata = aktif ? wdB2(((ingatStokKarung()[wbKunci(merk)] || {}).sisaKg || 0) - dipegang) : wdB2(isi + dituang - terjual - dipegang);   // tanpa pratinjau — dasar keputusan "perlu isi ulang"
  const sisaKg = wdB2(nyata + (Number(tambahKg) || 0));
  return { wadah: true, diketahui: true, penuhKg: WADAH_PENUH, puncakKg: WADAH_PUNCAK, takarKg: atur.takarKg, sisaKg: Math.max(0, sisaKg), sisaNyataKg: Math.max(0, nyata), nyataMentahKg: nyata, lewat: sisaKg < 0 ? wdB2(-sisaKg) : 0,
    bagian: Math.max(0, Math.min(1, sisaKg / WADAH_PENUH)), dalam: Math.max(0, Math.min(1, sisaKg / WADAH_PENUH)),
    gunung: WADAH_PUNCAK > WADAH_PENUH ? Math.max(0, Math.min(1, (sisaKg - WADAH_PENUH) / (WADAH_PUNCAK - WADAH_PENUH))) : 0,
    muatKg: Math.max(0, wdB2(WADAH_PUNCAK - Math.max(0, nyata))), perluIsi: nyata <= WADAH_ULANG,
    sejakTanggal: tanda ? tanda.tanggal || '' : '', sejakJam: tanda ? tanda.jam || '' : '', isiTerakhirTanggal: (takarAkhir || tanda || {}).tanggal || '', isiTerakhirJam: (takarAkhir || tanda || {}).jam || '', dituangKg: wdB2(dituang),
    stokSendiri: aktif, kunciStok: aktif ? wbKunci(merk) : '' };
}
/** SAMAKAN dengan kenyataan: isi wadah sekarang memang segini (bawaan: rata). Titik hitung baru — takar & penjualan sebelum ini tidak dihitung lagi. */
export function susunIsiUlangWadah(merk, w, isiKg) {
  const atur = aturWadah();
  if (atur.daftar.indexOf(merk) < 0) return { tolak: merk + ' bukan wadah kotak — literannya diserok langsung dari karung' };
  const kg = isiKg === undefined || isiKg === null || isiKg === '' ? atur.penuhKg : Math.round(wdAngka(isiKg) * 10) / 10;
  if (!(kg >= 0) || kg > atur.puncakKg) return { tolak: 'Isi wadah harus di antara 0 dan ' + wdKG(atur.puncakKg) + ' (batas menggunung)' };
  // putaran 28: wadah berstok sendiri — menyamakan isi = menyesuaikan BUKU wadah (susut/lebih masuk laba), jadi lewat satu pintu yang minta alasan
  if (wbAktif(merk)) return { tolak: 'Wadah ' + merk + ' punya stok sendiri — samakan isinya di Stok › Cocokkan › Wadah literan (selisihnya jadi susut wadah itu, di atas susut wajar wajib alasan)' };
  return { dokumen: [{ koleksi: 'wadahLiteran', data: { id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, wadah: merk, tipe: 'isi', isiKg: kg } }],
    patch: { kabar: 'Wadah ' + merk + ' disamakan: isinya sekarang ±' + wdKG(kg) + (kg > atur.penuhKg ? ' (menggunung)' : kg === atur.penuhKg ? ' (rata bibir kotak)' : '') + ' — dihitung naik dari takar dan turun dari literan berikutnya', kabarAwas: false } };
}

/**
 * KARUNG TERBUKA ("stok wadah") di satu TEMPAT untuk satu NAMA: sisa = titik samakan terakhir ('karungIsi' di tempat itu) + isi tiap karung nama itu yang
 * dibuka di tempat itu sesudahnya − semua takar nama itu yang diambil DARI tempat itu sesudahnya. Belum pernah dibuka/disamakan → diketahui:false (tidak ditebak).
 * lokasi tidak diberikan → tempat utama nama itu (wadah yang memegangnya, atau bahan campuran). sisaMentahKg = tanpa jepitan (untuk hitungan tumpukan).
 * wadah = wadah yang SEKARANG memegang karung ini ('' bila tidak); yatim = tercatat di belakang wadah yang kini memegang karung lain.
 */
// owner 19 Nov 2026: satu kolam karung = seluruh catatan wadah disisir beberapa kali; lembar Jumlah, panel isi ulang & Stok memanggilnya per kolam tiap
// ketukan → diingat per versi, kunci = nama + tempat (tempat tak diberikan ≠ tempat kosong). Hasil DIPAKAI BERSAMA.
export function karungBelakang(merk, lokasi) {
  return ingatPerVersi('karungBelakang|' + String(merk) + '|' + (lokasi === undefined || lokasi === null ? '\u0001' : '=' + String(lokasi)), () => karungBelakangHitung(merk, lokasi));
}
function karungBelakangHitung(merk, lokasi) {
  const daftar = aturWadah().daftar; const L = lokasi === undefined || lokasi === null ? (wadahUntukKarung(merk) || '') : String(lokasi);
  const semua = ambilWadahLiteran(); const diSini = (k) => k.merk === merk && wdLokasiDoc(k, daftar) === L;
  const dasar = wdTerbaru(semua.filter((k) => k.tipe === 'karungIsi' && diSini(k)));
  const buka = semua.filter((k) => k.tipe === 'karung' && diSini(k) && (!dasar || wdSesudah(k, dasar)));
  const pegang = L ? karungUntukWadah(L).merk === merk : false;
  if (!dasar && !buka.length) return { merk, lokasi: L, diketahui: false, penuhKg: beratKarungBuka(merk), wadah: pegang ? L : '', yatim: false };
  const mulai = dasar || buka.reduce((a, x) => (!a || wdSesudah(a, x) ? x : a), null);
  const masuk = (dasar ? Number(dasar.isiKg) || 0 : 0) + buka.reduce((a, k) => a + (Number(k.kg) || KARUNG_BELAKANG_KG), 0);
  const diambil = semua.reduce((a, t) => a + (t.tipe === 'takar' && wdSesudah(t, mulai) ? (t.sumber || []).reduce((b, x) => b + (x.merk === merk && wdLokasiSumber(x, daftar) === L ? (Number(x.kg) || 0) : 0), 0) : 0), 0);
  const sisa = wdB2(masuk - diambil); const akhir = wdTerbaru(buka.concat(dasar ? [dasar] : [])); const penuh = buka.length ? (Number(wdTerbaru(buka).kg) || KARUNG_BELAKANG_KG) : beratKarungBuka(merk);
  return { merk, lokasi: L, diketahui: true, penuhKg: penuh, sisaKg: Math.max(0, sisa), sisaMentahKg: sisa, lewat: sisa < 0 ? wdB2(-sisa) : 0, bagian: Math.max(0, Math.min(1, sisa / penuh)),
    dibuka: buka.length, sejakTanggal: akhir.tanggal || '', sejakJam: akhir.jam || '', wadah: pegang ? L : '', yatim: !!L && !pegang };
}
/** Kolam nama × tempat sudah DITUTUP (catatan terbarunya karungIsi 0 bertanda dikembalikan / selesai / pindahAwal) — 39b no. 5 tinjauan H3. */
export function kolamDitutup(merk, lokasi) {
  const daftar = aturWadah().daftar; const L = String(lokasi || '');
  const d = wdTerbaru(ambilWadahLiteran().filter((k) => (k.tipe === 'karung' || k.tipe === 'karungIsi') && k.merk === merk && wdLokasiDoc(k, daftar) === L));
  return !!d && d.tipe === 'karungIsi' && !(Number(d.isiKg) > 0) && !!(d.dikembalikan || d.selesai || d.pindahAwal);
}
/** Semua kolam karung terbuka yang DIKETAHUI (nama × tempat), dari catatan karung/karungIsi. */
export function semuaKarungTerbuka() { return ingatPerVersi('semuaKarungTerbuka', semuaKarungTerbukaHitung); }
function semuaKarungTerbukaHitung() {
  const daftar = aturWadah().daftar; const kunci = {};
  ambilWadahLiteran().forEach((d) => { if ((d.tipe === 'karung' || d.tipe === 'karungIsi') && d.merk) kunci[String(d.merk) + '|#|' + wdLokasiDoc(d, daftar)] = 1; });
  return Object.keys(kunci).sort().map((k) => { const i = k.indexOf('|#|'); return karungBelakang(k.slice(0, i), k.slice(i + 3)); }).filter((x) => x.diketahui);
}
/**
 * Dari karung MANA takar bernama `merk` untuk wadah `wadah` diambil: (1) karung di belakang wadah itu bila namanya sama (termasuk wadah senama yang belum
 * dicatat — karungnya nanti dibuka di situ); (2) karung bahan campuran nama itu yang masih berisi; (3) karung senama di belakang wadah lain yang masih berisi;
 * (4) bahan campuran (belum ada → tidak ditebak; ada tapi habis → dibuka baru).
 */
export function lokasiSumber(merk, wadah) {
  if (karungUntukWadah(wadah).merk === merk) return wadah;
  const lepas = karungBelakang(merk, ''); if (lepas.diketahui && lepas.sisaKg > 0) return '';
  const lain = wadahPemegang(merk).filter((w) => w !== wadah).find((w) => { const k = karungBelakang(merk, w); return k.diketahui && k.sisaKg > 0; });
  return lain || '';
}
/** Isi satu karung utuh nama itu di gudang: 50 kg; nama yang HANYA pernah masuk sebagai karung 25 kg → 25. */
// Tahap 3 (owner 26 Nov 2026, isi karung bebas): merek yang TIDAK pernah datang 50 kg maupun 25 kg → isi karung = ukuran kedatangan terakhirnya (mis. 10 kg);
// merek yang punya karung 50 / 25 kg tidak berubah (aturan lama persis). Peta dihitung sekali per versi data.
function ukuranLainTerakhir() { return ingatPerVersi('jlUkuranLain', () => { const o = {}; const tgl = {};
  ambilSemuaBatch().forEach((b) => (b.merkList || []).forEach((m) => { const n = Number(m && m.beratKarung); if (!m || !m.merk || m.satuan !== 'karung' || !(n > 0) || !(Number(m.jumlahKarung) > 0)) return; const k = String(m.merk); const t = String(b.tanggal || '') + '|' + String(b.jam || '');
    if (tgl[k] === undefined || t >= tgl[k]) { tgl[k] = t; o[k] = n; } })); return o; }); }
export function beratKarungBuka(merk) { const asal = wbMerkAsal(merk); const u = petaUkuran()[asal]; if (u) return u.berat; if (merkPunyaKarungBerat(asal, 50)) return KARUNG_BELAKANG_KG; if (merkPunyaKarungBerat(asal, 25)) return 25; return ukuranLainTerakhir()[asal] || KARUNG_BELAKANG_KG; }   // putaran 28: buku per ukuran = ukurannya · 39: kunci karung belakang → berat merek asalnya
/**
 * BUKA KARUNG: satu karung utuh bernama `merk` diambil dari TUMPUKAN GUDANG, dibuka di belakang `wadah` (kosong = karung bahan campuran, tanpa wadah).
 * Jalur pertama rantai stok: tumpukan gudang nama itu turun satu karung SAAT INI JUGA (lihat tumpukanGudang). Buku mesin lama tidak ditulis —
 * berasnya belum keluar dari toko; buku baru berkurang saat literannya TERJUAL, jadi beras yang sama tidak dipotong dua kali.
 * Nama yang tidak ada di buku gudang DITOLAK (karung di belakang wadah selalu berasal dari karung sumber di gudang).
 */
export function susunBukaKarung(merk, w, wadah, asal, opsi) {
  if (!merk) return { tolak: 'Pilih dulu karung apa yang dibuka' };
  const atur = aturWadah(); const di = wadah && atur.daftar.indexOf(wadah) >= 0 ? wadah : '';
  // owner 7 Okt (sanggahan E2 lanjutan): membuka karung baru di kolam yang karung terbarunya sudah 0 kg = karung lama itu jadi karung bekas di kiriman yang sama
  // (tanpa ini karung kosong itu tidak pernah lahir — "hapus karung habis" menolak begitu kolamnya berisi lagi). Akun bukan-owner: dititip (opsi.staf).
  const kb = { staf: !!(opsi && opsi.staf) };
  if (asal && asal.jenis === 'adukan') return wbSertakanKarungBekas(susunBukaKemasan(asal.namaProduk || merk, asal.ukuran, w, di), w, kb);
  if (asal && asal.jenis === 'masuk') { const b = ambilSemuaBatch().find((x) => String(x.id) === String(asal.batchId));
    if (!b || b.stokAwal || b.tutupBuku || !(b.merkList || []).some((m) => m.merk === merk && m.satuan === 'karung')) return { tolak: 'Kedatangan itu tidak memuat karung ' + merk + ' — pilih dari daftar "baru datang"' }; }
  // putaran 39 (owner 29 Sep #1): di belakang wadah AKTIF, karung yang dibuka = BUKU SENDIRI 'Karung belakang <wadah> · <merek>' — pindah buku merek → karung belakang,
  // tumpukan gudang turun di buku saat itu juga. Buku merek kurang → tolak + perluTandai (catat barang masuk dulu / tandai untuk dicocokkan).
  if (di && wbAktif(di) && !wbBukuKhusus(merk)) {
    const b = wbDokBukaKB(di, merk, 1, w, Object.assign({}, opsi || {}, asal && asal.jenis === 'masuk' ? { asal: { asal: 'masuk', batchId: asal.batchId } } : {}), []); if (b.tolak) return b;
    const masukB = asal && asal.jenis === 'masuk';
    return wbSertakanKarungBekas({ dokumen: b.dokumen, gudang: { merk, kgKarung: b.berat, dariKg: b.buku, keKg: b.sesudahKg, dariKarung: Math.max(0, Math.floor((b.buku + 0.0001) / b.berat)), keKarung: Math.max(0, Math.floor((b.sesudahKg + 0.0001) / b.berat)) }, tandai: b.tandai, kurang: b.kurang,
      patch: { kabar: 'Satu karung ' + merk + ' ' + b.berat + ' kg ' + (masukB ? 'yang baru datang dari pemasok' : 'diambil dari tumpukan gudang') + ', dibuka di belakang wadah ' + di + ' — BUKU: ' + merk + ' ' + wdKG(b.buku) + ' → ' + wdKG(b.sesudahKg) + ', ' + b.kunci + ' +' + wdKG(b.kg) + ' (modal ikut)'
        + (b.tandai ? '. Buku ' + merk + ' KURANG ' + wdKG(b.kurang) + ' — DITANDAI untuk dicocokkan (dibiarkan minus sampai dihitung)' : ''), kabarAwas: b.tandai } }, w, kb);
  }
  const t = tumpukanGudang(merk);
  if (!t.adaBuku) return { tolak: merk + ' tidak ada di buku gudang — karung di belakang wadah diambil dari karung yang tercatat masuk gudang' };
  const kg = beratKarungBuka(merk); const sesudah = wdB2(t.kg - kg); const masuk = asal && asal.jenis === 'masuk';
  // putaran 28 (tiga pintu, owner 28 Sep): karung yang BARU DATANG dari pemasok = karung gudang yang sama di buku (kedatangannya sudah dicatat di Barang masuk);
  // asal & batchId dicatat di catatan karung sebagai jejak, bukunya tetap buku merek itu
  return wbSertakanKarungBekas({ dokumen: [{ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karung', merk, kg }, di ? { wadah: di } : { lepas: true }, masuk ? { asal: 'masuk', batchId: asal.batchId } : {}) }],
    gudang: { merk, kgKarung: kg, dariKg: t.kg, keKg: sesudah, dariKarung: t.karung, keKarung: Math.max(0, Math.floor((sesudah + 0.0001) / kg)) },
    patch: { kabar: 'Satu karung ' + merk + ' ' + kg + ' kg ' + (masuk ? 'yang baru datang dari pemasok' : 'diambil dari tumpukan gudang') + (di ? ', dibuka di belakang wadah ' + di : ' (karung bahan campuran)') + ' — tumpukan ' + merk + ': ' + wdKG(t.kg) + ' → ' + wdKG(sesudah)
      + (sesudah < -0.0001 ? '. MENURUT BUKU tumpukannya tidak sampai satu karung — tetap dicatat; cocokkan stok ' + merk : ''), kabarAwas: sesudah < -0.0001 } }, w, kb);
}
/**
 * Pintu ketiga (owner 28 Sep "hasil produksi"): satu KEMASAN JADI hasil adukan (25 / 50 kg) dibuka di belakang wadah. Stok kemasan turun 1 unit dan
 * berasnya masuk ke BUKU SENDIRI 'Adukan <nama> <ukuran> kg' (owner 28 Sep: hasil produksi beda dari beli pemasok — tidak dicampur ke buku merek pemasok),
 * modal = modal kemasan itu — satu dokumen produksiKemasan jadi-karung-utuh dengan sumberKemasanList (pola "kemasan jadi dibongkar" 26 Agu yang sudah
 * dibaca mesin beku). Karung terbukanya bernama buku itu; takarnya nanti memindah buku itu ke stok wadah.
 */
export function susunBukaKemasan(nama, ukuran, w, wadah) {
  const N = String(nama || '').trim(); const uk = Number(ukuran) || 0; const di = wadah && aturWadah().daftar.indexOf(wadah) >= 0 ? wadah : '';
  if (!N || !(uk > 0)) return { tolak: 'Pilih dulu kemasan hasil adukan yang dibuka' };
  const km = hitungStokKemasan()[kunciKemasan(N, uk)];
  if (!km || !((km.sisaUnit || 0) >= 1)) return { tolak: N + ' ' + uk + ' kg tidak ada di stok kemasan jadi — catat adukannya dulu' };
  const hppU = km.hppRataRataPerUnit || 0; const B = kunciBukuAdukan(N, uk); const dokumen = []; const lahir = wbDokLahir([{ merk: B, bukuAdukan: kunciKemasan(N, uk) }], w); if (lahir) dokumen.push(lahir);
  const idP = w.idUnik();
  dokumen.push({ koleksi: 'produksiKemasan', data: { id: idP, tanggal: w.tanggal, jam: w.jam, merkSumber: '', namaProduk: N, ukuranKemasan: uk, jumlahUnit: 1, biayaKemasan: 0, upahRepacking: 0, kantongJenis: null, kantongJumlah: 0,
    hppSumberPerKgDipakai: hppU / uk, hppPerUnit: hppU, sumberList: [], kgDipakai: uk, sumberKemasanList: [{ namaProduk: N, ukuranKemasan: uk, unit: 1 }], kgKemasanDipakai: uk,
    batchProduksi: idP, barisKe: 1, jumlahBaris: 1, jadiKarungUtuh: true, merkTujuan: B, bukaKemasan: true, keterangan: 'Buka 1 ' + N + ' ' + uk + ' kg hasil adukan ' + (di ? 'di belakang wadah ' + di : 'jadi karung bahan campuran') } });
  dokumen.push({ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karung', merk: B, kg: uk }, di ? { wadah: di } : { lepas: true }, { asal: 'adukan', produksiId: idP }) });
  const n0 = km.sisaUnit || 0;
  return { dokumen, merk: B, gudang: { merk: B, kgKarung: uk, dariKg: n0 * uk, keKg: (n0 - 1) * uk, dariKarung: n0, keKarung: n0 - 1 }, patch: { kabar: 'Satu kemasan ' + N + ' ' + uk + ' kg hasil adukan dibuka' + (di ? ' di belakang wadah ' + di : ' (karung bahan campuran)') + ' — stok kemasan ' + N + ' ' + uk + ' kg: ' + (km.sisaUnit || 0) + ' → ' + ((km.sisaUnit || 0) - 1)
    + ' unit, berasnya pindah ke buku sendiri ' + B + ' (modal ikut, laba tidak berubah; tidak dicampur ke buku merek pemasok)', kabarAwas: false } };
}
/** Tiga pintu karung di belakang wadah: tumpukan gudang · baru datang dari pemasok (kedatangan `hari` hari terakhir) · kemasan jadi hasil adukan (≥ 25 kg). */
export function calonBukaKarung(hari) {
  const batas = hariIniIso(new Date(Date.now() - (Number(hari) || 14) * 86400000)); const masuk = [];
  ambilSemuaBatch().forEach((b) => { if (b.stokAwal || b.tutupBuku || (b.tanggal || '') < batas) return;
    (b.merkList || []).forEach((m) => { if (m.satuan !== 'karung' || !(Number(m.jumlahKarung) > 0)) return;
      masuk.push({ batchId: b.id, tanggal: b.tanggal || '', jam: b.jam || '', pemasok: b.pemasok || '', merk: String(m.merk), berat: Number(m.beratKarung) || 50, karung: Number(m.jumlahKarung) || 0 }); }); });
  masuk.sort((a, b) => (b.tanggal + ' ' + b.jam).localeCompare(a.tanggal + ' ' + a.jam) || a.merk.localeCompare(b.merk));
  const km = ingatStokKemasan(); const adukan = Object.keys(km).map((k) => km[k]).filter((x) => (x.sisaUnit || 0) >= 1 && Number(x.ukuranKemasan) >= 25)
    .map((x) => ({ namaProduk: x.namaProduk, ukuran: Number(x.ukuranKemasan), unit: x.sisaUnit, modal: x.hppRataRataPerUnit || 0 })).sort((a, b) => a.namaProduk.localeCompare(b.namaProduk) || b.ukuran - a.ukuran);
  return { tumpukan: calonKarung(), masuk, adukan };
}
/** SAMAKAN karung terbuka dengan kenyataan: sisanya memang segini. wadah = di belakang wadah mana karung itu berada (menetapkan nama karung wadah itu). */
export function susunSamakanKarung(merk, isiKg, w, wadah, opsi) {
  const kg = Math.round(wdAngka(isiKg) * 10) / 10;
  if (!merk) return { tolak: 'Pilih dulu karung apa yang terbuka' };
  if (String(isiKg === undefined || isiKg === null ? '' : isiKg).trim() === '') return { tolak: 'Ketik dulu sisa karungnya (kg) — kotak isiannya masih kosong' };
  // putaran 39: buku karung belakang boleh memuat lebih dari satu karung (dua karung dibuka menumpuk) — batasnya = yang lebih besar antara satu karung dan bukunya
  const bwS = petaBukuWadah()[merk]; const penuh = bwS && bwS.jenis === 'belakang' ? Math.max(beratKarungBuka(merk), wdB2((hitungStokKarungPerMerk()[merk] || {}).sisaKg || 0)) : beratKarungBuka(merk);
  if (!(kg >= 0) || kg > penuh) return { tolak: 'Sisa karung harus di antara 0 dan ' + String(penuh).replace('.', ',') + ' kg' };
  const di = wadah && aturWadah().daftar.indexOf(wadah) >= 0 ? wadah : '';
  const diam = di && bwS && bwS.jenis !== 'wadah' && karungUntukWadah(di).merk !== merk ? { diamSlot: true } : {};   // audit 39b no. 5: karung kedua tidak jadi karung terdepan
  // owner 7 Okt: disamakan 0 = karung habis → karung bekas +1; karung bekas yang ternyata masih berisi → kelahirannya dicabut
  return wbSertakanKarungBekas({ dokumen: [{ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karungIsi', merk, isiKg: kg }, di ? { wadah: di } : (wadah === '' ? { lepas: true } : {}), diam) }],
    patch: { kabar: 'Karung terbuka ' + (bwS && bwS.jenis === 'belakang' && bwS.merk ? bwS.merk : merk) + (di ? ' di belakang wadah ' + di : '') + ' disamakan: sisanya ±' + wdKG(kg), kabarAwas: false } }, w, opsi);
}

/** Beras yang boleh ditaruh di satu kotak wadah: yang punya harga literan dan belum punya wadah. */
export function calonBerasWadah(daftar) { return ambilHargaLiteran().map((x) => String(x.merk || '')).filter((m, i, a) => m && a.indexOf(m) === i && (daftar || []).indexOf(m) < 0).sort(); }
/** Karung yang boleh dicampurkan ke wadah: yang menurut buku masih punya beras, di luar yang sudah ada di campuran. */
export function calonCampur(sudahAda) {
  const stok = stokMerekSaja(ingatStokKarung()); const ada = sudahAda || [];
  return Object.keys(stok).filter((m) => stok[m].sisaKg > 0 && ada.indexOf(m) < 0).sort();
}
/** Karung sumber di GUDANG yang bisa dibuka di belakang wadah: tiap nama di buku yang tumpukannya masih ada, dengan banyak karungnya. */
export function calonKarung() {
  const siap = { stok: ingatStokKarung(), pindah: pindahNama(), kolam: semuaKarungTerbuka(), bagian: wbBagianMerk() };
  return Object.keys(stokMerekSaja(siap.stok)).sort().map((m) => tumpukanGudang(m, siap)).filter((t) => t.adaBuku && t.kg > 0);
}
/**
 * Beras yang PINDAH NAMA lewat takar: takar dari karung K yang dituang ke wadah N (K ≠ N) dijual — dan dipotong dari buku — sebagai N.
 * Sejak keputusan owner A (22 Sep) takar lintas nama juga MEMINDAHKAN BUKU (dokumen produksiKemasan 'jadi karung utuh', lihat susunTakarWadah) —
 * takar yang punya `produksiId` dan dokumennya ada TIDAK dihitung lagi di sini (sudah ada di buku). Yang dihitung hanya catatan LAMA (sebelum
 * pindah buku) dan hanya yang SESUDAH hitungan gudang ("cocokkan") terakhir nama itu — hitungan fisik menyamakan buku dengan kenyataan, jadi
 * pindahan sebelum itu sudah termasuk di dalamnya (menghitungnya lagi = dipotong dua kali).
 */
/** Dokumen penyesuaianStok yang benar-benar HITUNGAN FISIK: index.html juga menulis rework karantina ke koleksi ini ({dariRework, kgFisik null}) — itu cuma menambah buku, bukan menyamakan buku dengan gudang. */
export const hitunganFisik = (o) => !!o && !o.dariRework && o.kgFisik !== null && o.kgFisik !== undefined;
// putaran 31.3 (serah terima 28 Sep, aturan kerja): catatan BERTANGGAL MUNDUR (barang masuk / adukan) yang tanggalnya sebelum cocokkan terakhir nama itu
// memotong buku dua kali — hitungan fisik hari itu sudah memuat karungnya, lalu kg catatan ini ditambahkan lagi. Penjaga dua ketukan, kalimat menyebut tanggal
// cocokkan terakhir. Isi ulang wadah & pindah stok selalu bertanggal hari ini (tidak bisa mundur). Sumber tanggal = pola putaran 11 (hitunganFisik, bukan wadah).
/** Cocokkan terakhir satu nama karung (hitungan fisik tumpukan; rework & cocokkan wadah tidak ikut) → { tanggal, jam } | null. */
export function ckCocokTerakhir(merk) {
  let t = null; ambilPenyesuaianStok().forEach((p) => { if (!hitunganFisik(p) || p.bagian === 'wadah' || String(p.merk) !== String(merk) || !p.tanggal) return; if (!t || String(p.tanggal) > t.tanggal || (String(p.tanggal) === t.tanggal && String(p.jam || '') > t.jam)) t = { tanggal: String(p.tanggal), jam: String(p.jam || '') }; });
  return t;
}
/** Cocokkan terakhir satu kemasan jadi (nama + ukuran) → { tanggal, jam } | null. */
export function ckCocokTerakhirKemasan(nama, ukuran) {
  let t = null; ambilPenyesuaianKemasan().forEach((p) => { if (String(p.namaProduk) !== String(nama) || Number(p.ukuranKemasan) !== Number(ukuran) || !p.tanggal) return; if (!t || String(p.tanggal) > t.tanggal || (String(p.tanggal) === t.tanggal && String(p.jam || '') > t.jam)) t = { tanggal: String(p.tanggal), jam: String(p.jam || '') }; });
  return t;
}
/** Kalimat penjaga tanggal mundur untuk daftar {nama, cocok} yang tanggal catatannya < cocok.tanggal; '' = tidak ada. */
export function ckKalimatMundur(tanggal, daftar, apa) {
  const m = (daftar || []).filter((x) => x.cocok && String(x.cocok.tanggal) > String(tanggal)); if (!m.length) return '';
  return 'Tanggal ' + apa + ' ' + tanggal + ' lebih AWAL dari cocokkan terakhir ' + m.map((x) => x.nama + ' (' + x.cocok.tanggal + (x.cocok.jam ? ' ' + x.cocok.jam : '') + ')').join(', ') + ' — hitungan fisik hari itu sudah memuat barangnya, jadi buku akan terpotong dua kali. Ketuk sekali lagi kalau memang benar; biasanya catat bertanggal hari ini';
}

export function pindahNama() {
  const cocokAkhir = {}; ambilPenyesuaianStok().forEach((o) => { if (o.merk && hitunganFisik(o) && (!cocokAkhir[o.merk] || wdSesudah(o, cocokAkhir[o.merk]))) cocokAkhir[o.merk] = o; });
  const keluar = {}; const masuk = {}; const diBuku = {}; ambilProduksiBerlaku().forEach((p) => { if (p.dariTakar) diBuku[String(p.id)] = 1; });
  ambilWadahLiteran().forEach((t) => { if (t.tipe !== 'takar' || !t.wadah) return;
    if (t.produksiId !== undefined && t.produksiId !== null && diBuku[String(t.produksiId)]) return;   // sudah pindah di BUKU
    if (t.bukuAsal) return;   // putaran 27: takar model baru tidak memindah nama — kg-nya milik merek asal di komposisi wadah (wadah-bernama-logika.js)
    (t.sumber || []).forEach((x) => { const kg = Number(x.kg) || 0; if (!x.merk || x.merk === t.wadah || !(kg > 0)) return;
      if (!cocokAkhir[x.merk] || wdSesudah(t, cocokAkhir[x.merk])) keluar[x.merk] = wdB2((keluar[x.merk] || 0) + kg);
      if (!cocokAkhir[t.wadah] || wdSesudah(t, cocokAkhir[t.wadah])) masuk[t.wadah] = wdB2((masuk[t.wadah] || 0) + kg); }); });
  return { keluar, masuk };
}
/**
 * RANTAI STOK satu nama beras — tiap tingkat berkurang lewat jalurnya sendiri, dan jumlahnya selalu menutup:
 *     TUMPUKAN GUDANG  = beras nama itu di toko − karung terbuka − isi wadah
 *     beras nama itu   = BUKU mesin lama − yang pindah nama keluar + yang pindah nama masuk (takar campuran, lihat pindahNama)
 *   buka karung → tumpukan −1 karung, karung terbuka +1 karung · takar → karung terbuka turun, wadah naik · literan TERJUAL → wadah & buku turun.
 * Dipakai angka MENTAH (tanpa jepitan nol): lupa mencatat isi ulang membuat wadah "minus" dan karung "kelebihan" sebesar itu juga — saling menutup,
 * jadi tumpukan tidak ikut bergeser diam-diam. Yang belum pernah ditandai DISEBUT (lengkap:false), tidak ditebak.
 */
export function tumpukanGudang(merk, siap) {
  const buku = ((siap && siap.stok) || ingatStokKarung())[merk]; if (!buku) return { merk, adaBuku: false };
  const kolam = ((siap && siap.kolam) || semuaKarungTerbuka()).filter((k) => k.merk === merk); const w = tinggiWadah(merk, null); const p = (siap && siap.pindah) || pindahNama();
  const keluarKg = p.keluar[merk] || 0; const masukKg = p.masuk[merk] || 0; const pemegang = wadahPemegang(merk);
  // putaran 27: beras nama ini di WADAH = bagiannya di komposisi SEMUA wadah (model lama: isi wadah senama seluruhnya milik nama wadah — angka yang sama)
  const bagian = (siap && siap.bagian) || wbBagianMerk();
  const diBelakang = wdB2(kolam.reduce((a, k) => a + k.sisaMentahKg, 0)); const diWadah = wdB2(bagian[merk] || 0);
  const namaKg = wdB2(buku.sisaKg - keluarKg + masukKg); const kg = wdB2(namaKg - diBelakang - diWadah); const berat = beratKarungBuka(merk);
  return { merk, adaBuku: true, bukuKg: buku.sisaKg, pindahKeluarKg: keluarKg, pindahMasukKg: masukKg, namaKg, diBelakangKg: diBelakang, diWadahKg: diWadah, kg, beratKarung: berat,
    karung: baKarungTumpukan(merk, kg, berat), punyaWadah: !!w || Math.abs(diWadah) > 0.0005, wadahDiketahui: !w || !!w.diketahui, karungDiketahui: kolam.length > 0, karungDiWadah: pemegang[0] || '', kolam: kolam.length, dipegang: pemegang.filter((x) => karungUntukWadah(x).dariCatatan),
    // lengkap = isi wadahnya diketahui, dan tiap wadah yang memegang karung nama ini sudah menandai karungnya (belum ditandai → angka ini perkiraan)
    lengkap: (!w || w.diketahui) && pemegang.every((x) => kolam.some((k) => k.lokasi === x)), minus: kg < -0.0001 };
}
/** Hitung satu isian takar (belum menulis): kg tiap merek, isi wadah jadinya, karung yang perlu dibuka. */
export function hitungTakar(merk, baris, s) {
  const atur = aturWadah(); const w = tinggiWadah(merk, s); const aktifW = wbAktif(merk); const bw = petaBukuWadah();
  const bersih = (baris || []).filter((x) => x && x.merk && Number(x.takar) > 0).map((x) => Object.assign({ merk: String(x.merk), takar: Math.round(Number(x.takar)) }, x.dari !== undefined && x.dari !== null ? { dari: String(x.dari) } : {}))
    // putaran 39: di wadah AKTIF, merek biasa yang dipilih untuk karung di belakang wadah (ini atau wadah aktif lain) = kolam bernama KUNCI BUKU karung belakangnya;
    // karung LAMA bernama merek (dibuka sebelum putaran ini) yang masih cukup untuk isian ini tetap dipakai sampai habis (jalur lama: pindah buku merek → wadah saat takar)
    .map((x) => { if (!aktifW || bw[x.merk]) return x; const di = x.dari === undefined || x.dari === null ? merk : String(x.dari); if (!di || !wbAktif(di)) return x;
      const lama = karungBelakang(x.merk, di); if (lama.diketahui && lama.sisaKg > 0.004) return x;   // 39c: masih bersisa → dihabiskan dulu (seadanya), bukan dilewati
      return Object.assign({}, x, { merk: wbKunciKB(di, x.merk), merkAsal: x.merk, dari: di }); });
  // baris boleh menyebut karung MANA di deretan yang diambil (dari = di belakang wadah mana / '' = karung lepas) — owner 23 Sep: satu takar dari E, satu dari D
  const sumber = bersih.map((x) => { const kgMinta = wdB2(x.takar * atur.takarKg); const dari = x.dari !== undefined && x.dari !== null ? String(x.dari) : lokasiSumber(x.merk, merk); const k = karungBelakang(x.merk, dari);
    const bukuBelakang = !!(bw[x.merk] && bw[x.merk].jenis === 'belakang') || !!x.merkAsal;
    // 39c (owner 30 Sep): karung di belakang DIHABISKAN dulu sampai bersih 0 — sisa yang tidak cukup satu takar dituang SEADANYA (kg = sisanya, walau kurang dari takaran),
    // bukan ditambal dari karung baru; karung baru dari tumpukan baru ditanya sesudah sisanya 0
    const seadanya = k.diketahui && k.sisaKg > 0.004 && k.sisaKg + 0.004 < kgMinta; const kg = seadanya ? wdB2(k.sisaKg) : kgMinta;
    // karung yang belum pernah ditandai TIDAK dibuka diam-diam — sisanya memang belum diketahui; kecuali karung belakang berbuku (39): belum ada = bukunya 0, karung baru dibuka dari tumpukan
    const kurang = seadanya ? 0 : k.diketahui ? kg - k.sisaKg : (bukuBelakang ? kg : 0);
    // 39b no. 7: karung sisihan / kemasan adukan dibuka punya buku sendiri tanpa tumpukan di belakangnya — karung "otomatis" tidak pernah dibuka untuknya
    // (dulu: karung hantu tanpa buku → buku khusus minus, stok kemasan lebih 1 unit). Sudah kosong → habisKhusus, susunTakarWadah menolak dengan kalimat.
    const jenisK = bw[x.merk] && bw[x.merk].jenis !== 'belakang' && bw[x.merk].jenis !== 'wadah' ? bw[x.merk].jenis : '';
    const buka = !jenisK && kurang > 0.0001 ? Math.ceil((kurang - 0.0001) / beratKarungBuka(x.merk)) : 0;
    return { merk: x.merk, merkAsal: x.merkAsal || wbMerkAsal(x.merk, bw), takar: x.takar, kg, kgMinta, seadanya, kurangKg: seadanya ? wdB2(kgMinta - kg) : 0, dari, karung: k, bukaKarung: buka, bukuBelakang,
      habisKhusus: jenisK && kurang > 0.0001 ? jenisK : '' }; });
  const takar = sumber.reduce((a, x) => a + x.takar, 0); const kg = wdB2(sumber.reduce((a, x) => a + x.kg, 0));
  const isiBaru = w && w.diketahui ? wdB2(w.sisaNyataKg + kg) : null;
  return { wadah: w, sumber, takar, kg, isiBaru, lewat: isiBaru !== null && isiBaru > atur.puncakKg + 0.0001, takarKg: atur.takarKg, puncakKg: atur.puncakKg, penuhKg: atur.penuhKg,
    banding: sumber.length > 1 ? sumber.map((x) => x.takar).join(' : ') : '' };
}
/** Berapa kali campuran ini harus diulang supaya wadah sampai targetKg (rata / menggunung) — dibulatkan ke BAWAH, tidak pernah melewati target. */
export function takarSampai(merk, baris, targetKg, s) {
  const atur = aturWadah(); const w = tinggiWadah(merk, s); if (!w || !w.diketahui) return null;
  const dasar = (baris && baris.length ? baris : resepWadah(merk)).filter((x) => Number(x.takar) > 0); const satu = dasar.reduce((a, x) => a + Number(x.takar), 0);
  if (!satu) return null;
  // perbandingan dasar = resep dibagi FPB-nya, supaya "2:1 × 8 putaran" tetap 2:1
  const fpb = (a, b) => (b ? fpb(b, a % b) : a); const g = dasar.reduce((a, x) => fpb(a, Math.round(Number(x.takar))), 0) || 1;
  const pola = dasar.map((x) => ({ merk: x.merk, takar: Math.round(Number(x.takar)) / g })); const polaTakar = pola.reduce((a, x) => a + x.takar, 0);
  const putaran = Math.max(0, Math.floor((targetKg - w.sisaNyataKg + 0.0001) / (polaTakar * atur.takarKg)));
  return pola.map((x) => ({ merk: x.merk, takar: x.takar * putaran }));
}
/** 39b no. 21: satu isian takar = satu kiriman — akun bukan-owner (s.batasDok dari akses.js, 0 = owner) paling banyak sekian dokumen. '' = muat. */
function alasanBatasTakar(s, dokumen, h) {
  const b = Number(s && s.batasDok) || 0; if (!(b > 0) || dokumen.length <= b) return '';
  const nb = h.sumber.reduce((a, x) => a + (x.bukaKarung || 0), 0);
  return 'Isian ini jadi ' + dokumen.length + ' catatan sekali kirim (' + h.sumber.length + ' karung' + (nb ? ', ' + nb + ' karung baru dibuka dari tumpukan' : '') + ') — akun bukan-owner paling banyak ' + b
    + '. Catat dua kali: turunkan sebagian karung ke 0 takar lalu CATAT, sesudah itu isi takar karung sisanya dan CATAT lagi.';
}
/**
 * CATAT ISI ULANG: takar-takar ini dituang ke wadah. Satu dokumen 'takar' (sumber[].dari = tempat karung asalnya) + dokumen 'karung' lebih dulu bila karung di tempat itu tidak cukup.
 * Takar dari karung SENAMA: alat ukur saja — buku tidak disentuh (literan tetap memotong buku saat TERJUAL; memotongnya lagi = dipotong dua kali).
 * Takar dari karung NAMA LAIN (keputusan owner A, 22 Sep): berasnya berpindah nama di BUKU — keluar dari karung asalnya, masuk ke nama wadah dengan
 * MODAL karung asalnya. Ditulis sebagai satu dokumen produksiKemasan 'jadi karung utuh' (sumberList = karung asal, merkTujuan = nama wadah): jalur
 * yang sudah dibaca hitungStokKarungPerMerk di DUA sistem (mesin beku tidak disentuh; pembuatannya dari layar Adukan dicabut 23 Agu, pembacaannya tetap).
 * Semua dokumen satu catat masuk satu writeBatch — ada semua atau tidak sama sekali.
 */
export function susunTakarWadah(merk, baris, w, s, opsi) {
  const r = takarWadahInti(merk, baris, w, s, opsi);
  // tinjauan 30 Sep (c): "buku kurang — tandai untuk dicocokkan?" tidak ditanyakan kalau isian ini TOH ditolak sesudah dijawab (mis. lewat batas catatan
  // sekali kirim akun bukan-owner) — dicoba seolah sudah ditandai; penolakan yang lain itu disebut lebih dulu, pertanyaannya tidak.
  if (r && r.perluTandai && !(opsi && opsi.tandai)) {
    const coba = takarWadahInti(merk, baris, w, s, Object.assign({}, opsi || {}, { tandai: true }));
    if (coba && coba.tolak && !coba.perluTandai) return { tolak: coba.tolak };
  }
  return r;
}
function takarWadahInti(merk, baris, w, s, opsi) {
  const atur = aturWadah();
  if (atur.daftar.indexOf(merk) < 0) return { tolak: merk + ' bukan wadah kotak — literannya diserok langsung dari karung' };
  const h = hitungTakar(merk, baris, s);
  if (!h.takar) return { tolak: 'Belum ada takar — ketuk + untuk tiap takar yang dituang' };
  if (!h.wadah.diketahui) return { tolak: 'Wadah ' + merk + ' belum pernah disamakan dengan kenyataan — tandai dulu isinya sekarang (rata / menggunung / angka), baru takarnya bisa dihitung' };
  if (h.lewat) return { tolak: 'Isian ini membuat wadah jadi ' + wdKG(h.isiBaru) + ', melebihi ' + wdKG(atur.puncakKg) + ' yang muat. Kurangi takarnya — layar tidak memotong diam-diam.' };
  if (h.sumber.length > WADAH_MAKS_RESEP) return { tolak: 'Campuran paling banyak ' + WADAH_MAKS_RESEP + ' karung berbeda' };
  const hk = h.sumber.filter((x) => x.habisKhusus);
  if (hk.length) { const bwH = petaBukuWadah(); return { tolak: hk.map((x) => (x.habisKhusus === 'karung' ? 'Karung sisihan wadah ' + ((bwH[x.merk] || {}).wadah || '') : 'Karung kemasan adukan ' + x.merk) + ' sudah kosong' + (x.karung.diketahui ? '' : ' / belum pernah ditandai')).join('; ')
    + ' — tidak ada karung baru yang bisa dibuka otomatis untuknya. ' + (hk.some((x) => x.habisKhusus === 'adukan') ? 'Buka satu kemasan adukan lagi dulu (Stok › karung di belakang › Hasil adukan), atau pilih karung lain.' : 'Pilih karung lain; kalau karungnya masih berisi, samakan dulu sisanya.') }; }
  const dokumen = [];
  const gudang = []; const aktifW = wbAktif(merk); let kurangTandai = 0;
  for (const x of h.sumber) { if (!x.bukaKarung) continue;
    // putaran 39: karung di belakang wadah AKTIF punya buku sendiri — karung baru dibuka = PINDAH BUKU merek asal → karung belakang (buku merek kurang → tolak / tandai)
    if (aktifW && x.bukuBelakang && x.dari) { const b = wbDokBukaKB(x.dari, x.merkAsal, x.bukaKarung, w, Object.assign({ otomatis: true }, opsi || {}), dokumen); if (b.tolak) return b; b.dokumen.forEach((d) => dokumen.push(d)); kurangTandai += b.kurang;
      gudang.push({ merk: x.merkAsal, kgKarung: b.berat, dariKg: b.buku, keKg: b.sesudahKg }); continue; }
    const berat = beratKarungBuka(x.merk); const t = tumpukanGudang(x.merk);
    for (let i = 0; i < x.bukaKarung; i++) dokumen.push({ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karung', merk: x.merk, kg: berat, otomatis: true }, x.dari ? { wadah: x.dari } : { lepas: true }) });
    if (t.adaBuku) gudang.push({ merk: x.merk, kgKarung: berat, dariKg: t.kg, keKg: wdB2(t.kg - berat * x.bukaKarung) }); }
  // putaran 28 (owner 28 Sep): wadah berstok sendiri — takar MEMINDAHKAN BUKU dari karung asalnya ke buku wadah (modal ikut), satu dokumen
  // pindah buku untuk semua karung dalam isian ini; literannya nanti cuma memotong buku wadah. Karung tanpa buku ditolak (berasnya tidak boleh muncul dari
  // udara di buku wadah). Putaran 39: sumbernya buku KARUNG BELAKANG (lahir/diisi di kiriman ini juga terhitung — keadaan dihitung seolah sudah tertulis).
  if (aktifW) {
    const lahirKini = {}; dokumen.forEach((d) => { if (d.koleksi === 'batchMasuk') (d.data.merkList || []).forEach((r) => { lahirKini[r.merk] = true; }); });
    const stokT = hitungStokKarungPerMerk(); const tanpa = h.sumber.filter((x) => !stokT[x.merk] && !lahirKini[x.merk]);
    if (tanpa.length) return { tolak: 'Karung ' + tanpa.map((x) => x.merkAsal || x.merk).join(', ') + ' tidak punya buku di gudang — catat barang masuknya dulu, baru takarnya bisa memindah buku ke stok wadah' };
    const idT = w.idUnik(); const kunci = wbKunci(merk); const namaS = (x) => x.merkAsal || x.merk;
    const pindah = denganCacheSementara(dokumen, () => wbDokPindah(h.sumber.map((x) => ({ merk: x.merk, kg: x.kg })), kunci, w, { takarId: idT, keterangan: 'Takar wadah ' + merk + ': ' + h.sumber.map((x) => namaS(x) + ' ' + wdKG(x.kg)).join(' + ') + ' → ' + kunci }));
    const lahir = wbDokLahir([{ merk: kunci, stokWadah: merk }], w); if (lahir) dokumen.push(lahir);
    dokumen.push({ koleksi: 'wadahLiteran', data: { id: idT, tanggal: w.tanggal, jam: w.jam, tipe: 'takar', wadah: merk, takar: h.takar, kgPerTakar: atur.takarKg, kg: h.kg, takaran: 'takar',
      sumber: h.sumber.map((x) => Object.assign({ merk: x.merk, takar: x.takar, kg: x.kg, dari: x.dari }, x.merkAsal && x.merkAsal !== x.merk ? { merkAsal: x.merkAsal } : {}, x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})), stokWadah: kunci, produksiId: pindah.data.id } });
    dokumen.push(pindah);
    const lewatA = alasanBatasTakar(s, dokumen, h); if (lewatA) return { tolak: lewatA };
    const dibukaA = h.sumber.filter((x) => x.bukaKarung); const butaA = h.sumber.filter((x) => !x.karung.diketahui && !x.bukuBelakang);
    const stokS = denganCacheSementara(dokumen.filter((d) => d.koleksi !== 'wadahLiteran' || d.data.id !== idT), () => hitungStokKarungPerMerk());
    const minusA = h.sumber.filter((x) => !x.bukuBelakang && ((stokS[x.merk] || {}).sisaKg || 0) - x.kg < -0.004);
    // owner 7 Okt: karung di belakang yang dituang habis = karung bekas +1 (akun bukan-owner: dititip, owner mencatatnya)
    return wbSertakanKarungBekas({ dokumen, hitung: h, gudang, pindahBuku: pindah.data, tandai: kurangTandai > 0.004, kurang: wdB2(kurangTandai),
      patch: { kabar: 'Wadah ' + merk + ' diisi ' + h.takar + ' takar = ' + wdKG(h.kg) + (h.sumber.length > 1 ? ' (' + h.sumber.map((x) => 'karung ' + namaS(x) + ' ' + x.takar).join(' + ') + ')' : ' dari karung ' + namaS(h.sumber[0])) + ' → isinya ±' + wdKG(h.isiBaru) + (h.sumber.some((x) => x.seadanya) ? ' · SEADANYA: ' + h.sumber.filter((x) => x.seadanya).map((x) => 'karung ' + (x.merkAsal || x.merk) + ' tinggal ' + wdKG(x.kg) + ' dari ' + wdKG(x.kgMinta) + ' yang diminta').join(', ') + ' — karungnya kini bersih 0, karung baru dari tumpukan ditanya sesudah ini' : '')
        + ' · BUKU: ' + h.sumber.map((x) => (x.bukuBelakang ? 'karung belakang ' + namaS(x) : x.merk) + ' −' + wdKG(x.kg)).join(', ') + ' → ' + kunci + ' +' + wdKG(h.kg) + ' (modal ikut)'
        + (dibukaA.length ? ' · karung di belakang habis: ' + dibukaA.map((x) => x.bukaKarung + ' karung ' + namaS(x)).join(', ') + ' diambil dari tumpukan' + (gudang.length ? ' gudang (' + gudang.map((g) => g.merk + ' ' + wdKG(g.dariKg) + ' → ' + wdKG(g.keKg)).join(', ') + ')' : '') : '')
        + (kurangTandai > 0.004 ? ' · buku merek KURANG ' + wdKG(kurangTandai) + ' — DITANDAI untuk dicocokkan (dibiarkan minus sampai dihitung)' : '')
        + (minusA.length ? ' · buku ' + minusA.map((x) => x.merk).join(', ') + ' jadi MINUS — cocokkan tumpukannya' : '')
        + (butaA.length ? ' · karung terbuka ' + butaA.map((x) => x.merk).join(', ') + ' belum pernah ditandai, jadi sisanya belum bisa digambar' : ''), kabarAwas: !!minusA.length || kurangTandai > 0.004 } }, w, { staf: Number(s && s.batasDok) > 0 });
  }
  // putaran 27 (Bagian 5, owner 27 Sep): takar TIDAK lagi memindahkan buku ke nama wadah — kg tiap takar tetap milik MEREK ASAL karungnya (komposisi wadah);
  // literannya nanti memotong buku merek-merek asal itu saat terjual. Dokumen takar bertanda bukuAsal. (Pindah buku lama tetap terbaca untuk catatan lama.)
  // (catatan lama: dulu takar lintas nama menulis produksiKemasan jadi-karung-utuh + produksiId — tetap terbaca oleh pindahNama/komposisi.)
  const idTakar = w.idUnik();
  dokumen.push({ koleksi: 'wadahLiteran', data: { id: idTakar, tanggal: w.tanggal, jam: w.jam, tipe: 'takar', wadah: merk, takar: h.takar, kgPerTakar: atur.takarKg, kg: h.kg,
    sumber: h.sumber.map((x) => Object.assign({ merk: x.merk, takar: x.takar, kg: x.kg, dari: x.dari }, x.seadanya ? { seadanya: true, kgMinta: x.kgMinta } : {})), bukuAsal: true } });
  const lewatL = alasanBatasTakar(s, dokumen, h); if (lewatL) return { tolak: lewatL };
  const dibuka = h.sumber.filter((x) => x.bukaKarung); const buta = h.sumber.filter((x) => !x.karung.diketahui);
  const lintas = h.sumber.some((x) => x.merk !== merk);
  return wbSertakanKarungBekas({ dokumen, hitung: h, gudang, pindahBuku: null,
    patch: { kabar: 'Wadah ' + merk + ' diisi ' + h.takar + ' takar = ' + wdKG(h.kg) + (h.sumber.length > 1 || lintas ? ' (' + h.sumber.map((x) => 'karung ' + x.merk + ' ' + x.takar).join(' + ') + ')' : '') + ' → isinya ±' + wdKG(h.isiBaru) + (h.sumber.some((x) => x.seadanya) ? ' · SEADANYA: ' + h.sumber.filter((x) => x.seadanya).map((x) => 'karung ' + (x.merkAsal || x.merk) + ' tinggal ' + wdKG(x.kg) + ' dari ' + wdKG(x.kgMinta) + ' yang diminta').join(', ') + ' — karungnya kini bersih 0, karung baru dari tumpukan ditanya sesudah ini' : '')
      + (dibuka.length ? ' · karung di belakang habis: ' + dibuka.map((x) => x.bukaKarung + ' karung ' + x.merk).join(', ') + ' diambil dari tumpukan' + (gudang.length ? ' gudang (' + gudang.map((g) => g.merk + ' ' + wdKG(g.dariKg) + ' → ' + wdKG(g.keKg)).join(', ') + ')' : '') : '')
      + (lintas ? ' · buku tiap merek TIDAK dipindah — isinya tercatat per merek asal, literannya memotong buku merek asal saat terjual' : '')
      + (buta.length ? ' · karung terbuka ' + buta.map((x) => x.merk).join(', ') + ' belum pernah ditandai, jadi sisanya belum bisa digambar' : ''), kabarAwas: false } }, w, { staf: Number(s && s.batasDok) > 0 });
}

/**
 * DERETAN karung terbuka di belakang deretan wadah (foto toko 23 Sep: karung 50 kg yang sudah dibuka berjajar di belakang kotak literan):
 * urut menurut posisi wadah W1..Wn (karung yang dipegang tiap wadah), lalu karung lepas / yatim. Satu wadah boleh diisi dari karung mana pun di deretan ini.
 */
export function deretanKarung() {
  const atur = aturWadah(); const out = []; const ada = {};
  atur.daftar.forEach((w, i) => { const kn = karungUntukWadah(w); if (!kn.merk) return; const k = karungBelakang(kn.merk, w); ada[k.merk + '|' + k.lokasi] = 1;
    out.push(Object.assign({}, k, { no: 'W' + (i + 1), letak: 'di belakang wadah ' + w, dicatat: kn.dariCatatan, label: k.merk + (k.diketahui ? ' ±' + wdKG(k.sisaKg) : ' ?') })); });
  const bw = petaBukuWadah();   // putaran 28: karung sisihan / bongkaran wadah = karung lepas bernama 'Karung wadah <nama>' · 39: karung belakang bernama kuncinya, tampil merek asalnya
  semuaKarungTerbuka().forEach((k) => { if (ada[k.merk + '|' + k.lokasi] || k.sisaMentahKg <= 0.0001) return; ada[k.merk + '|' + k.lokasi] = 1;
    const b = bw[k.merk]; const letak = k.lokasi ? (b && b.jenis === 'belakang' ? 'karung ' + b.merk + ' di belakang wadah ' + k.lokasi : 'dulu di belakang wadah ' + k.lokasi) : b && b.jenis === 'karung' ? 'karung sisihan wadah ' + b.wadah : b && b.jenis === 'adukan' ? 'kemasan hasil adukan yang dibuka' : 'karung lepas (bahan campuran)';
    out.push(Object.assign({}, k, { no: '', letak, dicatat: true, label: k.merk + ' ±' + wdKG(k.sisaKg) })); });
  out.forEach((k) => { const b = bw[k.merk]; if (b && b.jenis === 'belakang' && b.merk) { k.merkAsal = b.merk; k.label = b.merk + (k.diketahui ? ' ±' + wdKG(k.sisaKg) : ' ?'); } });
  return out;
}
/** Tambah satu takar dari karung tertentu di deretan ke draf isian wadah (baris = merk + dari). */
export function tambahTakarDari(baris, merk, dari) {
  const d = (baris || []).map((x) => Object.assign({}, x)); const L = String(dari || '');
  const b = d.find((x) => x.merk === merk && String(x.dari === undefined || x.dari === null ? '' : x.dari) === L && x.dari !== undefined);
  if (b) b.takar += 1; else { const kosong = d.find((x) => x.merk === merk && x.dari === undefined && !(x.takar > 0)); if (kosong) { kosong.takar = 1; kosong.dari = L; } else d.push({ merk, takar: 1, dari: L }); }
  return d;
}

// ---------- BELANJA TERAKHIR orang bernama (owner 23 Sep): di jalur Sering, ketuk untuk mengulang dengan harga HARI INI ----------
const jlHariKe = (iso) => Math.round(new Date(String(iso) + 'T00:00:00Z').getTime() / 86400000);
/** Nota-nota terakhir orang yang sedang tertulis di keranjang (n terbaru), tiap nota = baris-barisnya. Tanpa nama → kosong. */
export function pembelianTerakhir(s, n) {
  const k = kunciPelanggan(s.pelanggan); if (!k) return [];
  const per = {}; ambilPenjualan().forEach((p) => { if (kunciPelanggan(p.namaPelanggan) !== k) return; const g = jlKunciNota(p);
    if (!per[g]) per[g] = { grup: g, tanggal: p.tanggal || '', jam: '', cara: bakuCaraBayar(p.caraBayar), baris: [], total: 0 }; per[g].baris.push(p); per[g].total += p.hargaTotal || 0; if (String(p.jam || '') > per[g].jam) per[g].jam = String(p.jam || ''); });
  const kini = jlHariKe(hariIniIso(s.sekarang));
  return Object.keys(per).map((g) => per[g]).sort((a, b) => (b.tanggal + b.jam).localeCompare(a.tanggal + a.jam)).slice(0, n || 3)
    .map((x) => Object.assign(x, { teks: x.baris.map(ringkasBaris).join(' + '), hariLalu: x.tanggal ? kini - jlHariKe(x.tanggal) : null }));
}
/** Ulangi satu nota lama ke keranjang: tiap barisnya dicari di rak SEKARANG (harga hari ini); yang tidak ada / melampaui stok dilewati dan DISEBUT. */
export function ulangiPembelian(s, rak, grup) {
  const nota = pembelianTerakhir(s, 12).find((x) => x.grup === String(grup)); if (!nota) return { kabar: 'Nota itu tidak ketemu di catatan ' + s.pelanggan, kabarAwas: true };
  return ulangiBarisNota(s, rak, nota);
}
/** Paket QR kedua (owner 26 Nov 2026): "Ulangi belanja ini" dari lembar struk (struk di-scan / dibuka dari Riwayat) — nota mana pun, bukan hanya 12 terakhir.
 *  nota = { tanggal, baris } (baris nota yang MASIH BERLAKU); jalannya sama persis dengan ulangiPembelian (rak sekarang, harga hari ini, dilewati disebut). */
export function ulangiBarisNota(s, rak, nota) {
  if (!nota || !(nota.baris || []).length) return { kabar: 'Nota itu tidak punya baris yang masih berlaku', kabarAwas: true };
  const peta = {}; [].concat(rak.karung.map((c) => Object.assign({}, c, { id: 'karung|' + c.kunci + '|' + c.berat })), rak.kemasan.map((c) => Object.assign({}, c, { id: 'kemasan|' + c.kunci })), rak.literan.map((c) => Object.assign({}, c, { id: 'literan|' + c.kunci })),
    rak.repack.map((c) => Object.assign({}, c, { id: 'repack|' + c.kunci })), rak.wadah.map((c) => Object.assign({}, c, { id: 'wadah|' + c.kunci }))).forEach((c) => { peta[c.id] = c; });
  let sn = Object.assign({}, s, { keranjang: s.keranjang.slice(), urutBaris: s.urutBaris, rpWadah: '', rpLembar: '', rpUpah: '', namaRepack: '' }); const masuk = [], lewat = [];
  gabungTakaran(nota.baris).forEach((p) => { const id = kunciBaris(p); const c = id ? peta[id] : null; if (!c) { lewat.push(ringkasBaris(p) + ' (tidak ada di rak sekarang)'); return; }
    if (p.penggantiRetur) { lewat.push(ringkasBaris(p) + ' (pengganti retur, tidak diulang)'); return; }
    const j = p.jenis === 'kemasan' ? (p.jumlahUnit || 0) - (p.bonusUnit || 0) : p.jenis === 'karung' ? (p.jumlahKarung || 0) : p.jenis === 'literan' ? (p.jumlahLiter || 0) : p.jenis === 'repacking' ? (p.totalKg || 0) : (p.jumlahUnit || 0);
    const r = masukkan(Object.assign(sn, { pilih: c, ketik: '', namaRepack: p.jenis === 'repacking' ? (p.namaProduk || '') : '' }), j);
    if (r.keranjang) { sn = Object.assign(sn, { keranjang: r.keranjang, urutBaris: r.urutBaris }); masuk.push(ringkasBaris(p)); } else lewat.push(ringkasBaris(p) + ' — ' + (r.kabar || 'ditolak')); });
  sinkronKeranjang(s);
  if (!masuk.length) return { kabar: 'Tidak ada yang bisa diulang dari nota ' + tanggalPendek(nota.tanggal) + ': ' + lewat.join('; '), kabarAwas: true };
  return { keranjang: sn.keranjang, urutBaris: sn.urutBaris, pilih: null, lembar: null, ketik: '', kabar: 'Belanja ' + tanggalPendek(nota.tanggal) + ' diulang: ' + masuk.join(', ') + (lewat.length ? ' · dilewati: ' + lewat.join('; ') : '') + ' — dihitung dengan harga hari ini, bukan harga waktu itu', kabarAwas: lewat.length > 0 };
}
// ---------- BENANG di meja (owner 23 Sep: ojek yang belanja untuk orang lain): nama yang tertulis biasanya datang untuk siapa ----------
/** Bila nama di keranjang tercatat "biasa datang untuk" orang lain (pelangganTitip), tawarkan mencatat atas nama yang punya urusan. */
export function saranBenang(nama) {
  const k = kunciPelanggan(nama); if (!k) return null;
  const titip = cacheMentah('titip').filter((t) => t.dari === k && t.untuk).sort((a, b) => (b.kali || 0) - (a.kali || 0) || String(b.tanggal || '').localeCompare(String(a.tanggal || ''))); if (!titip.length) return null;
  const t = titip[0]; const kartu = ambilPelangganCatatan().find((c) => kunciPelanggan(c.nama || c.id) === t.untuk);
  let namaUntuk = kartu ? String(kartu.nama || kartu.id) : ''; if (!namaUntuk) { let idT = 0; ambilPenjualan().forEach((p) => { if (kunciPelanggan(p.namaPelanggan) === t.untuk && (Number(p.id) || 0) >= idT) { idT = Number(p.id) || 0; namaUntuk = String(p.namaPelanggan).trim(); } }); }
  if (!namaUntuk || kunciPelanggan(namaUntuk) === k) return null;
  return { dari: String(nama).trim(), untuk: namaUntuk, apa: String(t.apa || ''), kali: Number(t.kali) || 1, teks: String(nama).trim() + ' biasanya datang untuk ' + namaUntuk + (t.apa ? ' (' + t.apa + ', ' + (Number(t.kali) || 1) + '×)' : '') };
}

/**
 * KEMBALIKAN karung terbuka ke tumpukan (owner 23 Sep: karung lepas / yatim yang salah dibuka atau sudah dipindah lagi ke tumpukan).
 * Kalau sejak titik terakhir belum ada takar yang diambil dari karung itu dan yang ada cuma catatan "buka" → catatan bukanya DIHAPUS (tumpukan gudang pulih persis,
 * papan kapur tidak lagi menyebutnya). Kalau sudah ada takar / titik samakan → ditulis karungIsi 0 bertanda `dikembalikan` (sisanya kembali ke tumpukan lewat hitungan).
 * Ketukan kedua (yakin) wajib — ini mengubah angka tumpukan.
 */
export function susunKembalikanKarung(merk, lokasi, w, yakin, opsi) {
  const L = String(lokasi || ''); const k = karungBelakang(merk, L);
  if (!k.diketahui) return { tolak: 'Karung ' + merk + ' itu belum pernah ditandai — tidak ada yang perlu dikembalikan' };
  const daftar = aturWadah().daftar; const semua = ambilWadahLiteran(); const diSini = (d) => d.merk === merk && wdLokasiDoc(d, daftar) === L;
  const dasar = wdTerbaru(semua.filter((d) => d.tipe === 'karungIsi' && diSini(d))); const buka = semua.filter((d) => d.tipe === 'karung' && diSini(d) && (!dasar || wdSesudah(d, dasar)));
  const mulai = dasar || buka.reduce((a, x) => (!a || wdSesudah(a, x) ? x : a), null);
  const adaTakar = mulai && semua.some((t) => t.tipe === 'takar' && wdSesudah(t, mulai) && (t.sumber || []).some((x) => x.merk === merk && wdLokasiSumber(x, daftar) === L && Number(x.kg) > 0));
  const letak = L ? 'di belakang wadah ' + L : 'karung lepas';
  // putaran 39c: karung BERBUKU (kunci karung belakang, 39) — bukunya ikut kembali ke buku merek asal (pindah KB → merek sebesar sisa kolam); catatan bukanya tidak dihapus
  const bwS = petaBukuWadah()[merk]; const berbuku = !!(bwS && bwS.jenis === 'belakang' && bwS.merk);
  const bersih = !berbuku && !dasar && buka.length && !adaTakar;
  // audit 39b no. 5: yang dipindah balik = BUKU karung belakang di tempat ini (dulu sisa catatan: selisih catatan vs buku tertinggal di buku yang karungnya sudah tidak ada).
  // Buku minus (takar melebihi buku) → dipindah dari buku merek asal supaya buku karung belakang tetap 0. Nilai stok & laba tidak bergeser (pindah buku, modal ikut).
  const bukuKB = berbuku ? wdB2(((hitungStokKarungPerMerk()[merk] || {}).sisaKg || 0) - semuaKarungTerbuka().reduce((a, x) => a + (x.merk === merk && x.lokasi !== L ? (x.sisaMentahKg || 0) : 0), 0)) : 0;
  const nama = berbuku ? bwS.merk : merk; const bedaKB = berbuku && Math.abs(bukuKB - k.sisaMentahKg) > 0.05;
  // tinjauan H6: ketukan pertama menyebut angka yang BENAR-BENAR dipindah (buku); catatannya disebut bila beda
  if (!yakin) return { tolak: 'Ketuk sekali lagi untuk mengembalikan karung ' + nama + ' (' + letak + ', sisa ±' + wdKG(k.sisaKg) + ') ke tumpukan gudang — ' + (bersih ? buka.length + ' catatan buka karungnya dihapus, tumpukan ' + merk + ' pulih ' + wdKG(buka.reduce((a, x) => a + (Number(x.kg) || KARUNG_BELAKANG_KG), 0)) : (berbuku ? 'buku karung belakang ' + wdKG(bukuKB) + ' dipindah balik ke buku ' + nama + (bedaKB ? ' (catatan karungnya ±' + wdKG(k.sisaKg) + ' — selisihnya ketahuan saat tumpukan ' + nama + ' dicocokkan)' : '') : 'sisanya ' + wdKG(k.sisaKg) + ' dihitung kembali ke tumpukan')), perluYakin: true };
  if (bersih) return { hapus: buka.map((d) => ({ koleksi: 'wadahLiteran', id: d.id })), dokumen: [], patch: { kabar: 'Karung ' + merk + ' (' + letak + ') dikembalikan: ' + buka.length + ' catatan buka karung dihapus, tumpukan gudang ' + merk + ' pulih', kabarAwas: false, drPilih: null, krKetik: '' } };
  const dokumen = [{ koleksi: 'wadahLiteran', data: Object.assign({ id: w.idUnik(), tanggal: w.tanggal, jam: w.jam, tipe: 'karungIsi', merk, isiKg: 0, dikembalikan: true, sisaSebelumKg: k.sisaKg }, L ? { wadah: L } : { lepas: true }) }];
  if (berbuku && bukuKB > 0.004) dokumen.push(wbDokPindah([{ merk, kg: bukuKB }], bwS.merk, w, { kembaliTumpukan: L, keterangan: 'Karung ' + bwS.merk + ' dikembalikan ke tumpukan dari belakang wadah ' + L + ': ' + wdKG(bukuKB) + ' pindah buku ' + merk + ' → ' + bwS.merk }));
  if (berbuku && bukuKB < -0.004) dokumen.push(wbDokPindah([{ merk: bwS.merk, kg: wdB2(-bukuKB) }], merk, w, { kembaliTumpukan: L, keterangan: 'Karung ' + bwS.merk + ' dikembalikan dari belakang wadah ' + L + ' dengan buku minus ' + wdKG(-bukuKB) + ': pindah buku ' + bwS.merk + ' → ' + merk + ' supaya bukunya 0' }));
  // owner 7 Okt: karung yang sudah tercatat jadi karung bekas lalu dikembalikan ke tumpukan → kelahiran karung bekasnya dicabut di kiriman yang sama
  return wbSertakanKarungBekas({ dokumen, patch: { kabar: 'Karung ' + nama + ' (' + letak + ') dikembalikan ke tumpukan: ' + (berbuku ? 'buku karung belakang ' + wdKG(bukuKB) + ' dipindah balik ke buku ' + nama + (bedaKB ? ' (catatan karungnya ±' + wdKG(k.sisaKg) + ' — selisihnya ketahuan saat tumpukan ' + nama + ' dicocokkan)' : '') : 'sisa ±' + wdKG(k.sisaKg) + ' dihitung kembali ke tumpukan gudang ' + nama), kabarAwas: bedaKB, drPilih: null, krKetik: '' } }, w, opsi);
}
