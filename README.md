# PlaUjiToko — uji PLA Store Bahasa Nusantara jalur pertama

Aplikasi uji terpisah (paket `id.pla.ujitoko`), BUKAN PLA Store
resmi dan tidak masuk katalog PLA Store.

Dibangun dengan Bahasa Nusantara jalur pertama (zip
21 Desember 2026): penyusun dan pengemas APK Bahasa Nusantara
sendiri. Mesin toko Bahasa Nusantara di `mesin-toko/`:
pasang APK satu pencet dengan verifikasi sidik jari kunci
PLA resmi, baca versi terpasang, lepas/buka aplikasi,
unduhan persen + Batal + lanjut sesudah putus, notifikasi
pembaruan sekali saja hilang 10 menit, pemeriksaan latar
tiap 12 jam, izin minimal, tanda tangan kunci PLA resmi.

Uji-v0.4: katalog yang berhasil diambil tersimpan dan
langsung tampil penuh saat aplikasi dibuka lagi sesudah
latar dihapus, tanpa harus Segarkan dulu. Program dipisah
berkas-berkas pendek per bagian di folder `toko/`
(`uji-toko.nus` hanya memasukkannya berurutan), tampilan
sama persis uji-v0.2.

APK uji ada di artefak build terbaru (menu Unduh APK
terbaru), Release prerelease `uji-v0.10`, dan berkas
`PlaUjiToko-uji-v0.10.apk` di repo ini. PLA Store resmi
tidak berubah sebelum hasil uji di HP dinyatakan beres.

Uji-v0.4 dibangun memakai penyusun Bahasa Nusantara
sendiri (folder `penyusun/`), bukan penyusun Python:
bytecode-nya identik byte demi byte, tampilan sama.

Uji-v0.5 dibangun memakai pengemas APK Bahasa Nusantara
sendiri (folder `pengemas/`), bukan pengemas Python:
manifest biner, ZIP sejajar, tanda tangan v1+v2 kunci
PLA resmi; isi setara uji-v0.4, tampilan sama persis.

Uji-v0.6 memakai runtime dan DEX khusus toko
(`runtime-toko/`, varian NUSANTARA_TOKO_SAJA): isi
kamera, mikrofon, sensor, Bluetooth, equalizer, dan
media generik dibuang dari APK; yang disisakan hanya
kebutuhan toko. APK menyusut 1.062.318 -> 550.238
byte, bytecode toko identik uji-v0.5, tampilan sama
persis, izin manifest tetap 7 seperlunya.

Uji-v0.7 tanpa runtime C sama sekali: runtime, mesin
toko, dan jembatan Android semuanya Bahasa Nusantara
yang dikompilasi backend sendiri (`penyusun-dex/`,
`runtime-dex/`, `jembatan-dex/`) menjadi satu DEX
1.052.044 byte, 16 kelas, 367 metode, dikemas pengemas
Nusantara mode tanpa pustaka asli. APK 1.075.118 byte
tanpa `.so`, bytecode toko dan tampilan tidak berubah,
izin tetap 7, tanda tangan v1+v2 kunci PLA resmi.
Dibangun `bangun-dex-apk.py` lalu
`bangun-pengemas-nusantara.py 7 0.7-uji
--tanpa-pustaka-asli --dex dist/classes-ujitoko-tanpa-c.dex`.
Bukti dan sisa risiko HP ada di
`LAPORAN-RUNTIME-NUSANTARA.md`. Belum selesai sebelum
diuji di HP dan dinyatakan beres.

Uji-v0.7 crash saat dibuka di HP (diuji Bos 26 Desember
2026 18.14 WIB): backend DEX memakai nilai dari slot
`Object[]` sebagai penerima/argumen jenis khusus tanpa
`check-cast`, sehingga verifier ART menolak kelas
Program (VerifyError) sebelum layar tampil; penafsir
DEX JVM di komputer tidak memeriksa jenis register
sehingga bukti komputer lolos. Uji-v0.8 memperbaiki
backend: `check-cast` sebelum penerima/argumen/field/
larik jenis khusus, `invoke-interface` untuk
SurfaceHolder dan SharedPreferences, penjaga SDK untuk
setRequireUserAction/setPackageSource, dan pintu masuk
Android menangkap Throwable lalu menampilkan sebabnya
sebagai teks terbaca TalkBack bila gagal dibuka
(tampilan normal tidak berubah). DEX 1.063.876 byte,
APK 1.086.950 byte, bytecode toko dan tampilan sama,
izin tetap 7, tanda tangan v1+v2 kunci PLA resmi.
Pemeriksa verifier `uji-dex-program/verifikasi-dex.py`
atas DEX uji-v0.7 menemukan 3.135 kesalahan jenis;
atas DEX uji-v0.8 bersih 0 kesalahan dari 367 metode.
Belum selesai sebelum Bos membuka uji-v0.8 di HP dan
menyatakan beres.

Uji-v0.8 bisa dibuka di HP Bos (26 Desember 2026
20.22 WIB), tetapi unduhan gagal sambungan putus di
tengah dan teks kuning panjang kepotong ke kanan
layar. Uji-v0.9 memperbaiki dua-duanya: mesin unduhan
mencoba lagi sendiri dari byte terakhir berkas
sebagian (Range), berjeda naik 2, 4, 8, 15, lalu 30
detik, paling banyak 10 kali berturut-turut tanpa
byte baru, Batal saat menunggu jeda langsung
membatalkan, gagal akhir hanya sesudah percobaan
habis dengan sebab jelas; teks gambar dibungkus per
kata mengikuti lebar layar (`jembatan-dex/
bungkus.nus`) dan kepala layar memberi ruang baris
pesan agar tombol pertama tidak menutupnya, label
TalkBack tetap utuh sekali baca. DEX 1.088.948 byte,
16 kelas, 371 metode, pemeriksa verifier 0
kesalahan; APK 1.113.058 byte tanpa `.so`, izin
tetap 7, tanda tangan v1+v2 kunci PLA resmi.
Bytecode toko berubah hanya untuk ruang baris pesan
kepala. Belum selesai sebelum Bos menguji uji-v0.9
di HP dan menyatakan beres.

Uji-v0.9 diuji Bos 27 Desember 2026 02.18 WIB:
memperbarui aplikasi 4 MB lama banget. Sebabnya
status unduhan yang dibaca layar (utas UI) ikut
memajukan langkah unduhan, jadi utas UI ikut membaca
jaringan; Android melarangnya, sambungan dianggap
putus, dan unduhan menunggu jeda coba lagi
2, 4, 8, 15, lalu 30 detik berulang-ulang. Uji-v0.10
mematikan majuan langkah dari status di APK (utas
latar khusus yang mengunduh; bukti komputer tanpa
utas tetap memajukan dari status), penyangga baca
dan tulis unduhan 256 KiB, salin sesi pasang
256 KiB. Lanjut otomatis, Batal, persen jujur,
verifikasi, dan teks dibungkus tidak berubah.
DEX 1.089.852 byte, pemeriksa verifier 0 kesalahan
dari 371 metode; APK 1.113.962 byte tanpa `.so`,
izin tetap 7, tanda tangan v1+v2 kunci PLA resmi.
Belum selesai sebelum Bos menguji uji-v0.10 di HP
dan menyatakan beres.
