# Runtime Bahasa Nusantara untuk PlaUjiToko

Perintah Bos 26 Desember 2026: runtime Bahasa Nusantara
sendiri menggantikan runtime C untuk toko, satu-satu
tahapnya, tiap tahap dibuktikan di komputer sebelum lanjut,
tampilan tidak berubah, isi hanya kebutuhan toko, rapi
untuk Play Protect. Belum selesai sebelum aplikasi uji
jalan di HP Bos.

## Tahap 1 — VM bytecode Nusantara (terbukti 26 Des 2026)

Folder `runtime-nusantara/`, 10 berkas pendek, 1.912 baris:
byte, nilai berlabel jenis, JSON sendiri, fungsi bawaan,
tuan rumah tiruan toko, pemuat bytecode NUS1, inti VM,
opcode 0-21, opcode 22-37, pintu masuk. Seluruh 38 opcode
dengan semantik sama seperti VM C: lingkup berantai dengan
cadangan global, closure berbagi lingkup, kelas turunan
dengan bidang bawaan disalin dalam, coba/lempar melintasi
fungsi, batas langkah dan kedalaman sama.

Bukti `uji-runtime/bangun-uji-runtime.py`, keluaran VM
Nusantara dibandingkan persis dengan VM C pada bytecode
yang sama dan tuan rumah tiruan yang sama:

- Runtime dikompilasi penyusun Nusantara identik byte demi
  byte dengan benih Python (43.034 byte).
- Program uji dasar (closure, kelas, coba/lempar, kamus,
  JSON, bawaan): 27 baris keluaran identik.
- PlaUjiToko sungguhan, katalog tiruan 11 aplikasi: utama,
  gambar kelompok, Segarkan, masuk kelompok, rincian,
  Perbarui, unduhan 50 persen, Batal, Coba lagi, pasang,
  Tentang, Baca selengkapnya, Kembali, Lepas: 440 baris
  keluaran identik termasuk catatan panggilan tuan rumah,
  dan berkas katalog tersimpan serta tanda notifikasi yang
  ditulis sama persis.
- Waktu di komputer: VM C 0,01 detik, VM Nusantara 0,36
  detik untuk skenario toko yang sama. VM Nusantara masih
  ditafsirkan VM C desktop pada tahap ini; itu benih jujur,
  belum pengganti runtime C di APK.

APK uji-v0.6, PLA Store resmi, dan katalog tidak diubah
pada tahap ini.

## Tahap 2 — Mesin tuan rumah toko di Nusantara (terbukti 26 Des 2026)

Folder `mesin-toko/`, 9 berkas pendek, 773 baris: keadaan
dan tetapan, paket dan verifikasi, unduhan, notifikasi dan
jadwal, katalog tersimpan, pemeriksaan latar, intent,
pintu host, penggabung. Keputusan dan teks status sama
seperti mesin C `jalur_toko.h`:

- Unduhan: hanya alamat GitHub resmi PLA, persen/byte/
  kecepatan/sisa detik, Batal sungguhan diperiksa sebelum
  tiap potongan, lanjut sesudah putus dengan rentang
  (kode 206 lanjut, kode 2xx lain mulai dari awal, kode
  lain gagal dengan sebab), pengumuman TalkBack hanya
  tiap kelipatan 25 persen, gambar ulang tiap 500 ms.
- Verifikasi sebelum pasang, urutan penolakan sama:
  pengelola paket tidak ada, berkas rusak, paket tidak
  cocok katalog, versi di bawah katalog, versi di bawah
  terpasang, penandatangan tidak terbaca, tanpa
  penandatangan, sidik jari bukan kunci PLA resmi yang
  dipaku sebagai tetapan. Satu pencet: Android 12 ke atas
  tanpa aksi pengguna lagi, Android 13 ke atas sumber toko.
- Tombol Instal aplikasi/Perbarui aplikasi/Buka dan Lepas
  aplikasi dari versi terpasang melawan versi katalog.
- Notifikasi pembaruan satu id tetap, hilang sendiri
  10 menit, ketuk membuka aplikasi; tanda gabungan paket
  dan versi membuat pembaruan yang sama diberitahukan
  sekali saja, tanda hanya ditulis sesudah notifikasi
  berhasil. Alarm periksa tidak persis tiap 12 jam,
  pemeriksaan latar mengurai katalog dengan pengurai JSON
  sendiri dan hanya memberitahu pembaruan sungguhan.
- Katalog tersimpan: yang sah dan berisi aplikasi disimpan
  di folder aplikasi, yang rusak/kosong tidak menimpa.
- Intent: hidup ulang HP menjadwalkan periksa, alarm
  memeriksa lalu menjadwalkan lagi, menunggu persetujuan
  membuka satu konfirmasi sistem, status akhir pasang/
  lepas diumumkan dengan sebab yang sama seperti C.

Jembatan Android yang tersisa, disebut jujur satu-satu,
hanya panggilan mentah tanpa keputusan: ukuran layar;
gambar latar/kotak/kotak bulat/teks; catat tombol dan
status untuk label TalkBack; folder aplikasi; ABI dan SDK
HP; versi dan nama versi terpasang; buka aplikasi; lepas
lewat pemasang sistem; baca info APK (paket, versi, sidik
jari penandatangan); sesi pemasangan sistem; ambil teks
jaringan; ukuran berkas; jam milidetik; buka sambungan
unduhan, pindah satu potongan byte ke berkas tujuan,
tutup sambungan; pasang/hapus notifikasi; pasang alarm;
umumkan TalkBack; gambar ulang; sinkron layar; buka
konfirmasi sistem. Byte unduhan dan berkas APK tidak
melewati teks Nusantara; yang memutuskan tetap mesin.

Bukti `uji-mesin/bangun-uji-mesin.py`. Pembandingnya
harness C yang keputusannya disalin dari `jalur_toko.h`
dan jembatan mentah tiruannya sama persis dengan
`uji-mesin/jembatan-tiruan.nus`; mesin C Android sungguhan
tidak bisa jalan di komputer desktop karena JNI, jadi
yang dibandingkan adalah dua pelaksanaan keputusan yang
sama, bukan APK di HP.

- Runtime-mesin dikompilasi penyusun Nusantara identik
  byte demi byte dengan benih Python (63.281 byte).
- Bytecode PlaUjiToko dikompilasi ulang identik dengan
  yang di APK uji-v0.6, tampilan/label/urutan tidak berubah.
- Skenario toko penuh, katalog tiruan 11 aplikasi: utama,
  Segarkan, kelompok, rincian, Perbarui, unduhan 50 persen,
  Batal, Coba lagi, pasang, Tentang, Baca selengkapnya,
  Kembali, Lepas: 855 baris keluaran identik termasuk
  catatan HOST dan JEMBATAN, berkas katalog tersimpan dan
  tanda notifikasi sama persis. Waktu komputer: mesin C
  0,01 detik, mesin Nusantara 0,42 detik, masih ditafsirkan
  VM C desktop sebagai benih jujur.
- Skenario mesin: semua penolakan verifikasi, unduhan
  lanjut/abaikan rentang/kode 404/putus/kosong/Batal,
  notifikasi dan jadwal, katalog simpan rusak/sah,
  periksa latar sekali saja, intent hidup ulang/menunggu/
  sukses/semua sebab gagal: 320 baris keluaran identik.
- Isi mesin hanya kebutuhan toko, tanpa kata terlarang
  pada pemindaian sumber.
- Bukti tahap 1 tetap lulus sesudah tahap ini.

APK di menu 7 tetap uji-v0.6 yang sama, PLA Store resmi
dan katalog tidak diubah pada tahap ini. Belum ada APK
baru dan belum diklaim selesai.

## Tahap 3 — Jalan di APK tanpa runtime C

Bagian pertama terbukti 26 Des 2026: penyusun Nusantara
ke DEX ditulis Nusantara sendiri, folder `penyusun-dex/`,
8 berkas pendek, 1.780 baris: byte/ULEB128/MUTF-8 dan
urutan UTF-16, SHA-1 dan Adler32 sendiri, pengkodean
instruksi dasar dan lanjutan, pengumpulan tabel DEX
terurut spesifikasi, bangun berkas DEX lengkap, kelas
khusus toko, pintu masuk. Menggantikan pembuat DEX
Python (`buat_dex.py`) untuk mode toko.

Bukti `uji-dex/bangun-uji-dex.py`:

- Penyusun-dex dikompilasi penyusun Nusantara identik
  byte demi byte dengan benih Python (66.046 byte).
- DEX mode toko untuk `id.pla.ujitoko` identik byte demi
  byte dengan `buat_dex.py --toko` dan dengan
  classes.dex terpasang di APK uji-v0.6: 3.432 byte,
  65 teks, 26 jenis, 11 proto, 45 metode, 6 kelas
  (MainActivity, PenerimaAksi, PendengarSentuh,
  PendengarPermukaan, PendengarKlik, PendengarSinkron).
  Paket lain (`id.pla.contoh`) juga identik.
- Kepala DEX diperiksa parser sendiri: magic, SHA-1,
  Adler32, kolam string terurut, tanpa kata terlarang
  kamera/mikrofon/sensor/Bluetooth/equalizer dan
  sejenisnya. Alat SDK Android tidak ada di komputer,
  jadi pemeriksaan ini parser sendiri, bukan dexdump.
- Encoding instruksi lanjutan untuk tahap berikutnya
  (pindah, konstanta 16/32/64 bit, kelas/objek/larik,
  field instans/statis, aritmetika int/long/float/
  double, literal 8/16 bit, invoke rentang, cabang dan
  goto label, throw, monitor): 77 unit sesuai hitungan
  terpisah di harness.
- Mode tidak dikenal ditolak jelas, bukan DEX setengah.

Bagian kedua terbukti 26 Des 2026: backend program
Nusantara ke DEX, ditulis Nusantara sendiri.
`penyusun-dex/dex-program*.nus` 5 berkas, 2.408 baris
(model, kode, ekspresi, intrinsik, pintu masuk) dan
`runtime-dex/*.nus` 8 berkas, 2.280 baris (nilai, wadah,
angka, teks, bawaan, berkas, JSON/base64/SHA-256).
Subset yang didukung fungsi tingkat atas dan global;
kelas, fungsi bersarang, fungsi anonim, dan memanggil
nilai ditolak jelas. Nilai: angka Double, benar/salah
Boolean, teks kelas Teks berisi byte[] dengan semantik
byte persis VM C, daftar ArrayList, kamus LinkedHashMap
berkunci String presisi byte urutan sisip, kosong null.
Global menjadi field statis, lokal di frame Object[],
panggilan invoke/range, coba/lempar lewat pengecualian
DEX (kelas Lempar, tries/handlers di code_item).
Kelas hasil: Program (satu metode statis Object per
fungsi Nusantara, field statis per global, __awal untuk
pernyataan tingkat atas), Bantu (helper nilai dan
bawaan_* dari runtime-dex), Teks, Lempar. Fungsi luar
mentah_* dirujuk sebagai metode statis kelas Jembatan
Object... ke Object; backend menerima daftarnya dari
pemanggil dan tidak mengimplementasikannya.
Intrinsik runtime-dex sesuai penyelarasan: dex_baru,
dex_panggil, dex_statis, dex_field, dex_atur_field,
dex_sfield, dex_atur_sfield, dex_instanceof, dex_cast,
dex_larik_baru, dex_larik_panjang, dex_larik_ambil,
dex_larik_atur, dex_kosong, dex_teks_java,
dex_dari_java, dengan konversi primitif menurut
deskriptor dan hasil primitif dibungkus kembali.
Tambahan internal di luar daftar itu, khusus helper
nilai agar aritmetika Double tidak berputar rekursif:
dex_angka_tambah/kurang/kali/bagi/modulo/neg/sama/
banding dan dex_identik.

Bukti `uji-dex-program/bangun-uji-dex-program.py`
(semua lulus 26 Des 2026):

- Backend dikompilasi penyusun Nusantara identik byte
  demi byte dengan benih Python (139.057 byte).
- DEX runtime tahap 1 + mesin tahap 2 + jembatan tiruan
  bukti: 859.936 byte, 5 kelas, 271 metode, 263 fungsi,
  55 global. DEX sumber toko sebagai bukti sumber:
  414.192 byte, 4 kelas, 161 metode, 155 fungsi,
  19 global. Keduanya sah menurut dexdump SDK
  (build-tools 34.0.0) dan tanpa kata kamera, mikrofon,
  sensor, Bluetooth, equalizer, dan sejenisnya.
- Semantik dijalankan penafsir DEX subset
  (`uji-dex-program/PenafsirDex.java`) di JVM komputer
  yang membaca DEX hasil apa adanya dan memakai pustaka
  Java asli lewat refleksi; ini bukti komputer, bukan
  ART dan bukan HP. Skenario toko 855 baris dan skenario
  mesin 320 baris identik dengan tahap 2 di VM C,
  termasuk berkas katalog tersimpan dan tanda
  notifikasi. Program semantik 50 baris identik VM C,
  uji intrinsik dex_* 17 baris sesuai harapan tertulis.
- Penolakan kelas, fungsi bersarang, fungsi anonim,
  panggil nilai, dan fungsi tidak dikenal jelas.
- Bytecode toko `dist/uji-toko.nbc` tidak berubah
  (sha256 923e71c2a49efe5a...), dan bukti mode toko lama
  `uji-dex/bangun-uji-dex.py` tetap lulus identik byte
  demi byte sesudah perluasan tries/handlers.

Antarmuka untuk jembatan Android berikutnya: panggil
Bantu.__awal() lalu Program.__awal() sekali, sesudah itu
metode Program yang dibutuhkan penerima (utama atau
langkah mesin). Nilai yang menyeberang Jembatan adalah
nilai Nusantara (Double, Boolean, Teks, ArrayList,
LinkedHashMap, null), bukan String Java; jembatan
mengonversi Teks lewat field b byte[] UTF-8 sendiri.


Bagian ketiga terbukti 26 Des 2026: jembatan Android
`jembatan-dex/` (30 `mentah_*` panggilan Android
sungguhan seminimal mungkin: layar dan label TalkBack,
jaringan, pemasangan, notifikasi, folder, versi
terpasang) dan pengemas mode tanpa pustaka asli.
Integrasi akhir uji-v0.7 (`bangun-dex-apk.py` lalu
`bangun-pengemas-nusantara.py 7 0.7-uji
--tanpa-pustaka-asli --dex ...`):

- Satu DEX 1.052.044 byte, 16 kelas, 367 metode:
  `Bantu` (runtime-dex), `Program` satu kelas berisi
  runtime + mesin + jembatan (330 fungsi, 105 global,
  30 `mentah_*` di dalamnya, tanpa fungsi luar dan tanpa
  kelas Jembatan), `Teks`, `Lempar`, dan 12 kelas
  Android (MainActivity, PenerimaAksi, 3 pendengar,
  7 Runnable) dari `jb_kelas_android(paket)` yang
  ditambah lewat baris `kelas_android` konfigurasi
  backend; tanpa baris itu keluaran lama tidak berubah.
- Tiap 19 pintu masuk kelas Android memanggil
  `Program.jb_awal_sekali()` sebagai instruksi pertama:
  `Bantu.__awal()` lalu `Program.__awal()` sekali saja
  sebelum `jb_*` pertama, jadi penerima dingin tanpa
  `utama` program tamu tetap siap. Dibuktikan dexdump
  (instruksi 0000 tiap pintu masuk) dan penafsir DEX JVM
  pada DEX APK yang sama: kunci terisi, panggilan kedua
  tidak mereset keadaan, `jb_penerima` dingin selesai
  dengan `utama` belum jalan. Ini bukti komputer, bukan
  ART dan bukan HP.
- APK uji-v0.7 1.075.118 byte (sha256 0ce87dda...),
  versionCode 7, versionName 0.7-uji, tanpa `.so`/`lib/`,
  isi ZIP standar (manifest, classes.dex, resources.arsc,
  assets/program.nbc + program.nus, META-INF), bytecode
  toko tidak berubah (sha256 923e71c2...), tampilan sama.
  aapt2: tepat 7 izin toko, MainActivity exported,
  PenerimaAksi tidak. apksigner: v1+v2 sah (v1 diperiksa
  `--min-sdk-version 23`; bawaan minSdk 24 melewatinya),
  sidik jari sertifikat kunci PLA resmi 3CF4FF...
  zipalign lulus. Pemindaian string DEX dan APK bersih
  kamera/mikrofon/sensor/Bluetooth/equalizer,
  loadLibrary, dan native.
- Regresi cepat sesudah perluasan backend: DEX semantik
  jalur lama (tanpa `kelas_android`) 50 baris keluaran
  identik VM C di penafsir DEX, hasil utama 7. Harness
  penuh `uji-dex-program` tidak diulang pada integrasi
  ini; skenario toko/mesinnya sudah terbukti pada bagian
  kedua dan sumbernya tidak berubah.

Jujur sisanya: DEX besar (1.052.044 byte) dan backend
berjalan sekitar 4 menit di VM host komputer. Belum
dibuktikan di ART/HP: kecepatan gambar dan unduhan,
label TalkBack Button asli, pemasangan satu pencet,
notifikasi, dan alarm hanya bisa dipastikan Bos di HP.
Coba program juga menangkap Exception Java lain selain
lempar Nusantara. Konversi int/long dari Double mengikuti
cast Java, jalur berkas dikonversi UTF-8, dan
ukuran_berkas folder memberi -1.

Belum selesai sebelum Bos menguji uji-v0.7 di HP dan
menyatakan beres. PLA Store resmi dan katalog tidak
diubah dan tidak diganti sebelum itu.


## Crash uji-v0.7 di HP dan perbaikan uji-v0.8 (26 Des 2026)

Bos menguji uji-v0.7 di HP 26 Desember 2026 18.14 WIB:
aplikasi crash saat mau dibuka, masuk lagi sama crash.
Akar penyebabnya dibuktikan, bukan ditebak: backend DEX
mengambil nilai Nusantara dari slot frame `Object[]`
(register berjenis `Ljava/lang/Object;` menurut verifier)
lalu langsung memakainya sebagai penerima/argumen
`invoke-virtual`/`invoke-interface`, penerima field, dan
larik jenis khusus tanpa `check-cast`. ART memverifikasi
kelas Program saat MainActivity pertama menyentuhnya dan
melempar VerifyError sebelum layar tampil; karena tidak
ada penangkap, aplikasi crash setiap dibuka. Penafsir
DEX JVM di komputer menjalankan nilai runtime lewat
refleksi tanpa memeriksa jenis register, jadi bukti
komputer tahap 3 tidak menangkapnya. Contoh persis:
`jb_kunci` memanggil `ReentrantLock.lock()` pada register
Object; jalur daftar/kamus cepat memanggil
`ArrayList.add/size/get` dan `LinkedHashMap.size` pada
register Object sesudah `instance-of` (verifier tidak
menyempitkan jenis dari `instance-of`); SurfaceHolder,
SharedPreferences dipanggil `invoke-virtual` padahal
antarmuka; penangkap `coba` membaca `Lempar.nilai` dari
register Exception tanpa cast.

Perbaikan uji-v0.8, tampilan/label/urutan sama persis:

- Backend (`penyusun-dex/dex-program-intrinsik.nus`,
  `dex-program-ekspresi.nus`, `dex-program-kode.nus`):
  `check-cast` ke jenis pemilik sebelum penerima
  dex_panggil/field/atur-field, ke jenis parameter
  referensi pada argumen, ke jenis larik pada
  ambil/atur larik, penerima ArrayList/LinkedHashMap
  pada semua jalur cepat, dan penerima Lempar pada
  penangkap coba. Panjang larik memakai
  `Array.getLength(Object)` supaya larik primitif tetap
  sah. Antarmuka Java ditambah SurfaceHolder dan
  SharedPreferences (`invoke-interface`);
  PackageInstaller.Session adalah kelas, tetap
  `invoke-virtual`.
- Penjaga SDK ditambah untuk `setRequireUserAction`
  (31) dan `setPackageSource` (33) di jembatan.
- Pintu masuk kelas Android (`jembatan-dex/
  kelas-android.nus`) menangkap Throwable: onCreate
  menampilkan "PlaUjiToko gagal dibuka. Sebab: ..."
  sebagai TextView terbaca TalkBack, pintu lain kembali
  diam, onBackPressed meneruskan ke bawaan. Tampilan
  normal tidak berubah.
- Pemeriksa verifier baru `uji-dex-program/
  verifikasi-dex.py`: analisis aliran jenis semua metode
  (penerima/argumen invoke, field, larik, cabang,
  gabungan register, wide, penangkap) dengan hierarki
  android.jar. DEX uji-v0.7: 3.135 kesalahan dari 367
  metode. DEX uji-v0.8: 0 kesalahan dari 367 metode.
  Ini pemeriksa setara verifier di komputer, bukan ART
  sungguhan dan bukan bukti HP.
- DEX uji-v0.8 1.063.876 byte, 16 kelas, 367 metode;
  APK 1.086.950 byte (sha256 1da294ef...), versionCode 8,
  versionName 0.8-uji, tanpa `.so`/`lib/`, bytecode toko
  identik uji-v0.7 (sha256 923e71c2...), tepat 7 izin,
  MainActivity exported, PenerimaAksi tidak, tanda
  tangan v1+v2 sah sidik jari kunci PLA resmi 3CF4FF...,
  zipalign lulus, pemindaian string bersih
  kamera/mikrofon/sensor/Bluetooth/equalizer/
  loadLibrary/native.

Belum selesai sebelum Bos membuka uji-v0.8 di HP dan
menyatakan beres. PLA Store resmi dan katalog tidak
diubah.


## Unduhan putus dan teks kepotong uji-v0.8, perbaikan uji-v0.9 (26 Des 2026)

Bos menguji uji-v0.8 di HP 26 Desember 2026 20.22 WIB
dan mengirim tangkapan layar: aplikasi sudah bisa
dibuka, layar Mengunduh, teks kuning "Unduhan gagal:
sambungan putus di tengah un..." kepotong ke kanan
layar, tombol Kemajuan, Coba lagi, Kembali.

Sebab unduhan: mesin unduhan warisan mesin C langsung
menyerah sekali sambungan putus (potongan -2 menjadi
gagal akhir), tanpa coba lagi sendiri, padahal berkas
sebagian dan lanjut Range sudah ada untuk tekanan
Coba lagi manual. Pemicu putusnya sendiri (jaringan
atau batas baca 30 detik tanpa byte) tidak bisa
dipastikan dari tangkapan layar; yang pasti salah
adalah tidak adanya lanjut otomatis. Sebab teks:
penggambar teks piksel jembatan menggambar satu baris
lurus tanpa membungkus, jadi pesan panjang keluar
tepi kanan.

Perbaikan uji-v0.9:

- Mesin unduhan (`mesin-toko/unduhan.nus`): sambungan
  putus di tengah, sambungan gagal dibuka (kode 0),
  dan jawaban server 5xx dicoba lagi sendiri dari
  byte terakhir di berkas (Range, 206 diterima, 2xx
  lain mulai awal), berjeda naik 2, 4, 8, 15, lalu
  30 detik, paling banyak 10 kali berturut-turut
  tanpa byte baru; byte baru mereset hitungan.
  Selama menunggu keadaan tetap mengunduh, persen
  jujur dari byte berkas, Batal saat menunggu
  langsung membatalkan tanpa menyambung lagi, gagal
  akhir hanya sesudah percobaan habis dengan sebab
  "sudah dicoba 10 kali". Utas latar jembatan juga
  hidup bila sambungan awal gagal dibuka.
- Teks (`jembatan-dex/bungkus.nus`, `layar.nus`):
  semua teks gambar dibungkus per kata mengikuti
  lebar layar, kata lebih panjang dari baris dipotong
  paksa tanpa huruf hilang, tanda baris baru
  dihormati, label TalkBack utuh sekali baca.
  Kepala layar (`toko/tombol.nus`) memberi ruang
  sesuai jumlah baris pesan agar tombol pertama
  tidak menutup baris pesan terakhir; bytecode toko
  berubah hanya untuk itu (sha256 fc560430...).
- Bukti komputer: skenario mesin 608 baris identik
  pembanding C (putus sekali lanjut sampai selesai,
  putus berulang selesai, Batal saat menunggu
  dibatalkan tanpa sambung lagi, sambungan awal gagal
  lalu selesai, putus terus gagal sesudah 10 kali),
  skenario toko 855 baris identik, bungkus teks 8
  kasus lulus (teks tangkapan layar di lebar 1080
  menjadi 3 baris, terpanjang 984,96 piksel dari
  993,60 tersedia), pemeriksa verifier DEX
  uji-v0.9 0 kesalahan dari 371 metode.
- DEX 1.088.948 byte, 16 kelas, 371 metode; APK
  1.113.058 byte (sha256 e229713e...), versionCode
  9, versionName 0.9-uji, tanpa `.so`/`lib/`, tepat
  7 izin, tanda tangan v1+v2 sah sidik jari kunci
  PLA resmi, zipalign lulus, pemindaian string
  bersih kamera/mikrofon/sensor/Bluetooth/equalizer.

Belum selesai sebelum Bos menguji uji-v0.9 di HP dan
menyatakan beres. PLA Store resmi dan katalog tidak
diubah.

## Unduhan lama uji-v0.9, perbaikan uji-v0.10 (27 Des 2026)

Bos menguji uji-v0.9 27 Desember 2026 02.18 WIB:
install/memperbarui aplikasi lama banget padahal
ukurannya 4 MB. Akar sebabnya: `toko_unduh_status`
di pintu mesin ikut memanggil
`mesin_unduh_langkah(5242880)`, dan status itu dibaca
layar unduh dari utas UI tiap gambar ulang 500 ms.
Utas UI jadi ikut berebut potongan dan membaca
jaringan; Android melarang jaringan di utas UI
(NetworkOnMainThreadException), potongan kembali -2,
mesin menganggap sambungan putus, menutup sambungan,
dan menunggu jeda coba lagi 2, 4, 8, 15, lalu 30
detik. Kemajuan hanya sepotong-sepotong di antara
jeda itu. Ini juga menjelaskan putus di tengah pada
uji-v0.8. Versi C lama tidak punya cacat ini: utas
unduhan khusus dan status hanya membaca keadaan.

Perbaikan uji-v0.10:

- `MESIN_STATUS_MAJUKAN_LANGKAH`: bukti komputer
  tanpa utas tetap memajukan langkah dari status
  (skenario identik), jembatan APK mematikannya di
  `jb_awal_sekali` karena utas latar khusus yang
  mengunduh dan status dari UI hanya membaca.
- Penyangga baca jaringan dan tulis berkas unduhan
  256 KiB (BufferedInputStream/BufferedOutputStream),
  potongan mesin 256 KiB, salin sesi pasang 256 KiB.
  Hitungan komputer 4 MiB: potongan turun dari 256
  panggilan (per paket 16 KiB tanpa penyangga)
  menjadi 16 panggilan; jeda putus berulang yang
  dihilangkan sampai 209 detik kumulatif 10 kali.
  Berkas ditutup sebelum verifikasi/pasang dan
  ukuran berkas sungguhan patokan lanjut, persen
  tetap jujur. Lanjut otomatis, Batal, verifikasi
  tanda tangan, teks dibungkus tidak berubah.
- Bukti komputer: skenario toko 855 baris identik,
  mesin 608 baris identik (putus-lanjut dan Batal
  tetap lulus), bungkus teks 8 kasus lulus,
  pemeriksa verifier DEX 0 kesalahan dari 371
  metode, pemindaian string bersih.
- DEX 1.089.852 byte; APK 1.113.962 byte
  (sha256 5017b7d9...), versionCode 10, versionName
  0.10-uji, tanpa `.so`/`lib/`, izin tetap 7,
  tanda tangan v1+v2 kunci PLA resmi.

Belum selesai sebelum Bos menguji uji-v0.10 di HP
dan menyatakan beres. PLA Store resmi dan katalog
tidak diubah.
