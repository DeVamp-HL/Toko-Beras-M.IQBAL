// Panel EVALUASI USAHA (owner 2 Jan 2027) — Laporan › Evaluasi, akun owner saja. Angka, aturan & simpanan = evaluasi-logika.js; panel ini hanya menggambar & meneruskan
// ketukan. Periode yang sudah disimpan digambar dari angka BEKU-nya; yang belum dari hitungan hidup — bentuk datanya sama, jadi satu penyusun gambar untuk dua-duanya.
// Gerak: angka besar bergulir (data-gulir), batang margin per bulan tumbuh naik / turun, pita asal uang & pembeli ulang memanjang, baris masuk bergiliran.
import { h } from '../inti/dom.js';
import { RP, ANGKA, tanggalPendek } from '../inti/format.js';
import { klPctTeks } from './kpi-laba-logika.js';
import { EV_BATAS, EV_KOLOM_ORANG, EV_MAKS, EV_TUJUAN, evAngka, evBawaan, evDaftar, evDraf, evDrafRencana, evKalimatMargin, evKalimatModal, evKalimatUang, evKena, evNama, evOwner, evPeriode, evRencana, evSebelum, evSemua, evSimpanan,
  susunEvaluasi, susunHapusEvaluasi, susunRencana } from './evaluasi-logika.js';

const evpBelum = h`<span class="lp-mr-belum">—</span>`;
const evpLebar = (n, maks) => (maks > 0 ? Math.max(0, Math.min(100, Math.abs(n) / maks * 100)).toFixed(1) : '0');
const evpKurang = (X, apa) => h`<div class="${X && X.galat ? 'pita-info awas' : 'k2'}">${apa} belum bisa dihitung${X && X.kenapa ? ' — ' + X.kenapa : ''}.</div>`;

function evpKepala(s, key, P, S, A, kini) {
  const daftar = evDaftar(kini); const th = key.slice(0, 4); const tahun = daftar.filter((p) => p.jenis === 'tahun'); const kuartal = daftar.filter((p) => p.jenis === 'kuartal' && p.key.slice(0, 4) === th).reverse(); const punya = {}; evSemua().forEach((x) => { punya[x.key] = 1; });
  const cip = (p, nama) => h`<div class="seg ${p.key === key ? 'aktif' : ''}" data-aksi="evPilih" data-key="${p.key}" data-k="evp-${p.key}">${nama}${punya[p.key] ? ' ✓' : p.berjalan ? ' ···' : ''}</div>`;
  const st = S ? ['tersimpan', 'angka dibekukan ' + (S.tanggal ? tanggalPendek(S.tanggal) : '—')] : P.berjalan ? ['masih berjalan', 'bisa dilihat, belum bisa disimpan'] : P.selesai ? ['belum ditulis', P.jenis === 'tahun' && !P.arsip ? 'tulis sebelum tutup buku ' + P.key : 'tinggal ditulis putusannya'] : ['belum ada catatan', ''];
  return h`<div class="kartu hero" data-k="ev-hero" style="gap: 7px;"><div class="label">Evaluasi usaha · duduk, lihat, putuskan</div>
    <div class="lp-bulan" data-k="ev-tahun">${tahun.map((p) => cip(p, p.key))}</div>
    ${kuartal.length ? h`<div class="lp-bulan" data-k="ev-kuartal">${kuartal.map((p) => cip(p, evNama(p.key)))}</div>` : ''}
    <div><div class="lp-besar">${P.nama}</div><div class="k2">${P.ada ? tanggalPendek(P.dari) + ' – ' + tanggalPendek(P.sampai) : ''}${P.tengah ? ' · catatan toko baru mulai ' + tanggalPendek(P.dari) : ''}</div></div>
    <div class="ev-keadaan ${S ? 'sudah' : P.selesai ? 'tagih' : ''}" data-k="ev-keadaan"><i></i><div><b>${st[0]}</b><div class="k2">${st[1]}</div></div>
      ${P.selesai && !s.evDraf ? h`<div class="kaca-btn ${S ? '' : 'aktif emas'}" data-aksi="evTulis" data-key="${key}" data-k="ev-tulis">${S ? 'ubah tulisan' : 'TULIS EVALUASI'}</div>` : ''}</div>
    ${A.dini && P.berjalan ? h`<div class="pita-info" data-k="ev-dini">Baru berjalan ${A.nHari} hari. Satu kali bayar bon saja sudah membalik angkanya — pakai periode yang sudah selesai untuk memutuskan.</div>` : ''}
    <div class="k2">Hanya akun owner yang bisa membuka halaman ini.</div></div>`;
}

function evpTiga(A) {
  const M = A.modal || {}, G = A.margin || {}, U = A.uang || {}; const plus = M.ada && M.akhir > 0 && M.roe !== null; const maks = Math.max(1, ...((G.bulan || []).map((b) => Math.abs(b.pct || 0)))); const adaMinus = (G.bulan || []).some((b) => b.pct !== null && b.pct < 0);
  const modal = h`<div class="kartu" data-k="ev-modal" style="gap: 5px;"><div class="label">1 · Hasil atas modal sendiri <span class="lp-cip">ROE</span></div>
    <div class="lp-besar ${M.ada && M.akhir <= 0 ? 'rugi' : ''}">${plus ? h`${klPctTeks(M.roe)}` : 'belum bisa'}</div><div class="k2" data-k="ev-modal-k">${evKalimatModal(M)}</div>
    ${M.ada ? h`<div class="lp-terjun"><span>Harta toko</span><b>${RP(M.aset)}</b></div><div class="lp-terjun"><span>Utang<small> · ${klPctTeks(M.utangPct)} dari harta</small></span><b>${RP(M.kewajiban)}</b></div>
      <div class="lp-terjun jumlah"><span>Modal bersih</span><b class="${M.akhir < 0 ? 'rugi' : ''}"><span data-gulir="${M.akhir}">${RP(M.akhir)}</span></b></div>` : ''}
    ${M.laba === null || M.laba === undefined ? '' : h`<div class="lp-terjun"><span>Laba bersih periode ini</span><b class="${M.laba < 0 ? 'rugi' : ''}">${RP(M.laba)}</b></div>`}
    ${M.prive === null || M.prive === undefined ? '' : h`<div class="lp-terjun"><span>Diambil untuk pribadi</span><b>${RP(M.prive)}</b></div><div class="lp-terjun jumlah"><span>Tinggal di toko</span><b class="${M.tinggal < 0 ? 'rugi' : ''}">${RP(M.tinggal)}</b></div>`}
    ${M.ada && M.hasilHarta !== null ? h`<div class="k2">Pengganti yang selalu bisa dibaca: hasil atas seluruh harta ${klPctTeks(M.hasilHarta)} di periode ini${A.dini ? '' : ' (setara ' + klPctTeks(M.hasilHartaTahun) + ' setahun)'}.</div>` : ''}
    ${M.kasbon > 0 ? h`<div class="k2">Kasbon owner yang belum kembali ${RP(M.kasbon)} ikut dihitung sebagai harta toko.</div>` : ''}</div>`;
  const margin = h`<div class="kartu" data-k="ev-margin" style="gap: 5px;"><div class="label">2 · Margin usaha <span class="lp-cip">operating margin</span></div>
    <div class="lp-besar ${G.ada && G.usaha < 0 ? 'rugi' : ''}">${G.ada ? klPctTeks(G.pct) : 'belum bisa'}</div><div class="k2" data-k="ev-margin-k">${evKalimatMargin(G)}</div>
    ${(G.bulan || []).length ? h`<div class="ev-batang ${adaMinus ? '' : 'rata'}" data-k="ev-batang" style="--n: ${G.bulan.length};">${G.bulan.map((b, i) => h`<div class="${b.pct !== null && b.pct < 0 ? 'minus' : ''}" style="--urut: ${i};" data-k="evb-${b.key}" title="${b.pendek} · laba usaha ${RP(b.usaha)}"><b>${b.pct === null ? '—' : klPctTeks(b.pct)}</b><i><u style="height: ${b.pct === null ? 0 : (Number(evpLebar(b.pct, maks)) / (adaMinus ? 2 : 1)).toFixed(1)}%;"></u></i><span>${b.pendek}</span></div>`)}</div>` : ''}
    ${G.ada ? h`<div class="lp-terjun"><span>Omzet</span><b>${RP(G.omzet)}</b></div><div class="lp-terjun"><span>Laba kotor</span><b>${RP(G.kotor)}</b></div><div class="lp-terjun jumlah"><span>Laba usaha<small> · sesudah biaya toko, upah, susut</small></span><b class="${G.usaha < 0 ? 'rugi' : ''}"><span data-gulir="${G.usaha}">${RP(G.usaha)}</span></b></div>` : ''}
    <div class="kaca-btn kecil" data-aksi="tujuan" data-ke="laporan" data-keluarga="laba" data-tab="" data-lembar="" data-sistem="" style="align-self: flex-start;">rincian per bulan di Laba ›</div></div>`;
  const S = U.asal || {}; const maksA = Math.max(1, ...((S.baris || []).map((r) => Math.abs(r.n))));
  const uang = h`<div class="kartu" data-k="ev-uang" style="gap: 5px;"><div class="label">3 · Uang bebas <span class="lp-cip">free cash flow</span></div>
    <div class="lp-besar ${U.ada && U.bebas < 0 ? 'rugi' : ''}">${U.ada ? h`<span data-gulir="${U.bebas}">${RP(U.bebas)}</span>` : 'belum bisa'}</div><div class="${/Awas:/.test(evKalimatUang(U)) ? 'pita-info awas' : 'k2'}" data-k="ev-uang-k">${evKalimatUang(U)}</div>
    ${S.ada ? h`<div class="label" style="padding-top: 4px;">Dari mana datangnya${S.digeser ? ' · sejak ' + tanggalPendek(S.dari) : ''}</div>
      ${S.baris.map((r, i) => h`<div class="ev-asal ${r.n < 0 ? 'keluar' : ''} ${r.id === 'lain' ? 'lain' : ''}" style="--urut: ${i};" data-k="eva-${r.id}"><span>${r.nama}</span><b>${r.n > 0 ? '+' : ''}${RP(r.n)}</b><i><u style="width: ${evpLebar(r.n, maksA)}%;"></u></i></div>`)}
      <div class="lp-terjun jumlah"><span>Uang bebas${S.digeser ? ' sejak ' + tanggalPendek(S.dari) : ''}</span><b class="${S.bebas < 0 ? 'rugi' : ''}">${RP(S.bebas)}</b></div>
      ${S.digeser ? h`<div class="k2">Isi toko sebelum sistem mulai mencatat tidak diketahui, jadi asalnya baru bisa dirinci sejak ${tanggalPendek(S.dari)}.</div>` : ''}` : ''}
    ${U.ada ? h`<div class="label" style="padding-top: 4px;">Yang dikeluarkan dari hitungan · uang owner, bukan uang usaha</div>${U.rinci.length ? U.rinci.map((r, i) => h`<div class="lp-terjun" data-k="evo-${i}"><span>${r.nama}</span><b>${RP(r.n)}</b></div>`) : h`<div class="k2">Tidak ada uang yang mengalir dari atau ke owner.</div>`}
      <div class="k2">Kas bersih menurut Laporan ${RP(U.kasBersih)} − dari owner ${RP(U.dariOwner)} + ke owner ${RP(U.keOwner)} = ${RP(U.bebas)}.${U.belanjaModal ? ' Sudah dipotong beli aset tetap ' + RP(U.belanjaModal) + '.' : ''}</div>` : ''}</div>`;
  return { modal, margin, uang };
}

function evpProduk(A, s) {
  const P = A.produk || {}; if (!P.ada) return h`<div class="kartu" data-k="ev-produk" style="gap: 4px;"><div class="label">Produk · dibeli lagi atau tidak</div>${evpKurang(P, 'Per merek')}</div>`;
  const semua = !!s.evBuka.produk; const tampil = semua ? P.merek : P.merek.slice(0, 6);
  return h`<div class="kartu" data-k="ev-produk" style="gap: 2px;"><div class="label">Produk · dibeli lagi atau tidak</div>
    <div class="k2">Dihitung dari pembeli yang namanya dicatat: ${klPctTeks(P.cakupan)} omzet. Sisanya pembeli tanpa nama, tidak bisa diketahui beli lagi atau tidak.</div>
    ${tampil.map((m, i) => h`<div class="lp-mr-baris" style="--urut: ${i};" data-k="evm-${m.merek}"><div class="no">${i + 1}</div><div class="isi"><div>${m.merek}</div>
        <div class="k2">${m.pembeli ? ANGKA(m.ulang) + ' dari ' + ANGKA(m.pembeli) + ' pembeli beli lagi di hari lain' : 'belum ada pembeli bernama'}</div>
        <div class="k2">${m.tanpaPotonganPct === null ? '' : klPctTeks(m.tanpaPotonganPct) + ' laku tanpa potongan · '}omzet ${RP(m.omzet)}${m.untungKg === null ? '' : h` · <span class="${m.status === 'bawah' ? 'awas-teks' : ''}">untung ${RP(m.untungKg)}/kg</span>`}</div>
        <div class="lp-mr-pita"><span style="width: ${m.ulangPct === null ? 0 : Math.min(100, m.ulangPct)}%;"></span></div></div>
      <div class="n">${m.ulangPct === null ? evpBelum : h`<b>${klPctTeks(m.ulangPct)}</b>`}</div></div>`)}
    ${P.merek.length > 6 ? h`<div class="kaca-btn kecil" data-aksi="evBuka" data-apa="produk" data-k="ev-produk-buka" style="align-self: flex-start;">${semua ? 'tampilkan 6 teratas' : 'lihat ' + P.merek.length + ' merek teratas'}</div>` : ''}
    <div class="k2">Urut omzet terbesar${P.sisa ? '; ' + P.sisa + ' merek kecil lain tidak ditampilkan' : ''}. Pembeli yang sedikit membuat persennya gampang melompat.${P.targetKg ? ' Merah = untung di bawah target ' + RP(P.targetKg) + '/kg.' : ''}</div></div>`;
}

function evpTim(A, S, lalu) {
  const T = A.tim || {}; const catatan = S ? S.orang : {}; const angka = T.ada ? T.orang : []; const nama = angka.map((o) => o.nama).concat(Object.keys(catatan).filter((n) => !angka.some((o) => o.nama === n)));
  return h`<div class="kartu" data-k="ev-tim" style="gap: 2px;"><div class="label">Tim · siapa mengerjakan apa</div>${T.ada ? '' : evpKurang(T, 'Angka per orang')}
    ${nama.map((n, i) => { const o = angka.find((x) => x.nama === n); const c = catatan[n]; const J = lalu && lalu.orang[n] ? lalu.orang[n].janji : '';
      return h`<div class="lp-mr-baris" style="--urut: ${i};" data-k="evt-${n}"><div class="no">·</div><div class="isi"><div>${n}</div><div class="k2">${o ? o.kalimat : 'tidak ada catatan di periode ini'}</div>
        ${c ? EV_KOLOM_ORANG.filter((k) => c[k.id]).map((k) => h`<div class="k2"><b>${k.nama}:</b> ${c[k.id]}</div>`) : ''}
        ${J ? h`<div class="k2 tempo">Janji di evaluasi ${lalu.nama}: ${J} — sudah ditepati?</div>` : ''}</div><div class="n">${o ? h`<b>${ANGKA(o.nota)}</b>` : evpBelum}</div></div>`; })}
    ${T.ada && T.tanpaNama ? h`<div class="k2">${ANGKA(T.tanpaNama)} nota tanpa nama pencatat tidak masuk ke siapa pun.</div>` : ''}
    <div class="k2">Angka di kanan = jumlah nota. Angkanya cuma menunjukkan siapa mencatat apa, bukan siapa yang kerjanya bagus. Yang menilai tetap owner, waktu menulis evaluasi.</div></div>`;
}

function evpRencana(s, kini) {
  const R = evRencana(); const d = s.evRencanaDraf; let K = [], galat = ''; try { K = evKena(kini); } catch (e) { console.error('evaluasi batas', e); galat = String((e && e.message) || e); }
  if (d) return h`<div class="kartu lp-lembar" data-k="ev-rencana" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">Rencana B</div><div class="kaca-btn" data-aksi="evRencanaTutup">tutup</div></div>
    <div class="label">Toko ini ujungnya mau ke mana?</div><div class="lp-bulan" data-k="ev-tujuan">${EV_TUJUAN.map((t) => h`<div class="seg ${d.tujuan === t.id ? 'aktif' : ''}" data-aksi="evTujuan" data-t="${t.id}" data-k="evj-${t.id}">${t.nama}</div>`)}</div>
    <textarea class="ketik-nama ev-tulis" rows="2" maxlength="${EV_MAKS.teks}" placeholder="Ceritakan singkat — mis. sampai punya dua cabang, baru dipegang orang lain" data-ketik="evRencanaKetik" data-kolom="teks">${d.teks}</textarea>
    <div class="label">Kapan berhenti atau ganti arah?</div><textarea class="ketik-nama ev-tulis" rows="2" maxlength="${EV_MAKS.teks}" placeholder="Syaratnya — mis. kalau dua tahun berturut-turut modal bersih tetap turun" data-ketik="evRencanaKetik" data-kolom="syarat">${d.syarat}</textarea>
    <div class="label">Batas yang dijaga sistem · kosong = mati</div><div class="lp-kb-form" data-k="ev-batas-form">${EV_BATAS.map((x) => h`<label for="evB-${x.id}"><div>${x.nama} (${x.satuan})</div><div class="k2">${x.ket}</div></label><input id="evB-${x.id}" class="ketik-nama" type="text" inputmode="numeric" placeholder="mati" value="${d[x.id]}" data-ketik="evRencanaKetik" data-kolom="${x.id}">`)}</div>
    <div class="k2">Kena batas = muncul di sini dan di Pengingat. Sistem tidak menghapus atau menghentikan apa pun sendiri.</div><div class="utama" data-aksi="evRencanaSimpan" data-k="ev-rencana-simpan">SIMPAN</div></div>`;
  return h`<div class="kartu" data-k="ev-rencana" style="gap: 5px;"><div class="label">Rencana B · tujuan & batas berhenti</div>
    ${R.ada ? h`${R.tujuan || R.teks ? h`<div><b>${R.tujuanNama || 'Tujuan'}</b>${R.teks ? h`<div class="k2">${R.teks}</div>` : ''}</div>` : ''}${R.syarat ? h`<div class="k2"><b>Berhenti / ganti arah kalau:</b> ${R.syarat}</div>` : ''}`
      : h`<div class="k2">Belum ditulis. Paling gampang dipikirkan sekarang, waktu toko lagi baik-baik saja: ujungnya mau ke mana, dan kalau memburuk berhentinya di titik mana.</div>`}
    ${galat ? h`<div class="pita-info awas">Batas gagal diperiksa: ${galat}</div>` : ''}
    ${K.map((k, i) => h`<div class="pita-info awas" data-k="evk-${i}"><b>${k.teks}</b><div class="k2">${k.ket}</div></div>`)}
    ${EV_BATAS.map((x) => h`<div class="lp-terjun" data-k="evbt-${x.id}"><span>${x.nama}</span><b>${R.batas[x.id] ? R.batas[x.id] + ' ' + x.satuan : h`<span class="lp-mr-belum">mati</span>`}</b></div>`)}
    ${R.nyala && !K.length && !galat ? h`<div class="k2">Tidak ada batas yang kena sampai bulan lalu.</div>` : ''}
    <div class="kaca-btn aktif" data-aksi="evRencanaBuka" data-k="ev-rencana-buka" style="min-height: 40px;">${R.ada ? 'Ubah rencana B' : 'Tulis rencana B'}</div></div>`;
}

function evpLembar(s, A, lalu) {
  const d = s.evDraf; const M = EV_MAKS; const orang = Object.keys(d.orang);
  return h`<div class="kartu lp-lembar" data-k="ev-lembar" style="gap: 8px;"><div class="kepala-lembar"><div class="serif" style="font-size: 18px;">Evaluasi ${evNama(d.key)}</div><div class="kaca-btn" data-aksi="evTutup">tutup</div></div>
    ${lalu ? h`<div class="pita-info" data-k="ev-tagih"><b>Putusan ${lalu.nama}:</b> ${lalu.putusan}<div class="k2">Sudah dikerjakan?</div></div>` : ''}
    <textarea class="ketik-nama ev-tulis" rows="3" maxlength="${M.teks}" placeholder="Yang berjalan baik" data-ketik="evKetik" data-kolom="jalan">${d.jalan}</textarea>
    <textarea class="ketik-nama ev-tulis" rows="3" maxlength="${M.teks}" placeholder="Yang tidak berjalan / bikin boros" data-ketik="evKetik" data-kolom="macet">${d.macet}</textarea>
    ${orang.map((n) => h`<div class="ev-orang" data-k="evf-${n}"><div style="font-weight: 600;">${n}</div>${EV_KOLOM_ORANG.map((k) => h`<textarea class="ketik-nama ev-tulis" rows="1" maxlength="${M.orang}" placeholder="${k.nama}" data-ketik="evOrang" data-nama="${n}" data-kolom="${k.id}" data-k="evf-${n}-${k.id}">${d.orang[n][k.id]}</textarea>`)}</div>`)}
    <div class="label">Putusan · wajib</div><textarea class="ketik-nama ev-tulis" rows="3" maxlength="${M.teks}" placeholder="Apa yang dikerjakan di periode berikutnya" data-ketik="evKetik" data-kolom="putusan">${d.putusan}</textarea>
    <div class="k2">${d.ada ? 'Mengubah tulisan tidak mengganti angka yang sudah dibekukan.' : 'Waktu disimpan, semua angka di halaman ini dibekukan bersama putusannya. Nanti bisa dibandingkan dengan yang benar-benar terjadi.'}</div>
    <div class="utama" data-aksi="evSimpan" data-k="ev-simpan">SIMPAN EVALUASI</div></div>`;
}

function evpPutusan(s, S) {
  const daftar = evSemua(); if (!daftar.length) return h`<div class="kartu" data-k="ev-putusan" style="gap: 4px;"><div class="label">Putusan yang sudah ditulis</div><div class="k2">Belum ada. Evaluasi tanpa putusan cuma jadi bacaan, jadi putusannya wajib diisi waktu menyimpan.</div></div>`;
  return h`<div class="kartu" data-k="ev-putusan" style="gap: 4px;"><div class="label">Putusan yang sudah ditulis · ${daftar.length}</div>
    ${S ? h`<div class="ev-kutip" data-k="ev-kutip">${S.jalan ? h`<div class="k2"><b>Berjalan:</b> ${S.jalan}</div>` : ''}${S.macet ? h`<div class="k2"><b>Tidak berjalan:</b> ${S.macet}</div>` : ''}<div><b>Putusan:</b> ${S.putusan}</div>
      <div class="kaca-btn kecil ${s.yakinEv === S.key ? 'aktif awas' : ''}" data-aksi="evHapus" data-key="${S.key}" data-k="ev-hapus" style="align-self: flex-start;">${s.yakinEv === S.key ? 'KETUK LAGI · hapus' : 'hapus evaluasi ini'}</div></div>` : ''}
    ${daftar.filter((x) => !S || x.key !== S.key).map((x) => h`<div class="lp-mr-baris" data-aksi="evPilih" data-key="${x.key}" data-k="evs-${x.key}" style="cursor: pointer;"><div class="no">·</div><div class="isi"><div>${x.nama}</div><div class="k2">${x.putusan.split('\n')[0]}</div></div><div class="n"><span class="k2">${x.tanggal ? tanggalPendek(x.tanggal) : ''}</span></div></div>`)}</div>`;
}

/** Yang berubah antara angka beku dan hitungan sekarang (nota lama dibetulkan, dibatalkan, …) — disebut, angkanya tetap yang dibekukan. */
function evpGeser(S, kini) {
  if (!S || !S.angka) return ''; const H = evAngka(S.key, kini); const B = S.angka; const beda = [['omzet', B.margin, H.margin, 'omzet'], ['laba bersih', B.margin, H.margin, 'bersih'], ['uang bebas', B.uang, H.uang, 'bebas']].filter((r) => r[1] && r[2] && r[1].ada && r[2].ada && Math.abs(r[1][r[3]] - r[2][r[3]]) >= 1).map((r) => r[0] + ' ' + RP(r[1][r[3]]) + ' → ' + RP(r[2][r[3]]));
  return beda.length ? h`<div class="pita-info" data-k="ev-geser">Kalau dihitung ulang sekarang: ${beda.join(' · ')}. Catatan periode ini ada yang berubah sesudah evaluasinya disimpan; yang tampil di bawah tetap angka waktu disimpan.</div>` : '';
}

/** Laporan › Evaluasi. grid = penyusun kolom layar Laporan. */
export function gambarEvaluasi(s, L, kini, grid) {
  const daftar = evDaftar(kini); if (!daftar.length) return h`<section data-k="evaluasi"><div class="kartu" data-k="ev-kosong"><div class="label">Evaluasi usaha</div><div class="k2">Belum ada satu pun catatan toko untuk dievaluasi.</div></div></section>`;
  const key = s.evKey && daftar.some((p) => p.key === s.evKey) ? s.evKey : evBawaan(kini); const P = evPeriode(key, kini); const S = evSimpanan(key); const A = S && S.angka ? S.angka : evAngka(key, kini); const lalu = evSebelum(key, kini); const T = evpTiga(A);
  const kepala = h`${evpKepala(s, key, P, S, A, kini)}${evpGeser(S, kini)}${s.evDraf && s.evDraf.key === key ? evpLembar(s, A, lalu) : ''}`;
  const kaki = h`<div class="lp-kaki">Disusun dari catatan owner "Pelaku Usaha Harus Paham Ini" (video MALAKA, Ferry Irwandi). Angkanya dari mesin yang sama dengan Laba, Neraca, dan Arus kas; halaman ini tidak menambah atau mengubah catatan uang apa pun. Margin toko beras memang tipis — bandingkan dengan periode sendiri sebelumnya, bukan dengan contoh 30 % di video.</div>`;
  if (L === 'hp') return h`<section data-k="evaluasi">${kepala}${T.modal}${T.margin}${T.uang}${evpProduk(A, s)}${evpTim(A, S, lalu)}${evpRencana(s, kini)}${evpPutusan(s, S)}${kaki}</section>`;
  return h`<section data-k="evaluasi">${grid(L, [h`${kepala}${T.modal}${evpPutusan(s, S)}`, h`${T.margin}${T.uang}${evpRencana(s, kini)}`, h`${evpProduk(A, s)}${evpTim(A, S, lalu)}${kaki}`])}</section>`;
}

/** Ketukan panel evaluasi. */
export function aksiPanelEvaluasi({ set, st, tulis, waktu, kini }) {
  const ubah = (f) => { const d = st().evDraf; if (!d) return; const n = Object.assign({}, d, { orang: Object.assign({}, d.orang) }); f(n); set({ evDraf: n }); };
  return {
    evPilih: ({ key }) => set({ evKey: key, yakinEv: null, kabar: '' }),
    evBuka: ({ apa }) => set({ evBuka: Object.assign({}, st().evBuka, { [apa]: !st().evBuka[apa] }) }),
    evTulis: ({ key }) => set({ evKey: key, evDraf: evDraf(key, kini()), yakinEv: null, kabar: '' }),
    evTutup: () => set({ evDraf: null }),
    evKetik: (v, el) => ubah((d) => { d[el.dataset.kolom] = String(v).slice(0, EV_MAKS.teks); }),
    evOrang: (v, el) => ubah((d) => { const n = el.dataset.nama; if (!evOwner(n)) d.orang[n] = Object.assign({}, d.orang[n], { [el.dataset.kolom]: String(v).slice(0, EV_MAKS.orang) }); }),
    evSimpan: () => tulis(susunEvaluasi(st().evDraf || {}, waktu(), kini())),
    evHapus: async ({ key }) => { const r = susunHapusEvaluasi(key, waktu(), st().yakinEv === key); if (r.perluYakin) return set({ yakinEv: key, kabar: r.tolak, kabarAwas: false }); await tulis(r); },
    evRencanaBuka: () => set({ evRencanaDraf: evDrafRencana(), kabar: '' }), evRencanaTutup: () => set({ evRencanaDraf: null }),
    evTujuan: ({ t }) => { const d = st().evRencanaDraf; if (d) set({ evRencanaDraf: Object.assign({}, d, { tujuan: d.tujuan === t ? '' : t }) }); },
    evRencanaKetik: (v, el) => { const d = st().evRencanaDraf; if (d) set({ evRencanaDraf: Object.assign({}, d, { [el.dataset.kolom]: String(v).slice(0, EV_MAKS.teks) }) }); },
    evRencanaSimpan: () => tulis(susunRencana(st().evRencanaDraf || {}, waktu())),
  };
}
