#!/usr/bin/env python3
"""Bangun DEX APK PlaUjiToko tanpa runtime C (tahap 3).

Satu DEX berisi: unit Bantu (runtime-dex), unit Program
(runtime-nusantara + mesin-toko + jembatan-dex dalam satu
kelas, tanpa fungsi luar), kelas Teks dan Lempar, dan 12
kelas Android jb_kelas_android. Backend penyusun-dex
dikompilasi penyusun Nusantara sendiri lalu dijalankan di
VM C desktop sebagai alat bangun; APK-nya sendiri tidak
memuat pustaka asli. Keluaran bawaan
dist/classes-ujitoko-tanpa-c.dex, lalu dikemas dengan:
  python3 bangun-pengemas-nusantara.py 7 0.7-uji \\
      --tanpa-pustaka-asli \\
      --dex dist/classes-ujitoko-tanpa-c.dex \\
      --keluaran PlaUjiToko-uji-v0.7.apk
"""
import hashlib
import os
import subprocess
import sys
import tempfile

AKAR = os.path.dirname(os.path.abspath(__file__))
PAKET = os.environ.get("PLA_PAKET", "id.pla.ujitoko")


def jalankan(perintah, cwd=None):
    hasil = subprocess.run(perintah, cwd=cwd,
                           capture_output=True, text=True)
    if hasil.returncode != 0:
        raise SystemExit("perintah gagal: %s\n%s%s"
                         % (perintah[0], hasil.stdout[-1500:],
                            hasil.stderr[-500:]))
    return hasil.stdout


def main():
    keluaran = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 \
        else os.path.join(AKAR, "dist",
                          "classes-ujitoko-tanpa-c.dex")
    with tempfile.TemporaryDirectory(
            prefix="pla-dex-apk-", dir="/tmp") as folder:
        vm = os.path.join(folder, "uji_host")
        jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
                  "-o", vm,
                  os.path.join(AKAR, "jalur-pertama", "runtime",
                               "vm.c"),
                  os.path.join(AKAR, "jalur-pertama", "runtime",
                               "uji_host.c"), "-lm"])
        # Benih penyusun sekali dari sumbernya; penyusun itu
        # terbukti mengompilasi dirinya dan backend identik
        # dengan benih Python (uji-dex-program).
        penyusun_nbc = os.path.join(folder, "penyusun.nbc")
        jalankan([sys.executable,
                  os.path.join(AKAR, "jalur-pertama", "kompiler",
                               "nusantara.py"),
                  "compile",
                  os.path.join(AKAR, "penyusun", "penyusun.nus"),
                  penyusun_nbc])
        backend_nus = os.path.join(AKAR, "penyusun-dex",
                                   "dex-program.nus")
        backend_nbc = os.path.join(folder, "backend.nbc")
        with open(os.path.join(folder, "penyusun-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("%s\n%s\n%s\n" % (
                backend_nus, backend_nbc,
                os.path.dirname(backend_nus)))
        print(jalankan([vm, penyusun_nbc], cwd=folder)
              .strip().splitlines()[0])

        baris = [PAKET, keluaran,
                 "unit Bantu %s -" % os.path.join(
                     AKAR, "runtime-dex", "runtime-dex.nus")]
        for nama in ("byte", "nilai", "json", "bawaan", "muat",
                     "vm", "opcode", "opcode-lanjut"):
            baris.append("unit Program %s -" % os.path.join(
                AKAR, "runtime-nusantara", nama + ".nus"))
        baris.append("unit Program %s -" % os.path.join(
            AKAR, "mesin-toko", "mesin.nus"))
        baris.append("unit Program %s -" % os.path.join(
            AKAR, "jembatan-dex", "jembatan.nus"))
        baris.append("kelas_android")
        with open(os.path.join(folder, "dex-program-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("\n".join(baris) + "\n")
        print(jalankan([vm, backend_nbc], cwd=folder)
              .strip().splitlines()[0])
    data = open(keluaran, "rb").read()
    print("DEX APK selesai: %s (%d byte, sha256 %s)"
          % (keluaran, len(data),
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
