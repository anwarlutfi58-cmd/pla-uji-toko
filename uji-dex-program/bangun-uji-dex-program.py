#!/usr/bin/env python3
"""Bukti backend Nusantara ke DEX (tahap 3, bagian backend
program) di komputer:

1. Backend penyusun-dex/dex-program.nus dikompilasi
   penyusun Nusantara identik byte demi byte dengan benih
   Python.
2. DEX runtime+mesin (unit Bantu runtime-dex, unit Program
   runtime-nusantara + mesin-toko + pintu uji, unit
   Jembatan tiruan hanya untuk bukti) dan DEX toko sebagai
   bukti sumber sah menurut dexdump SDK, tanpa kata
   terlarang di luar kebutuhan toko.
3. Semantik dijalankan penafsir DEX subset
   (PenafsirDex.java di JVM komputer) yang membaca DEX
   hasil apa adanya;
   skenario toko penuh dan mesin dibandingkan persis
   dengan runtime-mesin tahap 2 di VM C pada folder yang
   sama. Ini bukan ART dan bukan bukti jalan di HP.
4. Program semantik kecil dibandingkan VM C lawan DEX,
   intrinsik dex_* diuji terhadap keluaran harapan, dan
   subset di luar dukungan (kelas, fungsi bersarang,
   fungsi anonim, panggil nilai, fungsi tidak dikenal)
   ditolak jelas.
5. Bytecode toko dist/uji-toko.nbc tidak berubah.

Tidak ada APK diterbitkan dan PLA Store resmi, katalog,
serta menu 7 tidak diubah oleh bukti ini.
"""
import hashlib
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import time

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UJI = os.path.join(AKAR, "uji-dex-program")
DEXDUMP = os.path.expanduser(
    "~/workspace/tools/android-sdk/build-tools/34.0.0/dexdump")
PAKET = "id.pla.ujitoko"
DESC = "Lid/pla/ujitoko/%s;"

MENTAH = [
    ("mentah_layar_lebar", 0), ("mentah_layar_tinggi", 0),
    ("mentah_gambar_latar", 3), ("mentah_gambar_kotak", 7),
    ("mentah_gambar_kotak_bulat", 8),
    ("mentah_gambar_teks", 7), ("mentah_catat_tombol", 5),
    ("mentah_catat_status", 1),
    ("mentah_folder_aplikasi", 0), ("mentah_abi", 0),
    ("mentah_sdk", 0), ("mentah_versi_terpasang", 1),
    ("mentah_nama_versi", 1), ("mentah_buka", 1),
    ("mentah_lepas", 2), ("mentah_info_apk", 1),
    ("mentah_pasang_sesi", 5), ("mentah_internet_ambil", 1),
    ("mentah_ukuran_berkas", 1), ("mentah_sekarang_ms", 0),
    ("mentah_unduh_buka", 4), ("mentah_unduh_potongan", 2),
    ("mentah_unduh_tutup", 0), ("mentah_notifikasi", 7),
    ("mentah_notifikasi_hapus", 1),
    ("mentah_jadwal_alarm", 3), ("mentah_umumkan", 1),
    ("mentah_gambar_ulang", 0), ("mentah_sinkron", 0),
    ("mentah_buka_konfirmasi", 0),
]

HOST_TOKO = [
    ("layar_lebar", 0), ("layar_tinggi", 0),
    ("gambar_latar", 3), ("gambar_kotak", 7),
    ("gambar_kotak_bulat", 8), ("gambar_teks", 7),
    ("catat_tombol", 5), ("catat_status", 1),
    ("folder_aplikasi", 0), ("internet_ambil", 1),
    ("toko_abi", 0), ("toko_versi_terpasang", 1),
    ("toko_nama_versi", 1), ("toko_buka", 1),
    ("toko_lepas", 2), ("toko_pasang", 4),
    ("toko_status", 0), ("toko_unduh", 2),
    ("toko_unduh_status", 0), ("toko_unduh_batal", 0),
    ("toko_notifikasi", 2), ("toko_notifikasi_hapus", 0),
    ("toko_jadwal_periksa", 0),
]

TERLARANG = ("kamera", "camera", "mikrofon", "sensor",
             "bluetooth", "equalizer", "rekam", "lokasi",
             "kontak", "sms", "sqlite", "shell")


def jalankan(perintah, cwd=None, boleh_gagal=False):
    hasil = subprocess.run(perintah, cwd=cwd,
                           capture_output=True, text=True)
    if hasil.returncode != 0 and not boleh_gagal:
        raise SystemExit("perintah gagal: %s\n%s%s" % (
            perintah[0], hasil.stdout[-3000:],
            hasil.stderr[-1000:]))
    return hasil


def sidik(jalur):
    return hashlib.sha256(open(jalur, "rb").read()).hexdigest()


def muat_modul(nama, jalur):
    spec = importlib.util.spec_from_file_location(nama, jalur)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


class Pembangun:
    def __init__(self, folder, vm_host, backend_nbc):
        self.folder = folder
        self.vm_host = vm_host
        self.backend_nbc = backend_nbc

    def buat_dex(self, nama, unit, luar):
        """unit: [(NamaKelas, jalur_sumber, basis)]"""
        folder = os.path.join(self.folder, "dex-" + nama)
        os.makedirs(folder)
        keluaran = os.path.join(folder, nama + ".dex")
        baris = [PAKET, keluaran]
        for nama_kelas, jalur, basis in unit:
            baris.append("unit %s %s %s" %
                         (nama_kelas, jalur, basis))
        for nama_luar, jumlah in luar:
            baris.append("luar %s %d" % (nama_luar, jumlah))
        with open(os.path.join(folder,
                               "dex-program-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("\n".join(baris) + "\n")
        mulai = time.time()
        hasil = jalankan([self.vm_host, self.backend_nbc],
                         cwd=folder)
        waktu = time.time() - mulai
        cocok = re.search(
            r"\((\d+) byte, (\d+) kelas, (\d+) metode, "
            r"(\d+) fungsi, (\d+) global\)", hasil.stdout)
        if not cocok:
            raise SystemExit("ringkasan backend %s tidak "
                             "terbaca:\n%s" %
                             (nama, hasil.stdout))
        statistik = tuple(int(x) for x in cocok.groups())
        if statistik[0] != os.path.getsize(keluaran):
            raise SystemExit("ukuran DEX %s tidak sama "
                             "ringkasan" % nama)
        print("DEX %s: %d byte, %d kelas, %d metode, "
              "%d fungsi, %d global (backend %.1f detik)" %
              ((nama,) + statistik + (waktu,)))
        return keluaran, statistik

    def buat_dex_gagal(self, nama, sumber, penanda):
        folder = os.path.join(self.folder, "tolak-" + nama)
        os.makedirs(folder)
        jalur_sumber = os.path.join(folder, nama + ".nus")
        with open(jalur_sumber, "w", encoding="utf-8") as f:
            f.write(sumber)
        keluaran = os.path.join(folder, nama + ".dex")
        with open(os.path.join(folder,
                               "dex-program-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("%s\n%s\nunit Program %s -\n" %
                    (PAKET, keluaran, jalur_sumber))
        hasil = jalankan([self.vm_host, self.backend_nbc],
                         cwd=folder, boleh_gagal=True)
        if hasil.returncode == 0:
            raise SystemExit("penolakan %s tidak gagal" % nama)
        if penanda not in hasil.stdout:
            raise SystemExit(
                "pesan penolakan %s tidak jelas:\n%s" %
                (nama, hasil.stdout[-1000:]))
        if os.path.exists(keluaran):
            raise SystemExit("DEX setengah jadi %s terbit" %
                             nama)
        print("LULUS penolakan %s jelas" % nama)


def periksa_dexdump(nama, jalur_dex, jumlah_kelas):
    hasil = jalankan([DEXDUMP, "-f", jalur_dex])
    if "class_defs_size     : %d" % jumlah_kelas \
            not in hasil.stdout:
        raise SystemExit("dexdump %s jumlah kelas beda" % nama)
    jalankan([DEXDUMP, "-d", jalur_dex])
    data = open(jalur_dex, "rb").read().lower()
    for kata in TERLARANG:
        if kata.encode() in data:
            raise SystemExit("kata terlarang %s di DEX %s" %
                             (kata, nama))
    print("LULUS dexdump %s sah, tanpa kata terlarang" % nama)


def jalankan_dex(folder_kelas, jalur_dex, folder,
                 kelas_awal):
    hasil = jalankan(
        ["java", "-cp", folder_kelas, "PenafsirDex",
         jalur_dex, PAKET] + kelas_awal, cwd=folder)
    nilai = None
    for baris in hasil.stderr.splitlines():
        if baris.startswith("HASIL_UTAMA "):
            nilai = float(baris.split()[1])
    return hasil.stdout, nilai


def bandingkan_keluaran(nama, diharapkan, diperoleh):
    if diharapkan != diperoleh:
        baris_a = diharapkan.splitlines()
        baris_b = diperoleh.splitlines()
        for i in range(max(len(baris_a), len(baris_b))):
            a = baris_a[i] if i < len(baris_a) else "<habis>"
            b = baris_b[i] if i < len(baris_b) else "<habis>"
            if a != b:
                raise SystemExit(
                    "keluaran %s beda baris %d:\n"
                    "pembanding: %s\nDEX:        %s" %
                    (nama, i + 1, a, b))
        raise SystemExit("keluaran %s beda" % nama)
    print("LULUS %s: %d baris keluaran identik" %
          (nama, len(diharapkan.splitlines())))


def main():
    folder = tempfile.mkdtemp(prefix="uji-dex-program-",
                              dir="/tmp")
    print("Folder bukti:", folder)
    toko_nbc = os.path.join(AKAR, "dist", "uji-toko.nbc")
    sidik_toko_awal = sidik(toko_nbc)

    vm_host = os.path.join(folder, "uji_host")
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-o", vm_host,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "uji_host.c"), "-lm"])
    kompiler_py = os.path.join(AKAR, "jalur-pertama",
                               "kompiler", "nusantara.py")
    sumber_backend = os.path.join(AKAR, "penyusun-dex",
                                  "dex-program.nus")
    backend_benih = os.path.join(folder, "backend-benih.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              sumber_backend, backend_benih])
    penyusun_nbc = os.path.join(folder, "penyusun.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "penyusun", "penyusun.nus"),
              penyusun_nbc])
    backend_nbc = os.path.join(folder, "backend.nbc")
    with open(os.path.join(folder, "penyusun-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write("%s\n%s\n%s\n" % (
            sumber_backend, backend_nbc,
            os.path.dirname(sumber_backend)))
    jalankan([vm_host, penyusun_nbc], cwd=folder)
    if sidik(backend_benih) != sidik(backend_nbc):
        raise SystemExit("bytecode backend benih dan "
                         "penyusun Nusantara beda")
    print("LULUS backend dikompilasi penyusun Nusantara "
          "identik byte demi byte (%d byte)" %
          os.path.getsize(backend_nbc))

    # Sumber baru hanya kebutuhan toko.
    total_baris = 0
    for folder_sumber in ("runtime-dex", "uji-dex-program"):
        for akar, _, berkas in os.walk(
                os.path.join(AKAR, folder_sumber)):
            for nama in berkas:
                if nama.endswith((".nus", ".py")):
                    isi = open(os.path.join(akar, nama),
                               encoding="utf-8").read()
                    total_baris += len(isi.splitlines())
                    for kata in TERLARANG:
                        if kata in isi.lower() and \
                                "TERLARANG" not in isi:
                            raise SystemExit(
                                "kata terlarang %s di %s" %
                                (kata, nama))
    for nama in ("dex-program-model.nus",
                 "dex-program-kode.nus",
                 "dex-program-ekspresi.nus",
                 "dex-program-intrinsik.nus",
                 "dex-program.nus"):
        isi = open(os.path.join(AKAR, "penyusun-dex", nama),
                   encoding="utf-8").read()
        total_baris += len(isi.splitlines())
        for kata in TERLARANG:
            if kata in isi.lower():
                raise SystemExit("kata terlarang %s di %s" %
                                 (kata, nama))
    print("LULUS sumber backend+runtime-dex %d baris, "
          "tanpa kata terlarang" % total_baris)

    pembangun = Pembangun(folder, vm_host, backend_nbc)
    unit_bantu = ("Bantu", os.path.join(
        AKAR, "runtime-dex", "runtime-dex.nus"), "-")

    # DEX runtime+mesin dengan jembatan tiruan bukti.
    unit_program = []
    for nama in ("byte.nus", "nilai.nus", "json.nus",
                 "bawaan.nus"):
        unit_program.append(("Program", os.path.join(
            AKAR, "runtime-nusantara", nama), "-"))
    unit_program.append(("Program", os.path.join(
        AKAR, "mesin-toko", "mesin.nus"), "-"))
    for nama in ("muat.nus", "vm.nus", "opcode.nus",
                 "opcode-lanjut.nus"):
        unit_program.append(("Program", os.path.join(
            AKAR, "runtime-nusantara", nama), "-"))
    unit_program.append(("Program", os.path.join(
        UJI, "sumber", "pintu-uji.nus"), "-"))
    dex_runtime, stat_runtime = pembangun.buat_dex(
        "runtime-mesin",
        [unit_bantu] + unit_program +
        [("Jembatan", os.path.join(
            AKAR, "uji-mesin", "jembatan-tiruan.nus"), "-")],
        MENTAH)
    periksa_dexdump("runtime-mesin", dex_runtime,
                    stat_runtime[1])

    # DEX toko sebagai bukti sumber.
    dex_toko, stat_toko = pembangun.buat_dex(
        "toko",
        [unit_bantu,
         ("Program", os.path.join(AKAR, "uji-toko.nus"),
          AKAR)],
        HOST_TOKO)
    periksa_dexdump("toko", dex_toko, stat_toko[1])

    folder_kelas = os.path.join(folder, "kelas-penafsir")
    os.makedirs(folder_kelas)
    jalankan(["javac", "-d", folder_kelas,
              os.path.join(UJI, "PenafsirDex.java")])
    uji_mesin = muat_modul(
        "bangun_uji_mesin",
        os.path.join(AKAR, "uji-mesin",
                     "bangun-uji-mesin.py"))

    # Pembanding tahap 2: runtime-mesin di VM C.
    runtime_mesin_nbc = os.path.join(folder,
                                     "runtime-mesin.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "runtime-nusantara",
                           "runtime-mesin.nus"),
              runtime_mesin_nbc])
    mesin_nbc = os.path.join(folder, "uji-mesin.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "uji-mesin", "sumber",
                           "uji-mesin.nus"), mesin_nbc])

    for nama, perintah, bytecode in (
            ("toko", uji_mesin.PERINTAH_TOKO, toko_nbc),
            ("mesin", ["panggil utama"], mesin_nbc)):
        folder_c = os.path.join(folder, "skenario-" + nama +
                                "-c")
        folder_dex = os.path.join(folder, "skenario-" + nama +
                                  "-dex")
        uji_mesin.siapkan_folder(folder_c, bytecode, perintah)
        uji_mesin.siapkan_folder(folder_dex, bytecode,
                                 perintah)
        keluar_c = jalankan([vm_host, runtime_mesin_nbc],
                            cwd=folder_c).stdout
        keluar_c = "\n".join(
            b for b in keluar_c.splitlines()
            if not b.startswith("RINGKASAN ")) + "\n"
        mulai = time.time()
        keluar_dex, _ = jalankan_dex(
            folder_kelas, dex_runtime, folder_dex,
            ["Bantu", "Jembatan", "Program"])
        print("penafsir DEX Java skenario %s %.1f detik" %
              (nama, time.time() - mulai))
        bandingkan_keluaran("skenario " + nama + " DEX lawan "
                            "tahap 2 VM C", keluar_c,
                            keluar_dex)
        for berkas in ("katalog-tersimpan.json",
                       "tanda-notifikasi.txt"):
            isi = []
            for f in (folder_c, folder_dex):
                jalur = os.path.join(f, berkas)
                isi.append(open(jalur, "rb").read()
                           if os.path.exists(jalur) else None)
            if isi[0] != isi[1]:
                raise SystemExit("berkas %s skenario %s beda"
                                 % (berkas, nama))
        print("LULUS berkas hasil skenario %s identik" % nama)

    # Semantik kecil: VM C lawan DEX.
    semantik_nbc = os.path.join(folder, "semantik.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(UJI, "sumber", "semantik.nus"),
              semantik_nbc])
    dex_semantik, stat_semantik = pembangun.buat_dex(
        "semantik",
        [unit_bantu,
         ("Program", os.path.join(UJI, "sumber",
                                  "semantik.nus"), "-")],
        [])
    periksa_dexdump("semantik", dex_semantik,
                    stat_semantik[1])
    folder_c = os.path.join(folder, "semantik-c")
    folder_dex = os.path.join(folder, "semantik-dex")
    os.makedirs(folder_c)
    os.makedirs(folder_dex)
    keluar_c = jalankan([vm_host, semantik_nbc],
                        cwd=folder_c).stdout
    keluar_c = "\n".join(
        b for b in keluar_c.splitlines()
        if not b.startswith("RINGKASAN ")) + "\n"
    keluar_dex, hasil_dex = jalankan_dex(
        folder_kelas, dex_semantik, folder_dex,
        ["Bantu", "Program"])
    bandingkan_keluaran("semantik DEX lawan VM C", keluar_c,
                        keluar_dex)
    if hasil_dex != 7.0:
        raise SystemExit("hasil utama semantik DEX bukan 7")

    # Intrinsik dex_* terhadap keluaran harapan.
    dex_intrinsik, stat_intrinsik = pembangun.buat_dex(
        "intrinsik",
        [unit_bantu,
         ("Program", os.path.join(UJI, "sumber",
                                  "intrinsik.nus"), "-")],
        [])
    periksa_dexdump("intrinsik", dex_intrinsik,
                    stat_intrinsik[1])
    folder_intrinsik = os.path.join(folder, "intrinsik-dex")
    os.makedirs(folder_intrinsik)
    keluar_intrinsik, _ = jalankan_dex(
        folder_kelas, dex_intrinsik, folder_intrinsik,
        ["Bantu", "Program"])
    harapan = (
        "halo42true1234567891.5\n"
        "22\n7\n123\n65\n300\n90\n3 98\n2\nbenar\n"
        "diubah\nbenar benar salah\ntetap benar\n3 30\n"
        "satu\nkosong\nbenar\n")
    bandingkan_keluaran("intrinsik dex_*", harapan,
                        keluar_intrinsik)

    # Penolakan subset di luar dukungan.
    pembangun.buat_dex_gagal(
        "kelas",
        "kelas Contoh {\n}\nfungsi utama() {\n"
        "    kembali 0\n}\n",
        "tidak didukung backend DEX")
    pembangun.buat_dex_gagal(
        "bersarang",
        "fungsi utama() {\n"
        "    isi f = fungsi(x) { kembali x }\n"
        "    kembali f(1)\n}\n",
        "tidak didukung backend DEX")
    pembangun.buat_dex_gagal(
        "anonim",
        "isi f = fungsi(x) { kembali x }\n"
        "fungsi utama() {\n    kembali 0\n}\n",
        "tidak didukung backend DEX")
    pembangun.buat_dex_gagal(
        "panggil-nilai",
        "fungsi utama() {\n    isi daftar = [1]\n"
        "    kembali daftar[0]()\n}\n",
        "tidak didukung backend DEX")
    pembangun.buat_dex_gagal(
        "tidak-dikenal",
        "fungsi utama() {\n"
        "    kembali fungsi_hantu(1)\n}\n",
        "tidak dikenal backend DEX")

    if sidik(toko_nbc) != sidik_toko_awal:
        raise SystemExit("bytecode toko berubah selama bukti")
    print("LULUS bytecode toko tidak berubah (%s)" %
          sidik_toko_awal[:16])
    print("SEMUA BUKTI BACKEND DEX PROGRAM LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
