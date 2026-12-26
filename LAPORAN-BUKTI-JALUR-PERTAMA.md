# Bukti Bahasa Nusantara jalur pertama untuk PLA Store (25 Des 2026)

Sumber: `~/workspace/user/files/Bahasa_Nusantara.zip` (21 Des 2026) —
kompiler Python, runtime C asli (VM + android_main.c), mesin DSP,
pengemas APK buatan sendiri. Bukan jalur kedua repo Ana.

Aplikasi uji terpisah: **PlaUjiToko**, paket `id.pla.ujitoko`
(bukan PLA Store, tidak masuk katalog), sumber `uji-toko.nus`,
APK hasil `dist/PlaUjiToko.apk` (928.632 byte, 3 ABI:
arm64-v8a, armeabi-v7a, x86_64).

## Bukti di komputer

- `periksa uji-toko.nus`: tidak ada temuan.
- Jalankan di kompiler: 5 kelompok terhitung benar dari katalog
  contoh JSON (Alat Bantu 2, Game 1, Musik dan Audio 2,
  Aksesibilitas 2, Islami 1); tanda notifikasi tersimpan ke
  berkas, pembaruan sama tidak diulang (salah), lebih baru
  diberitahu (benar).
- 87 uji bahasa jalur pertama lulus (`unittest discover -s uji`).
- Runtime 3 ABI terbangun dengan clang tanpa NDK; DEX dan APK
  terkemas pengemas sendiri; manifest biner terbaca:
  paket `id.pla.ujitoko`, label `PlaUjiToko`, izin INTERNET ada.

## Per kemampuan toko

| Kemampuan | Keadaan jalur pertama |
|---|---|
| Layar daftar/menu kelompok | BISA — menu kelompok sendiri-sendiri, daftar per kelompok, rincian; tombol asli TalkBack `catat_tombol` satu label utuh |
| Label TalkBack satu kali | BISA di rancangan — satu label akses per tombol; bukti HP tetap perlu |
| Unduh katalog jaringan | BISA — `internet_ambil/unduh` (HttpURLConnection), JSON `json_urai`; tombol Ambil Katalog Asli di aplikasi uji |
| Penyimpanan tanda notifikasi | BISA — berkas di `folder_aplikasi()` |
| Notifikasi | SEBAGIAN — `kerja_latar(judul,persen)` notifikasi kemajuan; belum ada batas hilang 10 menit, ketuk membuka toko, dan pemeriksaan berkala latar (WorkManager) |
| Pemasangan APK / PackageInstaller | BELUM ADA — tidak ada fungsi pasang APK, izin REQUEST_INSTALL_PACKAGES tidak ada di manifest, tidak ada baca versi terpasang aplikasi lain, tidak ada verifikasi sidik jari APK sebelum pasang (SHA-256 berkas ada) |
| Izin manifest | BERLEBIH — pengemas generik membawa CAMERA, lokasi, Bluetooth, MODIFY_AUDIO_SETTINGS; toko hanya boleh izin minimal |
| Tanda tangan kunci PLA resmi | BELUM — pengemas membuat kunci sendiri; untuk update menimpa PLA Store wajib kunci PLA yang sama, belum dibuktikan |
| Kemajuan unduhan transparan + Batal | BELUM — `internet_unduh` sinkron tanpa persen/batal |

## Rencana pindah bertahap (belum dijalankan)

1. Tambah kemampuan host yang kurang di jalur pertama, pola yang
   sama seperti host lain: baca versi terpasang, pasang APK
   (PackageInstaller sesi, satu pencet sejauh Android mengizinkan),
   notifikasi pembaruan (batas 10 menit, ketuk membuka, tanda
   sekali), kerja berkala, kemajuan unduhan + batal, izin
   manifest bisa dipilih per aplikasi.
2. Pengemas menerima kunci tanda tangan PLA resmi dari rahasia
   build (tidak masuk zip/repo), paket tetap `id.pla.store`,
   versionCode naik dari yang terbit, katalog dua berkas sama —
   supaya update menimpa toko lama tanpa lepas-pasang.
3. Bangun PLA Store Nusantara sebagai aplikasi uji paket berbeda,
   Bos uji di HP: kelompok, label satu kali, katalog, instal/
   perbarui satu pencet, notifikasi sekali.
4. Baru sesudah Bos menyatakan setara, terbitkan sebagai PLA Store
   resmi. Jalan mundur: rilis Kotlin terakhir tetap di katalog/
   Release; bila versi Nusantara bermasalah, katalog dikembalikan
   menunjuk rilis Kotlin dengan versionCode lebih tinggi.

PLA Store yang terbit TIDAK diganti sebelum terbukti setara dan
Bos uji di HP.

## Tahap mesin toko (25 Des 2026, perintah Bos 09.16 WIB)

Mesin yang kurang ditambahkan ke jalur pertama
(`runtime/jalur_toko.h`, host `toko_*`):

- Pasang APK satu pencet: PackageInstaller Session,
  USER_ACTION_NOT_REQUIRED Android 12+, konfirmasi sistem
  langsung bila Android mewajibkan; verifikasi sebelum
  pasang: semua penandatangan sidik jari kunci PLA resmi
  (dipaku konstanta), nama paket cocok katalog,
  versionCode tidak turun dari katalog/terpasang.
- Baca versi terpasang + nama versi + ABI HP; tombol
  Instal aplikasi/Perbarui aplikasi/Buka persis, Lepas
  aplikasi lewat PackageInstaller, Buka aplikasi.
- Notifikasi cerdas: hanya pembaruan sungguhan, sekali
  saja per tanda paket+versionCode, hilang sendiri
  10 menit, ketuk membuka aplikasi, pemeriksaan latar
  alarm 12 jam + sesudah HP hidup ulang.
- Unduhan persen transparan (persen, MB dari total,
  kecepatan, sisa detik), Batal sungguhan, lanjut sesudah
  putus dengan Range, umumkan TalkBack tiap 25 persen,
  hanya HTTPS GitHub resmi PLA.
- Izin manifest minimal mode toko (INTERNET,
  REQUEST_INSTALL_PACKAGES, REQUEST_DELETE_PACKAGES,
  UPDATE_PACKAGES_WITHOUT_USER_ACTION, POST_NOTIFICATIONS,
  QUERY_ALL_PACKAGES, RECEIVE_BOOT_COMPLETED),
  allowBackup=false, usesCleartextTraffic=false, hanya
  MainActivity diekspor, penerima status tidak diekspor,
  queries paket katalog.
- Tanda tangan kunci PLA resmi: pengemas menerima kunci
  dari luar (brankas lokal, PEM sementara dihapus),
  sidik jari APK terverifikasi apksigner persis resmi.
- Runtime tidak lagi hanya kenal paket equalizer/media:
  paket aktif ditentukan dari kelas MainActivity
  (ujitoko/store dikenal), aset bytecode umum program.nbc.

Bukti komputer: runtime 3 ABI terbangun clang; 87 uji
bahasa lulus; logika tombol terbukti di CLI (belum
terpasang=Instal, lebih lama=Perbarui, terbaru=Buka);
harness JNIEnv tiruan ASAN/UBSAN menjalankan aplikasi uji
(tombol pertama "Alat Bantu, 1 aplikasi"; asersi harness
khusus label PlaEqualizer tidak berlaku); aapt2: paket
id.pla.ujitoko versi 0.2-uji, izin minimal, receiver
exported=false; apksigner: sidik jari resmi.

Terbit untuk uji Bos: repo `pla-uji-toko`, Release
prerelease `uji-v0.2`, aset PlaUjiToko-uji-v0.2.apk
(1.049.158 byte, hash cocok unduhan publik). PLA Store
resmi dan katalog tidak diubah. Sisa jujur: perilaku di
HP fisik (satu pencet senyap, TalkBack, notifikasi,
alarm) menunggu uji Bos; belum diklaim setara sebelum itu.

## Uji-v0.3: katalog tersimpan + berkas terpisah (26 Des 2026)

Keluhan Bos: sesudah latar dihapus, sebagian aplikasi
tidak nampak sebelum Segarkan dipencet. Akar penyebab:
katalog asli hanya di ingatan proses dan tidak pernah
disimpan; proses baru kembali ke katalog contoh 3
aplikasi (Musik dan Audio serta Aksesibilitas kosong).

Perbaikan: katalog yang berhasil diambil disimpan ke
penyimpanan aplikasi (katalog-tersimpan.json) dan
langsung tampil penuh saat aplikasi dibuka lagi, tanpa
Segarkan dan tanpa internet. Segarkan hanya mengambil
yang terbaru; gagal/rusak tidak mengosongkan tampilan
dan tidak menimpa simpanan. Belum pernah ada simpanan:
pesan jelas meminta Segarkan Katalog, bukan daftar
sebagian. Katalog contoh dihapus.

Program dipisah berkas pendek per bagian (perintah Bos,
tampilan jangan berubah): uji-toko.nus 16 baris hanya
memasukkan toko/keadaan.nus 30, toko/katalog.nus 33,
toko/aplikasi.nus 57, toko/utama.nus 44,
toko/segarkan.nus 40, toko/unduhan.nus 71,
toko/teks.nus 8, toko/tombol.nus 20, toko/layar.nus 112,
toko/sentuh.nus 82 baris.

Bukti tampilan sama persis: bytecode hasil kompilasi
sebelum dan sesudah pemisahan identik byte demi byte
(13.443 byte). Selisih teks terhadap uji-v0.2 hanya
bagian katalog (katalog contoh hilang, pesan katalog
tersimpan/gagal); semua label tombol, menu, urutan,
dan teks lain sama. Bukti katalog: belum ada simpanan
keadaan awal jelas; Segarkan berhasil tersimpan; proses
baru tanpa Segarkan tampil penuh 3/1/2/4/1; Segarkan
gagal kosong/rusak tetap tampil penuh dan simpanan
tidak tertimpa. 87 uji bahasa lulus. APK uji-v0.3
paket id.pla.ujitoko, izin minimal, sidik jari kunci
PLA resmi persis. PLA Store resmi/katalog tidak diubah.

## Uji-v0.4: penyusun Nusantara sendiri (26 Des 2026)

Tahap pertama kemandirian: penyusun jalur pertama kini
ditulis Bahasa Nusantara sendiri di folder penyusun/
(penyusun.nus 60, teks-bantu.nus 614, lexer.nus 127,
parser.nus 505, kompiler.nus 598, modul.nus 143,
tulis-bytecode.nus 233 baris; total 2.280), menggantikan
penyusun Python untuk mengompilasi program toko.

Benih jujur: penyusun baru dikompilasi sekali memakai
penyusun Python, lalu dijalankan di VM C. Hasilnya
bytecode identik byte demi byte dengan penyusun Python
untuk program toko (13.443 byte), semua 10 contoh
bahasa, dan penyusun itu sendiri (52.260 byte, titik
tetap: hasil mengompilasi diri sama persis dengan
benih). Bytecode hasil penyusun Nusantara dipakai
mengompilasi ulang toko/contoh/dirinya, tetap identik;
sesudah benih pertama Python tidak dibutuhkan lagi
untuk mengompilasi. Keluaran jalan di VM C sama persis.

APK uji-v0.4 dibangun memakai bytecode hasil penyusun
Nusantara; tampilan sama persis (bytecode identik),
harness gambar jalan tanpa crash. Sisa jujur: program
raksasa preset.nus/equalizer.nus (sumber gabungan
±1 MB) belum selesai dikompilasi penyusun Nusantara,
terlalu lambat/batas langkah VM C; simbol Unicode
bukan huruf bisa berbeda pesan galatnya dari Python.
Runtime C dan pengemas APK masih tahap berikutnya.
PLA Store resmi/katalog tidak diubah.

## Uji-v0.5: pengemas APK Nusantara sendiri (26 Des 2026)

Tahap kemandirian berikutnya yang ringan: pengemas APK
kini ditulis Bahasa Nusantara sendiri di folder pengemas/
(byte 91, manifest 232, zip 166, rsa 360, der 222,
tanda 129, pengemas 117 baris), menggantikan pengemas
Python untuk mode toko. Yang dibuat sendiri: manifest
biner mode toko, resources.arsc kosong, ZIP sejajar
4096 pustaka asli, CRC-32, deflate blok tersimpan,
DER/PEM, bilangan besar Montgomery CRT, tanda tangan
v1 JAR/PKCS#7 dan skema v2 RSA PKCS#1 SHA-256.

Bukti komputer: tanda tangan RSA Nusantara identik
dengan pengemas lama untuk pesan uji; APK uji-v0.5
(1.062.318 byte) isi entri identik uji-v0.4 kecuali
manifest (hanya byte versi 4->5) dan META-INF
(digest/tanda tangan mengikuti); jarsigner menyatakan
jar verified; blok v2 diverifikasi manual: digest isi
cocok, tanda tangan sah, sidik jari sertifikat persis
kunci PLA resmi; pustaka asli sejajar 4096; bytecode
toko identik sehingga tampilan/label sama persis.

Sisa jujur: entri terkompresi memakai deflate blok
tersimpan (tidak diperkecil seperti zlib, APK lebih
besar); DEX masih dari pembuat DEX yang ada; VM desktop
alat bangun memakai batas langkah dinaikkan lewat
define (runtime Android di APK tetap bawaan); runtime
C tahap kemandirian berikutnya yang berat. PLA Store
resmi/katalog tidak diubah.

## Audit kerapian uji-v0.5 untuk pemindaian Play Protect (26 Des 2026)

Syarat Bos: rapi, tidak membuat curiga ketika Google
Play Store/Play Protect memindai aplikasi yang diinstal.
Audit APK terbit uji-v0.5 (1.062.318 byte) di komputer,
tanpa versi baru karena sudah rapi:

- Struktur standar 11 entri: AndroidManifest.xml,
  classes.dex, resources.arsc, assets/program.nbc,
  assets/program.nus, lib 3 ABI, META-INF v1. Tidak ada
  berkas tersembunyi/terenkripsi, komentar ZIP kosong,
  tidak ada data ekor sesudah EOCD, tanggal 1980 pola
  build reproduksibel, extra penyelarasan 0xd935 standar
  Android, pustaka asli sejajar 4096, entri tersimpan
  sejajar 4.
- Manifest: id.pla.ujitoko versi 5/0.5-uji, minSdk 24,
  targetSdk 34, 7 izin seperlunya toko (INTERNET,
  REQUEST_INSTALL_PACKAGES, REQUEST_DELETE_PACKAGES,
  UPDATE_PACKAGES_WITHOUT_USER_ACTION, POST_NOTIFICATIONS,
  QUERY_ALL_PACKAGES, RECEIVE_BOOT_COMPLETED), queries
  11 paket katalog, hanya MainActivity diekspor, penerima
  exported=false, allowBackup=false,
  usesCleartextTraffic=false, extractNativeLibs=true.
- Tanda tangan v1 digest semua cocok, PKCS#7 sah
  (openssl), blok v2 struktur dan ukuran persis sama
  dengan APK apksigner resmi pembanding (Nusantara AI),
  sertifikat sidik jari persis kunci PLA resmi
  3C:F4:...:C2:8F, subjek C=ID O=Anwar editor CN=Anwar.
- DEX header/checksum sah; pustaka asli ELF sah, hanya
  pustaka sistem Android, BIND_NOW, RELRO, tumpukan
  tidak bisa dieksekusi, SONAME benar.
- String: hanya URL katalog resmi GitHub PLA; tidak ada
  pola rahasia, DexClassLoader, exec/ptrace/su, SMS,
  aksesibilitas, atau kode tersembunyi.

Sisa jujur yang bisa terlihat pemindai, warisan runtime
generik dan bukan pengemas: DEX/pustaka asli memuat
kelas dan string kamera/sensor/Bluetooth/rekam serta
nama JNI equalizer/media yang tidak dipakai toko dan
tanpa izinnya di manifest; resources.arsc kosong dan
tidak ada ikon khusus (ikon bawaan Android); bytecode
program.nbc buram bagi pemindai (sumber stub ikut di
assets); kompresi deflate blok tersimpan sah tetapi
tidak diperkecil; targetSdk 34. Perapian bagian itu
masuk tahap runtime C berikutnya; ikon tidak ditambah
karena tampilan jangan berubah. Play Protect sungguhan
di HP Bos tidak diklaim dari komputer.

## Uji-v0.6: runtime dan DEX khusus toko (26 Des 2026)

Perintah Bos: isi yang tidak dibutuhkan toko (kamera,
mikrofon, dan sejenisnya) dihilangkan sekarang, tidak
menunggu tahap runtime C, supaya tidak dicurigai Play
Protect. Dibangun varian runtime khusus toko
(NUSANTARA_TOKO_SAJA, `bangun.sh toko`) dan DEX khusus
toko (`buat_dex.py --toko`); runtime generik untuk
aplikasi lain tetap utuh dan tetap hijau dibangun.

Yang dibuang dari APK toko: kelas dan mesin kamera,
sensor, Bluetooth, rekam/mikrofon, equalizer/DSP/gema/
crossover/mixer/kompresor, visualizer, proyeksi layar,
layanan latar equalizer, lokasi, pilih berkas, foto/
audio/video, basis data SQLite, izin generik, kolom
isian teks (EditText dan pendengarnya), internet
kirim/unggah/unduh generik, folder luar, ekspor JNI
paket equalizer/media, nama aset equalizer.nbc/
pla-media.nbc, dan nama metode nativeHasilIzinRekam
menjadi nativeHasilIzin. Yang disisakan hanya kebutuhan
toko: layar/menu dan tombol TalkBack, katalog/jaringan
ambil, unduhan, pasang/lepas/buka, notifikasi,
simpanan katalog, pemeriksaan latar.

Bukti komputer: pustaka asli menyusut arm64
334.976 -> 166.496 byte, armeabi-v7a 358.956 -> 183.888,
x86_64 332.008 -> 168.088; DEX 8.944 -> 3.432 byte,
tinggal 6 kelas (MainActivity, PenerimaAksi,
PendengarSentuh, PendengarPermukaan, PendengarKlik,
PendengarSinkron). APK 1.062.318 -> 550.238 byte.
Bytecode toko identik byte demi byte dengan uji-v0.5
(SHA-256 sama), jadi tampilan/label/urutan sama persis.
Harness khusus toko (JNIEnv tiruan, ASAN/UBSAN) lulus:
beranda kelompok tampil penuh dari katalog tersimpan
tanpa Segarkan (Alat Bantu 3, Game 1, Musik dan Audio
2, Aksesibilitas 4, Islami 1), masuk kelompok, rincian
PLA Manager dengan tombol Instal aplikasi, kembali,
Segarkan gagal katalog tersimpan tetap tampil 11
aplikasi, tanpa EditText dibuat. Pemindaian string
seluruh APK bersih dari kamera/camera/sensor/Bluetooth/
rekam/equalizer/audiofx/DynamicsProcessing/visualizer/
proyeksi/lokasi/kontak/SMS/SQLite/shell. Izin manifest
tetap 7 seperlunya. Tanda tangan v1 sah, digest isi v2
cocok, sidik jari sertifikat persis kunci PLA resmi,
paket id.pla.ujitoko versi 0.6-uji.

Sisa jujur: perilaku Play Protect sungguhan di HP tidak
diklaim dari pemeriksaan komputer; yang dibuktikan
struktur rapi dan isi bersih. Runtime C masih tahap
kemandirian berikutnya yang berat. PLA Store resmi/
katalog tidak diubah.
