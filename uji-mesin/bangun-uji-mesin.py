#!/usr/bin/env python3
"""Bukti tahap 2 runtime Nusantara: mesin tuan rumah toko
ditulis Bahasa Nusantara (mesin-toko/) di atas jembatan
mentah tiruan, dibandingkan persis dengan harness C
pembanding yang keputusannya disalin dari jalur_toko.h dan
jembatan tiruannya sama. Skenario toko penuh memakai
bytecode PlaUjiToko yang sama (dibuktikan tidak berubah),
skenario mesin memanggil semua keputusan host: verifikasi
sidik jari/paket/versi, unduhan persen/Batal/lanjut,
notifikasi sekali, jadwal periksa, katalog tersimpan,
tombol Instal/Perbarui/Buka/Lepas, dan intent status.
Runtime-mesin sendiri dikompilasi penyusun Nusantara dan
dibandingkan byte demi byte dengan benih Python."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UJI = os.path.join(AKAR, "uji-mesin")


def jalankan(perintah, cwd=None):
    hasil = subprocess.run(perintah, cwd=cwd, capture_output=True,
                           text=True)
    if hasil.returncode != 0:
        raise SystemExit("perintah gagal: %s\n%s%s" % (
            perintah[0], hasil.stdout[-2000:],
            hasil.stderr[-1000:]))
    return hasil.stdout


def aplikasi(nama, paket, kategori, versi_code, versi_nama):
    return {
        "nama": nama, "package": paket, "repo": "pla-uji",
        "catatan": nama + " update kali ini: perbaikan uji.",
        "ikon": "", "kategori": kategori,
        "deskripsi": ("Paragraf pertama " + nama + ".\n\n" +
                      "Paragraf kedua " + nama + ".\n\n" +
                      "Paragraf ketiga " + nama + ".\n\n" +
                      "Paragraf keempat " + nama + "."),
        "varian": [{
            "abi": "arm64-v8a", "label": "64-bit",
            "repo": "pla-uji", "status": "siap",
            "ukuranByte": 10485760,
            "url": "https://github.com/anwarlutfi58-cmd/" +
                   "pla-uji/releases/download/v1/app.apk",
            "versionCode": versi_code,
            "versionName": versi_nama,
        }, {
            "abi": "universal", "label": "Universal",
            "repo": "pla-uji", "status": "siap",
            "ukuranByte": 20971520,
            "url": "https://github.com/anwarlutfi58-cmd/" +
                   "pla-uji/releases/download/v1/app-uni.apk",
            "versionCode": versi_code,
            "versionName": versi_nama,
        }],
    }


def katalog(versi_katalog, manager_code):
    daftar = [
        aplikasi("PLA Store", "id.pla.store", "Alat Bantu",
                 300, "1.0.77"),
        aplikasi("PLA Manager", "id.pla.manager", "Alat Bantu",
                 manager_code, "1.4.674"),
        aplikasi("PLA Installer", "id.pla.installer",
                 "Alat Bantu", 100, "1.0.0"),
        aplikasi("PLA Game", "id.pla.game", "Game",
                 200, "1.0.14"),
        aplikasi("PLA Player", "id.pla.player",
                 "Musik dan Audio", 100, "1.1.62"),
        aplikasi("PLA Room Player", "id.pla.room",
                 "Musik dan Audio", 100, "1.0.0"),
        aplikasi("PLA Voice Keyboard", "id.pla.keyboard",
                 "Aksesibilitas", 100, "1.0.224"),
        aplikasi("TTS2", "id.pla.tts2", "Aksesibilitas",
                 100, "1.0.0"),
        aplikasi("Tap-Tap Layar", "id.pla.taptap",
                 "Aksesibilitas", 100, "1.0.0"),
        aplikasi("PLA Mata Netra", "id.pla.mata",
                 "Aksesibilitas", 100, "1.2.21"),
        aplikasi("Nusantara AI", "com.lutfi.nusantaraai",
                 "Islami", 100, "1.0.43"),
    ]
    return json.dumps({"versiKatalog": versi_katalog,
                       "aplikasi": daftar},
                      ensure_ascii=False, indent=1)


def ketuk(idx):
    return "panggil sentuh 540 %s 0" % (213.84 + idx * 190 + 90)


PERINTAH_TOKO = [
    "panggil utama", "panggil gambar",
    ketuk(5), "panggil gambar",
    ketuk(0), "panggil gambar",
    ketuk(1), "panggil gambar",
    ketuk(0), "panggil gambar",
    ketuk(1), "panggil gambar",
    ketuk(1), "panggil gambar",
    "panggil gambar", "panggil gambar",
    ketuk(2), "panggil gambar",
    ketuk(3), "panggil gambar",
    ketuk(4), "panggil gambar",
    ketuk(1), "panggil gambar",
    ketuk(5), "panggil gambar",
    ketuk(3), "panggil gambar",
    "panggil kembali_layar",
]


def siapkan_folder(folder, bytecode, perintah):
    os.makedirs(folder)
    with open(os.path.join(folder, "katalog-tersimpan.json"),
              "w", encoding="utf-8") as f:
        f.write(katalog(63, 150))
    with open(os.path.join(folder, "katalog-jaringan.json"),
              "w", encoding="utf-8") as f:
        f.write(katalog(64, 151))
    with open(os.path.join(folder, "runtime-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write(bytecode + "\n" + "\n".join(perintah) + "\n")


def bandingkan(nama, perintah, bytecode, vm_host, harness_c,
               runtime_nbc, folder_kerja):
    folder_c = os.path.join(folder_kerja, nama + "-c")
    folder_nus = os.path.join(folder_kerja, nama + "-nus")
    siapkan_folder(folder_c, bytecode, perintah)
    siapkan_folder(folder_nus, bytecode, perintah)
    mulai = time.time()
    keluar_c = jalankan([harness_c], cwd=folder_c)
    waktu_c = time.time() - mulai
    mulai = time.time()
    keluar_nus = jalankan([vm_host, runtime_nbc], cwd=folder_nus)
    keluar_nus = "\n".join(
        b for b in keluar_nus.splitlines()
        if not b.startswith("RINGKASAN ")) + "\n"
    waktu_nus = time.time() - mulai
    if keluar_c != keluar_nus:
        baris_c = keluar_c.splitlines()
        baris_nus = keluar_nus.splitlines()
        for i in range(max(len(baris_c), len(baris_nus))):
            a = baris_c[i] if i < len(baris_c) else "<habis>"
            b = baris_nus[i] if i < len(baris_nus) else "<habis>"
            if a != b:
                raise SystemExit(
                    "keluaran %s beda baris %d:\nC:   %s\n"
                    "NUS: %s" % (nama, i + 1, a, b))
        raise SystemExit("keluaran %s beda" % nama)
    for berkas in ("katalog-tersimpan.json",
                   "tanda-notifikasi.txt"):
        isi = []
        for folder in (folder_c, folder_nus):
            jalur = os.path.join(folder, berkas)
            isi.append(open(jalur, "rb").read()
                       if os.path.exists(jalur) else None)
        if isi[0] != isi[1]:
            raise SystemExit("berkas %s %s beda" % (nama, berkas))
    print("LULUS %s: %d baris keluaran identik, "
          "mesin C %.2f detik, mesin Nusantara %.2f detik" % (
              nama, len(keluar_c.splitlines()), waktu_c,
              waktu_nus))
    return keluar_c


def main():
    folder = tempfile.mkdtemp(prefix="uji-mesin-", dir="/tmp")
    print("Folder bukti:", folder)
    vm_host = os.path.join(folder, "uji_host")
    harness_c = os.path.join(folder, "harness_mesin_c")
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-o", vm_host,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "uji_host.c"), "-lm"])
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-Wall", "-o", harness_c,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(UJI, "harness_mesin_c.c"), "-lm"])
    kompiler_py = os.path.join(AKAR, "jalur-pertama",
                               "kompiler", "nusantara.py")
    sumber_runtime = os.path.join(AKAR, "runtime-nusantara",
                                  "runtime-mesin.nus")
    runtime_benih = os.path.join(folder, "runtime-mesin-benih.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              sumber_runtime, runtime_benih])
    penyusun_nbc = os.path.join(folder, "penyusun.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "penyusun", "penyusun.nus"),
              penyusun_nbc])
    runtime_nbc = os.path.join(folder, "runtime-mesin.nbc")
    with open(os.path.join(folder, "penyusun-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write("%s\n%s\n%s\n" % (
            sumber_runtime, runtime_nbc,
            os.path.dirname(sumber_runtime)))
    print(jalankan([vm_host, penyusun_nbc], cwd=folder)
          .strip().splitlines()[0])
    sidik = [hashlib.sha256(open(j, "rb").read()).hexdigest()
             for j in (runtime_benih, runtime_nbc)]
    if sidik[0] != sidik[1]:
        raise SystemExit("bytecode runtime-mesin benih dan "
                         "penyusun Nusantara beda")
    print("LULUS runtime-mesin dikompilasi penyusun Nusantara "
          "identik byte demi byte (%d byte)" %
          os.path.getsize(runtime_nbc))

    # Bytecode toko tidak berubah dari yang di APK uji-v0.6.
    toko_ulang = os.path.join(folder, "uji-toko-ulang.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "uji-toko.nus"), toko_ulang])
    toko_nbc = os.path.join(AKAR, "dist", "uji-toko.nbc")
    sidik_toko = [hashlib.sha256(open(j, "rb").read()).hexdigest()
                  for j in (toko_nbc, toko_ulang)]
    if sidik_toko[0] != sidik_toko[1]:
        raise SystemExit("bytecode toko berubah")
    print("LULUS bytecode toko identik (%s)" % sidik_toko[0][:16])

    # Isi mesin hanya kebutuhan toko.
    terlarang = ("kamera", "mikrofon", "sensor", "bluetooth",
                 "equalizer", "rekam", "lokasi", "kontak",
                 "sms", "sqlite", "shell")
    folder_mesin = os.path.join(AKAR, "mesin-toko")
    total_baris = 0
    for nama in sorted(os.listdir(folder_mesin)):
        isi = open(os.path.join(folder_mesin, nama),
                   encoding="utf-8").read()
        total_baris += len(isi.splitlines())
        for kata in terlarang:
            if kata in isi.lower():
                raise SystemExit("kata terlarang %s di %s" %
                                 (kata, nama))
    print("LULUS isi mesin hanya kebutuhan toko "
          "(%d baris, tanpa kata terlarang)" % total_baris)

    keluar_toko = bandingkan("toko", PERINTAH_TOKO, toko_nbc,
                             vm_host, harness_c, runtime_nbc,
                             folder)
    for penanda in ("Katalog tersimpan tampil, 11 aplikasi",
                    "Katalog asli terambil dan tersimpan, "
                    "11 aplikasi, versi katalog 64",
                    "JEMBATAN mentah_notifikasi 7701",
                    "Mengunduh PLA Manager 50 persen",
                    "Unduhan dibatalkan",
                    "Memasang PLA Manager, tunggu sampai selesai",
                    "Menghapus PLA Manager: menunggu "
                    "persetujuan di layar sistem",
                    "Paragraf keempat PLA Manager."):
        if penanda not in keluar_toko:
            raise SystemExit("penanda toko hilang: " + penanda)
    print("LULUS penanda alur toko lengkap")

    mesin_nbc = os.path.join(folder, "uji-mesin.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(UJI, "sumber", "uji-mesin.nus"),
              mesin_nbc])
    keluar_mesin = bandingkan("mesin", ["panggil utama"],
                              mesin_nbc, vm_host, harness_c,
                              runtime_nbc, folder)
    for penanda in (
            "sidik jari penandatangan bukan kunci PLA resmi",
            "nama paket APK tidak cocok dengan katalog",
            "versi APK lebih rendah dari katalog, ditolak",
            "versi APK lebih rendah dari yang terpasang",
            "alamat unduhan bukan GitHub resmi PLA",
            "unduhan lain sedang berjalan",
            "server menjawab kode 404",
            "sambungan putus di tengah unduhan, mencoba "
            "lagi sendiri dari byte terakhir",
            "unduh putus status 3 status=ok;keadaan=selesai",
            "unduh putus-ulang akhir status=ok;"
            "keadaan=selesai",
            "unduh putus-batal status 2 status=ok;"
            "keadaan=dibatalkan",
            "unduh buka-gagal akhir status=ok;"
            "keadaan=selesai",
            "sudah dicoba 10 kali",
            "periksa latar 1 1",
            "tanda 1 id.pla.manager=151;",
            "intent menunggu 1",
            "PLA Manager berhasil terpasang",
            "dibatalkan pengguna",
            "SELESAI utama hasil=7"):
        if penanda not in keluar_mesin:
            raise SystemExit("penanda mesin hilang: " + penanda)
    print("LULUS penanda keputusan mesin lengkap")
    print("SEMUA BUKTI TAHAP 2 LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
