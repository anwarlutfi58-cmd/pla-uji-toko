#!/usr/bin/env python3
"""Bangun PlaUjiToko dengan pengemas Bahasa Nusantara sendiri.

Rantai: penyusun Nusantara (penyusun/) mengompilasi program
toko dan pengemas (pengemas/), keduanya dijalankan di VM C
(uji_host dari runtime/vm.c). Pengemas Nusantara membuat
manifest biner, ZIP sejajar, tanda tangan v1+v2 kunci PLA
resmi. Skrip Python ini hanya menyiapkan PEM sementara dari
brankas lokal, memeriksa sidik jari sertifikat, dan
menjalankan tahap-tahap itu; nilai sandi/kunci tidak pernah
dicetak, dicatat, atau dimasukkan ke repo. Runtime memakai
varian khusus toko (NUSANTARA_TOKO_SAJA, bangun.sh toko) dan
DEX khusus toko (buat_dex.py --toko): tanpa isi kamera,
mikrofon, sensor, Bluetooth, equalizer, dan media generik.

Mode tanpa pustaka asli (APK tanpa .so, tahap APK tanpa
pustaka C): tambah --tanpa-pustaka-asli. Mode ini memakai
DEX dan .nbc yang sudah ada (tidak membangun runtime C,
tidak membuat DEX baru, tidak menimpa dist/PlaUjiToko.apk);
keluaran bawaannya dist/PlaUjiToko-tanpa-pustaka-asli.apk.
Pilihan lain: --dex <jalur> memakai DEX lain yang sudah
jadi, --keluaran <jalur> menentukan APK hasil, dan
--tanpa-assets-program membuang assets/program.nbc/.nus
bila program sudah berada di dalam DEX. Contoh:
  python3 bangun-pengemas-nusantara.py 6 0.6-uji \\
      --tanpa-pustaka-asli
"""
import hashlib
import os
import subprocess
import sys
import tempfile

AKAR = os.path.dirname(os.path.abspath(__file__))
BRANKAS = os.path.expanduser("~/workspace/pla-game-signing")
SIDIK_RESmi = ("3C:F4:FF:F1:73:AF:5E:17:D9:F3:18:F3:B8:71:E0:56:"
               "22:7B:A1:CA:BA:54:3F:EF:25:E7:A3:51:E1:13:C2:8F")


def baca_sandi():
    isi = {}
    with open(os.path.join(BRANKAS, "sandi.properties"),
              encoding="utf-8") as f:
        for baris in f:
            baris = baris.strip()
            if not baris or baris.startswith("#"):
                continue
            for pemisah in ("=", ":"):
                if pemisah in baris:
                    kunci, nilai = baris.split(pemisah, 1)
                    isi[kunci.strip().lower()] = nilai.strip()
                    break
    for kunci, nilai in isi.items():
        if "pass" in kunci or "sandi" in kunci:
            return nilai
    raise SystemExit("sandi kunci tidak ditemukan di brankas")


def jalankan(perintah, env=None, cwd=None):
    hasil = subprocess.run(perintah, env=env, cwd=cwd,
                           capture_output=True, text=True)
    if hasil.returncode != 0:
        raise SystemExit("perintah gagal: %s\n%s%s"
                         % (perintah[0], hasil.stdout[-800:],
                            hasil.stderr[-500:]))
    return hasil.stdout


def ambil_opsi(argumen, nama):
    """Ambil --nama <nilai> dari daftar, kembalikan nilainya."""
    if nama not in argumen:
        return None
    indeks = argumen.index(nama)
    if indeks + 1 >= len(argumen):
        raise SystemExit("pilihan %s butuh nilai jalur" % nama)
    nilai = argumen[indeks + 1]
    del argumen[indeks:indeks + 2]
    return nilai


def main():
    argumen = list(sys.argv[1:])
    tanpa_pustaka_asli = "--tanpa-pustaka-asli" in argumen
    if tanpa_pustaka_asli:
        argumen.remove("--tanpa-pustaka-asli")
    tanpa_assets = "--tanpa-assets-program" in argumen
    if tanpa_assets:
        argumen.remove("--tanpa-assets-program")
    # Jalur relatif diartikan dari folder pemanggil, bukan
    # folder sementara tempat pengemas dijalankan.
    dex_pilihan = ambil_opsi(argumen, "--dex")
    if dex_pilihan:
        dex_pilihan = os.path.abspath(dex_pilihan)
    keluar_pilihan = ambil_opsi(argumen, "--keluaran")
    paket_pilihan = ambil_opsi(argumen, "--paket") or "id.pla.ujitoko"
    ikon_pilihan = ambil_opsi(argumen, "--ikon")
    if ikon_pilihan:
        ikon_pilihan = os.path.abspath(ikon_pilihan)
    label_pilihan = ambil_opsi(argumen, "--label") or "PlaUjiToko"
    kompilasi_toko = "--kompilasi-toko" in argumen
    if kompilasi_toko:
        argumen.remove("--kompilasi-toko")
    if keluar_pilihan:
        keluar_pilihan = os.path.abspath(keluar_pilihan)
    versi_code = int(argumen[0]) if argumen else 6
    versi_nama = argumen[1] if len(argumen) > 1 else "0.6-uji"
    sandi = baca_sandi()
    env = dict(os.environ)
    env["PLA_SANDI_SEMENTARA"] = sandi
    with tempfile.TemporaryDirectory(
            prefix="pla-pengemas-", dir="/tmp") as folder:
        os.chmod(folder, 0o700)
        kunci_pem = os.path.join(folder, "kunci.pem")
        sertifikat_pem = os.path.join(folder, "sertifikat.pem")
        p12 = os.path.join(BRANKAS, "kunci.p12")
        jalankan(["openssl", "pkcs12", "-legacy", "-in", p12,
                  "-passin", "env:PLA_SANDI_SEMENTARA",
                  "-nocerts", "-nodes", "-out", kunci_pem], env)
        jalankan(["openssl", "pkcs12", "-legacy", "-in", p12,
                  "-passin", "env:PLA_SANDI_SEMENTARA",
                  "-clcerts", "-nokeys",
                  "-out", sertifikat_pem], env)
        der_jalur = os.path.join(folder, "sertifikat.der")
        jalankan(["openssl", "x509", "-in", sertifikat_pem,
                  "-outform", "DER", "-out", der_jalur], env)
        with open(der_jalur, "rb") as f:
            sidik = hashlib.sha256(f.read()).hexdigest().upper()
        sidik_kolon = ":".join(
            sidik[i:i + 2] for i in range(0, len(sidik), 2))
        if sidik_kolon != SIDIK_RESmi:
            raise SystemExit(
                "sidik jari sertifikat bukan kunci PLA resmi, "
                "APK tidak dibangun")
        print("Sidik jari sertifikat cocok kunci PLA resmi.")

        # VM C desktop untuk menjalankan penyusun + pengemas.
        vm = os.path.join(folder, "uji_host")
        # Batas langkah dinaikkan hanya untuk VM desktop alat
        # bangun (tanda tangan RSA pengemas melewati batas
        # aplikasi); runtime Android di APK tetap bawaan.
        jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
                  "-o", vm,
                  os.path.join(AKAR, "jalur-pertama", "runtime",
                               "vm.c"),
                  os.path.join(AKAR, "jalur-pertama", "runtime",
                               "uji_host.c"), "-lm"], env)
        # Benih penyusun: dikompilasi sekali dari sumbernya;
        # penyusun itu sendiri terbukti mengompilasi dirinya
        # identik (uji-v0.4), jadi benih tidak mengubah hasil.
        penyusun_nbc = os.path.join(folder, "penyusun.nbc")
        jalankan([sys.executable,
                  os.path.join(AKAR, "jalur-pertama", "kompiler",
                               "nusantara.py"),
                  "compile",
                  os.path.join(AKAR, "penyusun", "penyusun.nus"),
                  penyusun_nbc], env)

        def kompilasi_nusantara(sumber, keluar):
            with open(os.path.join(folder, "penyusun-masuk.txt"),
                      "w", encoding="utf-8") as f:
                f.write("%s\n%s\n%s\n" % (
                    sumber, keluar, os.path.dirname(sumber)))
            hasil = jalankan([vm, penyusun_nbc], env, cwd=folder)
            print(hasil.strip().splitlines()[0])

        toko_nbc = os.path.join(AKAR, "dist", "uji-toko.nbc")
        dex = dex_pilihan or os.path.join(
            AKAR, "dist", "classes-ujitoko.dex")
        if tanpa_pustaka_asli:
            # Pakai DEX/.nbc yang sudah ada persis; runtime C
            # dan DEX tidak dibangun ulang pada mode ini.
            for jalur, keterangan in (
                    (dex, "DEX"), (toko_nbc, "bytecode .nbc")):
                if not tanpa_assets or keterangan == "DEX":
                    if not os.path.isfile(jalur):
                        raise SystemExit(
                            "%s tidak ditemukan: %s"
                            % (keterangan, jalur))
            print("Mode tanpa pustaka asli: DEX yang ada "
                  "dipakai, runtime C tidak dibangun.")
            if kompilasi_toko:
                kompilasi_nusantara(
                    os.path.join(AKAR, "uji-toko.nus"), toko_nbc)
        else:
            kompilasi_nusantara(
                os.path.join(AKAR, "uji-toko.nus"), toko_nbc)
        pengemas_nbc = os.path.join(folder, "pengemas.nbc")
        kompilasi_nusantara(
            os.path.join(AKAR, "pengemas", "pengemas.nus"),
            pengemas_nbc)

        if tanpa_pustaka_asli:
            jalur_so = ["-", "-", "-"]
            keluar = keluar_pilihan or os.path.join(
                AKAR, "dist",
                "PlaUjiToko-tanpa-pustaka-asli.apk")
        else:
            # Runtime khusus toko + DEX khusus toko.
            jalankan(["bash",
                      os.path.join(AKAR, "jalur-pertama",
                                   "runtime", "bangun.sh"),
                      "toko"], env)
            jalankan([sys.executable,
                      os.path.join(AKAR, "jalur-pertama",
                                   "alat", "buat_dex.py"),
                      "--package", "id.pla.ujitoko", "--toko",
                      "--out", dex], env)
            runtime = os.path.join(
                AKAR, "jalur-pertama", "runtime", "build",
                "toko")
            jalur_so = [
                os.path.join(runtime, "arm64-v8a",
                             "libnusantara.so"),
                os.path.join(runtime, "armeabi-v7a",
                             "libnusantara.so"),
                os.path.join(runtime, "x86_64",
                             "libnusantara.so"),
            ]
            keluar = keluar_pilihan or os.path.join(
                AKAR, "dist", "PlaUjiToko.apk")
        baris_masuk = jalur_so + [
            "-" if tanpa_assets else toko_nbc,
            "-" if tanpa_assets else os.path.join(
                AKAR, "uji-toko.nus"),
            dex,
            paket_pilihan, label_pilihan,
            str(versi_code), versi_nama,
            kunci_pem, sertifikat_pem, keluar,
        ]
        if ikon_pilihan:
            baris_masuk.append(ikon_pilihan)
        with open(os.path.join(folder, "pengemas-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("\n".join(baris_masuk) + "\n")
        hasil = jalankan([vm, pengemas_nbc], env, cwd=folder)
        print(hasil.strip().splitlines()[0])
    print("APK uji selesai: %s" % keluar)
    return 0


if __name__ == "__main__":
    sys.exit(main())
