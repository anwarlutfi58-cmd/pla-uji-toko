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

## Tahap 2 — Mesin tuan rumah toko di Nusantara

Logika mesin toko (keadaan unduhan, keputusan verifikasi
sidik jari/paket/versi, tanda notifikasi sekali, jadwal
periksa, katalog tersimpan) ditulis Nusantara. Jembatan
Android disisakan seminimal mungkin dan disebut jujur:
hanya panggilan mentah layar/gambar/label TalkBack,
jaringan, PackageInstaller, notifikasi, folder aplikasi,
versi terpasang. Isi hanya kebutuhan toko, tanpa kamera,
mikrofon, sensor, Bluetooth, equalizer.

## Tahap 3 — Jalan di APK tanpa runtime C

Penyusun Nusantara ke DEX ditulis Nusantara sendiri
(menggantikan pembuat DEX Python), lalu program toko +
mesin tuan rumah dikompilasi ke DEX. APK uji baru tanpa
pustaka asli C, izin 7 seperlunya, struktur standar rapi
Play Protect, tanda tangan kunci PLA resmi, satu artefak
menu 7. Dibuktikan di harness komputer dulu, lalu Bos
menguji di HP. PLA Store resmi tidak diganti sebelum Bos
menyatakan beres.
