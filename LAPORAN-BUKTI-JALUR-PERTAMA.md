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
