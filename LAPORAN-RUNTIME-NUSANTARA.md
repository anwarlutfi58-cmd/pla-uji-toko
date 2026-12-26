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

Belum selesai, jujur: belum ada APK baru dan APK di menu
7 tetap uji-v0.6 yang sama; PLA Store resmi dan katalog
tidak diubah. Sisa tahap 3 berikutnya, satu-satu
terbukti sebelum diterbitkan ke menu 7:

1. Program toko, VM Nusantara tahap 1, dan mesin tuan
   rumah tahap 2 dikompilasi ke DEX dengan penyusun-dex
   ini, bytecode dan tampilan toko tidak berubah.
2. Jembatan mentah tahap 2 diisi panggilan Android
   sungguhan seminimal mungkin (layar dan label
   TalkBack, jaringan, pemasangan, notifikasi, folder,
   versi terpasang), utas latar unduhan/periksa
   memanggil langkah mesin yang sama.
3. Pengemas menerima APK tanpa pustaka asli C dan
   manifest disesuaikan, izin tetap 7 seperlunya,
   struktur standar rapi Play Protect, tanda tangan
   kunci PLA resmi, satu artefak menu 7 sebagai versi
   uji berikutnya. Dibuktikan di harness komputer dulu,
   lalu Bos menguji di HP. PLA Store resmi tidak diganti
   sebelum Bos menyatakan beres.
