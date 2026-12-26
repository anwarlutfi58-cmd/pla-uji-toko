# PlaUjiToko — uji PLA Store Bahasa Nusantara jalur pertama

Aplikasi uji terpisah (paket `id.pla.ujitoko`), BUKAN PLA Store
resmi dan tidak masuk katalog PLA Store.

Dibangun dengan Bahasa Nusantara jalur pertama (zip
21 Desember 2026): penyusun dan pengemas APK Bahasa Nusantara
sendiri, runtime C asli. Mesin toko di `jalur_toko.h`:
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
terbaru), Release prerelease `uji-v0.5`, dan berkas
`PlaUjiToko-uji-v0.5.apk` di repo ini. PLA Store resmi
tidak berubah sebelum hasil uji di HP dinyatakan beres.

Uji-v0.4 dibangun memakai penyusun Bahasa Nusantara
sendiri (folder `penyusun/`), bukan penyusun Python:
bytecode-nya identik byte demi byte, tampilan sama.

Uji-v0.5 dibangun memakai pengemas APK Bahasa Nusantara
sendiri (folder `pengemas/`), bukan pengemas Python:
manifest biner, ZIP sejajar, tanda tangan v1+v2 kunci
PLA resmi; isi setara uji-v0.4, tampilan sama persis.
