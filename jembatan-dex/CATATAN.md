# Jembatan Android DEX PlaUjiToko (tahap 3, tanpa C)

Sumber Bahasa Nusantara di folder ini mengimplementasikan 30 fungsi
`mentah_*` yang sama persis dengan `uji-mesin/jembatan-tiruan.nus`,
di atas keputusan `mesin-toko/*.nus` dan semantik mesin C
(`jalur-pertama/runtime/jalur_toko.h`, bagian toko `android_main.c`,
folder/internet `jalur_hp.h`, pola huruf `font5x7.h`).

## Cara memasukkan

Program APK satu unit `Program`: runtime-nusantara (`byte`, `nilai`,
`json`, `bawaan`, `muat`, `vm`, `opcode`, `opcode-lanjut`), lalu
`mesin-toko/mesin.nus`, lalu `jembatan-dex/jembatan.nus`, tanpa fungsi
luar. Jadi `mentah_*`, `jb_*`, mesin, dan runtime semua metode statis
kelas `Program` yang sama; unit `Bantu` adalah
`runtime-dex/runtime-dex.nus`. Dibangun `bangun-dex-apk.py`.

`kelas-android.nus` dipakai saat membangun APK bersama penyusun-dex
yang ada: baris `kelas_android` pada konfigurasi backend menambah
`jb_kelas_android(paket)`, deskripsi 12 kelas (MainActivity,
PenerimaAksi, PendengarSentuh, PendengarPermukaan, PendengarKlik, dan
7 Runnable) yang meneruskan peristiwa ke fungsi `jb_*` kelas Program,
ke DEX yang sama. Tiap pintu masuk memanggil
`Program.jb_awal_sekali()` paling awal: `Bantu.__awal()` lalu
`Program.__awal()` sekali saja sebelum `jb_*` pertama, termasuk
penerima dingin tanpa `utama` program tamu. Tidak ada metode native,
tidak ada loadLibrary. Berkas itu tidak dimasukkan ke program APK.

## Antarmuka intrinsik yang diasumsikan

- `dex_baru(kelas, [param...], arg...)`
- `dex_panggil(obj, kelas, nama, kembali, [param...], arg...)`
- `dex_statis(kelas, nama, kembali, [param...], arg...)`
- `dex_field(obj, kelas, nama, jenis)`,
  `dex_atur_field(obj, kelas, nama, jenis, nilai)`
- `dex_sfield(kelas, nama, jenis)`,
  `dex_atur_sfield(kelas, nama, jenis, nilai)`
- `dex_instanceof(obj, kelas)`, `dex_cast(obj, kelas)`
- `dex_larik_baru(jenis, panjang)`, `dex_larik_panjang(larik)`,
  `dex_larik_ambil(larik, indeks, jenis_unsur)`,
  `dex_larik_atur(larik, indeks, nilai, jenis_unsur)`
- `dex_kosong()`, `dex_teks_java(teks)` menjadi String,
  `dex_dari_java(String)` menjadi teks

Kelas dan jenis ditulis deskriptor DEX (`Landroid/view/View;`,
`I`, `J`, `Z`, `F`, `[B`). Nilai kembali primitif int/long/float/
double dianggap angka Double, boolean dianggap Boolean, void
dianggap kosong, unsur larik primitif dianggap angka. Argumen angka
Double dianggap diubah backend ke int/long/float tujuan, Boolean ke
boolean. Pengecualian Java dari intrinsik dianggap tertangkap
`coba`/`tangkap` Nusantara. Teks adalah kelas Teks berisi larik
byte; deskriptornya ditulis `L{paket}/Teks;` dan diganti backend
dengan paket aplikasi, sama seperti runtime-dex. Bentuk itu hanya
dipakai `jb_byte_ke_teks` dan `jb_teks_ke_byte` di `keadaan.nus`.
Inisialisasi global dianggap boleh memanggil `dex_baru` (kunci
dibuat di sana).

## Keputusan lubang

- Alarm: mesin menghitung mulai dari jam monoton
  `mentah_sekarang_ms` ditambah jeda, sedangkan RTC_WAKEUP membaca
  jam dinding. `mentah_jadwal_alarm` menghitung sisa dari jam
  monoton lalu memasangnya pada jam dinding sekarang, khusus
  jadwal. Tanpa itu waktu picu jauh di masa lalu dan alarm
  berbunyi seketika berulang (lubang yang juga ada di mesin C).
- `mentah_umumkan` diposkan ke UI lewat Runnable sinkron;
  pengumuman dibacakan sesudah Button disinkronkan.
- Sebab gagal mengikuti teks mesin dan jembatan tiruan
  (`status=gagal;sebab=...`, `galat=pm`, `galat=rusak`,
  `sidik=@tidak_terbaca`, kode unduhan), bukan pesan pengecualian.
- Gambar: SurfaceView ditambah Bitmap seukuran permukaan; huruf
  pola piksel 5x7 sendiri sebagai rentetan kotak, bukan huruf
  sistem. Tepi kotak bulat dan huruf tidak dihaluskan per piksel
  seperti campuran alpha C; bentuk dan ukurannya sama.
- Notifikasi SDK di bawah 26 memakai pembangun tanpa kanal
  (mesin C gagal diam-diam di sana); hasil akhirnya notifikasi
  tetap terpasang.
- Unduhan: `mentah_unduh_buka` dikerjakan utas pekerja lalu
  ditunggu karena mesin meminta kode jawaban saat itu juga;
  langkah mesin dijalankan utas latar, dan panggilan status dari
  UI yang ikut memajukan langkah diserialkan semaphore potongan.
- Penerima dingin memuat VM tamu dari aset `program.nbc` tanpa
  menjalankan `utama`; `utama` jalan sekali sebelum gambar
  pertama. Pemeriksaan katalog penerima berjalan di utas latar
  dengan hasil tertunda `goAsync`.

## Kunci dan utas

Satu kunci rekursif menjaga keadaan bersama, mesin, dan VM tamu.
Pekerjaan jaringan, salin sesi pemasangan, dan baca potongan
unduhan melepas kunci selama menunggu lalu memasangnya lagi.
Semaphore terpisah menserialkan potongan unduhan dan tugas
internet; kunci internet boleh dilepas utas penunggu sesudah
batas tunggu 45 detik lewat.
