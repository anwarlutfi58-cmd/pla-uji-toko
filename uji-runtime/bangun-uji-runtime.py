#!/usr/bin/env python3
"""Bukti tahap 1 runtime Nusantara: VM Nusantara menjalankan
bytecode yang sama dengan VM C dan keluarannya dibandingkan
persis, termasuk catatan panggilan tuan rumah toko dan
berkas yang ditulis program toko.

Skenario: program uji dasar (closure, kelas, coba/lempar,
kamus, JSON, bawaan) dan PlaUjiToko sungguhan (utama,
gambar kelompok, Segarkan, masuk kelompok, rincian,
Perbarui, Batal unduhan, Coba lagi, pasang, Tentang,
Baca selengkapnya, Kembali, Lepas) dengan katalog tiruan
11 aplikasi dan tuan rumah tiruan yang sama di kedua VM.
Runtime Nusantara sendiri dikompilasi penyusun Nusantara
dan dibandingkan byte demi byte dengan benih Python.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UJI = os.path.join(AKAR, "uji-runtime")


def jalankan(perintah, cwd=None):
    hasil = subprocess.run(perintah, cwd=cwd, capture_output=True,
                           text=True)
    if hasil.returncode != 0:
        raise SystemExit("perintah gagal: %s\n%s%s" % (
            perintah[0], hasil.stdout[-1500:],
            hasil.stderr[-800:]))
    return hasil.stdout


def aplikasi(nama, paket, kategori, versi_code, versi_nama):
    return {
        "nama": nama,
        "package": paket,
        "repo": "pla-uji",
        "catatan": nama + " update kali ini: perbaikan uji.",
        "ikon": "",
        "kategori": kategori,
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
    # Tata letak toko: kepala 213.84, baris tinggi 180,
    # jarak antarbaris 190, ketuk tengah baris idx.
    return "panggil sentuh 540 %s 0" % (213.84 + idx * 190 + 90)


PERINTAH_TOKO = [
    "panggil utama",
    "panggil gambar",
    ketuk(5),            # Segarkan Katalog
    "panggil gambar",
    ketuk(0),            # Alat Bantu
    "panggil gambar",
    ketuk(1),            # PLA Manager
    "panggil gambar",
    ketuk(0),            # Perbarui aplikasi
    "panggil gambar",    # unduhan 50 persen
    ketuk(1),            # Batal
    "panggil gambar",    # dibatalkan
    ketuk(1),            # Coba lagi
    "panggil gambar",    # unduhan 50 persen lagi
    "panggil gambar",    # selesai, pasang, ke rincian
    "panggil gambar",    # rincian tergambar ulang
    ketuk(2),            # Tentang aplikasi ini
    "panggil gambar",
    ketuk(3),            # Baca selengkapnya
    "panggil gambar",
    ketuk(4),            # Kembali ke rincian
    "panggil gambar",
    ketuk(1),            # Lepas aplikasi
    "panggil gambar",
    ketuk(5),            # Kembali ke daftar
    "panggil gambar",
    ketuk(3),            # Kembali ke kelompok
    "panggil gambar",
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
               folder_kerja):
    folder_c = os.path.join(folder_kerja, nama + "-c")
    folder_nus = os.path.join(folder_kerja, nama + "-nus")
    siapkan_folder(folder_c, bytecode, perintah)
    siapkan_folder(folder_nus, bytecode, perintah)
    mulai = time.time()
    keluar_c = jalankan([harness_c], cwd=folder_c)
    waktu_c = time.time() - mulai
    mulai = time.time()
    keluar_nus = jalankan(
        [vm_host, os.path.join(folder_kerja, "runtime.nbc")],
        cwd=folder_nus)
    # uji_host desktop mencetak ringkasan host tiruannya
    # sendiri; itu bukan keluaran program yang dibandingkan.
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
          "VM C %.2f detik, VM Nusantara %.2f detik" % (
              nama, len(keluar_c.splitlines()), waktu_c,
              waktu_nus))
    return keluar_c


def main():
    folder = tempfile.mkdtemp(prefix="uji-runtime-",
                              dir="/tmp")
    print("Folder bukti:", folder)
    vm_host = os.path.join(folder, "uji_host")
    harness_c = os.path.join(folder, "harness_c")
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-o", vm_host,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "uji_host.c"), "-lm"])
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-o", harness_c,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(UJI, "harness_vm_c.c"), "-lm"])
    kompiler_py = os.path.join(AKAR, "jalur-pertama",
                               "kompiler", "nusantara.py")
    # Runtime dikompilasi benih Python, lalu penyusun
    # Nusantara; hasilnya harus identik byte demi byte.
    runtime_benih = os.path.join(folder, "runtime-benih.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "runtime-nusantara",
                           "runtime.nus"), runtime_benih])
    penyusun_nbc = os.path.join(folder, "penyusun.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "penyusun", "penyusun.nus"),
              penyusun_nbc])
    sumber_runtime = os.path.join(AKAR, "runtime-nusantara",
                                  "runtime.nus")
    runtime_nbc = os.path.join(folder, "runtime.nbc")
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
        raise SystemExit("bytecode runtime benih dan penyusun "
                         "Nusantara beda")
    print("LULUS runtime dikompilasi penyusun Nusantara "
          "identik byte demi byte (%d byte)" %
          os.path.getsize(runtime_nbc))

    dasar_nbc = os.path.join(folder, "uji-dasar.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(UJI, "sumber", "uji-dasar.nus"),
              dasar_nbc])
    bandingkan("dasar", ["panggil utama"], dasar_nbc,
               vm_host, harness_c, folder)

    toko_nbc = os.path.join(AKAR, "dist", "uji-toko.nbc")
    keluar = bandingkan("toko", PERINTAH_TOKO, toko_nbc,
                        vm_host, harness_c, folder)
    for penanda in ("Katalog tersimpan tampil, 11 aplikasi",
                    "Katalog asli terambil dan tersimpan, "
                    "11 aplikasi, versi katalog 64",
                    "HOST toko_notifikasi Pembaruan tersedia",
                    "Mengunduh PLA Manager 50 persen",
                    "Unduhan dibatalkan",
                    "Pemasangan selesai (tiruan)",
                    "Paragraf keempat PLA Manager."):
        if penanda not in keluar:
            raise SystemExit("penanda toko hilang: " + penanda)
    print("LULUS penanda alur toko lengkap")
    print("SEMUA BUKTI TAHAP 1 LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
