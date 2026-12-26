#!/usr/bin/env python3
"""Bukti tahap 3 (bagian penyusun DEX) runtime Nusantara:
penyusun DEX ditulis Bahasa Nusantara sendiri
(penyusun-dex/) menggantikan pembuat DEX Python
(jalur-pertama/alat/buat_dex.py) untuk mode toko.

Bukti: penyusun-dex dikompilasi penyusun Nusantara dan
dibandingkan byte demi byte dengan benih Python; DEX
keluarannya untuk id.pla.ujitoko identik byte demi byte
dengan buat_dex.py --toko dan dengan classes.dex di APK
uji-v0.6 (dist/classes-ujitoko.dex); paket lain juga
identik; kepala DEX diperiksa parser sendiri (magic,
SHA-1, Adler32, tabel terurut, 6 kelas toko, metode
native, tanpa kata terlarang). APK menu 7 tetap uji-v0.6;
APK tanpa pustaka C adalah bagian tahap 3 berikutnya dan
belum diterbitkan.
"""
import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import zlib

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def jalankan(perintah, cwd=None, boleh_gagal=False):
    hasil = subprocess.run(perintah, cwd=cwd,
                           capture_output=True, text=True)
    if hasil.returncode != 0 and not boleh_gagal:
        raise SystemExit("perintah gagal: %s\n%s%s" % (
            perintah[0], hasil.stdout[-2000:],
            hasil.stderr[-1000:]))
    return hasil


def sidik(jalur):
    with open(jalur, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def periksa_dex(data, paket):
    if data[:8] != b"dex\n035\x00":
        raise SystemExit("magic DEX salah")
    checksum, = struct.unpack_from("<I", data, 8)
    if checksum != zlib.adler32(data[12:]) & 0xFFFFFFFF:
        raise SystemExit("checksum Adler32 DEX salah")
    if data[12:32] != hashlib.sha1(data[32:]).digest():
        raise SystemExit("signature SHA-1 DEX salah")
    ukuran, kepala = struct.unpack_from("<II", data, 32)
    if ukuran != len(data) or kepala != 112:
        raise SystemExit("ukuran/kepala DEX salah")
    jumlah = {}
    offset = {}
    for nama, posisi in (("teks", 56), ("jenis", 64),
                         ("proto", 72), ("field", 80),
                         ("metode", 88), ("kelas", 96)):
        jumlah[nama], offset[nama] = struct.unpack_from(
            "<II", data, posisi)
    # Kolam string terurut dan terbaca.
    teks = []
    for i in range(jumlah["teks"]):
        off, = struct.unpack_from(
            "<I", data, offset["teks"] + 4 * i)
        akhir = data.index(b"\x00", off)
        # Lewati ULEB128 panjang UTF-16 di awal string_data.
        j = off
        while data[j] & 0x80:
            j += 1
        teks.append(data[j + 1:akhir].decode("utf-8"))
    if teks != sorted(teks):
        raise SystemExit("kolam string DEX tidak terurut")
    jalur = "L" + paket.replace(".", "/") + "/"
    for nama in ("MainActivity;", "PenerimaAksi;",
                 "PendengarSentuh;", "PendengarPermukaan;",
                 "PendengarKlik;", "PendengarSinkron;"):
        if jalur + nama not in teks:
            raise SystemExit("kelas toko hilang: " + nama)
    if jumlah["kelas"] != 6:
        raise SystemExit("jumlah kelas bukan 6: %d" %
                         jumlah["kelas"])
    for kata in ("kamera", "camera", "mikrofon", "sensor",
                 "bluetooth", "equalizer", "rekam", "lokasi",
                 "kontak", "sms", "sqlite", "shell"):
        if kata.encode() in data.lower():
            raise SystemExit("kata terlarang di DEX: " + kata)
    return jumlah


def main():
    folder = tempfile.mkdtemp(prefix="uji-dex-", dir="/tmp")
    print("Folder bukti:", folder)
    vm_host = os.path.join(folder, "uji_host")
    jalankan(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
              "-o", vm_host,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "uji_host.c"), "-lm"])
    kompiler_py = os.path.join(AKAR, "jalur-pertama",
                               "kompiler", "nusantara.py")
    sumber_dex = os.path.join(AKAR, "penyusun-dex",
                              "penyusun-dex.nus")
    benih = os.path.join(folder, "penyusun-dex-benih.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              sumber_dex, benih])
    penyusun_nbc = os.path.join(folder, "penyusun.nbc")
    jalankan([sys.executable, kompiler_py, "compile",
              os.path.join(AKAR, "penyusun", "penyusun.nus"),
              penyusun_nbc])
    dex_nbc = os.path.join(folder, "penyusun-dex.nbc")
    with open(os.path.join(folder, "penyusun-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write("%s\n%s\n%s\n" % (
            sumber_dex, dex_nbc, os.path.dirname(sumber_dex)))
    print(jalankan([vm_host, penyusun_nbc], cwd=folder)
          .stdout.strip().splitlines()[0])
    if sidik(benih) != sidik(dex_nbc):
        raise SystemExit("bytecode penyusun-dex benih dan "
                         "penyusun Nusantara beda")
    print("LULUS penyusun-dex dikompilasi penyusun Nusantara "
          "identik byte demi byte (%d byte)" %
          os.path.getsize(dex_nbc))

    def buat_dex_nusantara(paket, nama_keluar):
        keluar = os.path.join(folder, nama_keluar)
        with open(os.path.join(folder, "dex-masuk.txt"),
                  "w", encoding="utf-8") as f:
            f.write("%s\n%s\ntoko\n" % (paket, keluar))
        hasil = jalankan([vm_host, dex_nbc], cwd=folder)
        print(hasil.stdout.strip().splitlines()[0])
        return keluar

    def buat_dex_lama(paket, nama_keluar):
        keluar = os.path.join(folder, nama_keluar)
        jalankan([sys.executable,
                  os.path.join(AKAR, "jalur-pertama", "alat",
                               "buat_dex.py"),
                  "--package", paket, "--toko",
                  "--out", keluar])
        return keluar

    for paket in ("id.pla.ujitoko", "id.pla.contoh"):
        baru = buat_dex_nusantara(paket, "baru.dex")
        lama = buat_dex_lama(paket, "lama.dex")
        if sidik(baru) != sidik(lama):
            raise SystemExit(
                "DEX Nusantara dan DEX lama beda untuk " +
                paket)
        with open(baru, "rb") as f:
            jumlah = periksa_dex(f.read(), paket)
        print("LULUS DEX %s identik byte demi byte dengan "
              "pembuat lama (%d byte, %d teks, %d jenis, "
              "%d proto, %d metode, %d kelas)" % (
                  paket, os.path.getsize(baru), jumlah["teks"],
                  jumlah["jenis"], jumlah["proto"],
                  jumlah["metode"], jumlah["kelas"]))

    # DEX yang sama dengan yang terpasang di APK uji-v0.6.
    terpasang = os.path.join(AKAR, "dist",
                             "classes-ujitoko.dex")
    baru = buat_dex_nusantara("id.pla.ujitoko", "baru.dex")
    if sidik(baru) != sidik(terpasang):
        raise SystemExit("DEX Nusantara beda dari DEX "
                         "uji-v0.6 terpasang")
    print("LULUS DEX identik dengan classes.dex uji-v0.6 "
          "terpasang")

    # Isi penyusun-dex hanya kebutuhan toko.
    terlarang = ("kamera", "mikrofon", "sensor", "bluetooth",
                 "equalizer", "rekam", "lokasi", "kontak",
                 "sms", "sqlite", "shell")
    folder_dex = os.path.join(AKAR, "penyusun-dex")
    total_baris = 0
    for nama in sorted(os.listdir(folder_dex)):
        isi = open(os.path.join(folder_dex, nama),
                   encoding="utf-8").read()
        total_baris += len(isi.splitlines())
        for kata in terlarang:
            if kata in isi.lower():
                raise SystemExit("kata terlarang %s di %s" %
                                 (kata, nama))
    print("LULUS isi penyusun-dex hanya kebutuhan toko "
          "(%d baris, tanpa kata terlarang)" % total_baris)

    # Encoding instruksi lanjutan tiap format, dibandingkan
    # dengan hitungan unit 16 bit terpisah di harness ini.
    sumber_uji = os.path.join(AKAR, "uji-dex", "sumber",
                              "uji-dex.nus")
    uji_nbc = os.path.join(folder, "uji-dex.nbc")
    with open(os.path.join(folder, "penyusun-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write("%s\n%s\n%s\n" % (
            sumber_uji, uji_nbc, os.path.dirname(sumber_uji)))
    jalankan([vm_host, penyusun_nbc], cwd=folder)
    keluar = jalankan([vm_host, uji_nbc], cwd=folder).stdout
    baris_unit = [b for b in keluar.splitlines()
                  if b.startswith("UNIT ")][0]
    unit = [int(x) for x in baris_unit[5:].split(",")]
    with open(os.path.join(folder, "dex-uji-keluar.dex"),
              "rb") as f:
        data_uji = f.read()
    if data_uji[12:32] != hashlib.sha1(data_uji[32:]).digest():
        raise SystemExit("DEX uji encoding SHA-1 salah")
    # Indeks tabel dari DEX uji sendiri.
    jml_teks, off_teks = struct.unpack_from(
        "<II", data_uji, 56)
    jml_jenis, off_jenis = struct.unpack_from(
        "<II", data_uji, 64)
    jml_field, off_field = struct.unpack_from(
        "<II", data_uji, 80)
    jml_metode, off_metode = struct.unpack_from(
        "<II", data_uji, 88)
    teks_uji = []
    for i in range(jml_teks):
        off, = struct.unpack_from("<I", data_uji,
                                  off_teks + 4 * i)
        j = off
        while data_uji[j] & 0x80:
            j += 1
        akhir = data_uji.index(b"\x00", off)
        teks_uji.append(data_uji[j + 1:akhir].decode())
    jenis_uji = []
    for i in range(jml_jenis):
        idx, = struct.unpack_from("<I", data_uji,
                                  off_jenis + 4 * i)
        jenis_uji.append(teks_uji[idx])
    idx_string = jenis_uji.index("Ljava/lang/String;")
    idx_larik_i = jenis_uji.index("[I")
    idx_field = {}
    for i in range(jml_field):
        kls, jns, nama = struct.unpack_from(
            "<HHI", data_uji, off_field + 8 * i)
        idx_field[(jenis_uji[kls], teks_uji[nama],
                   jenis_uji[jns])] = i
    idx_max = None
    for i in range(jml_metode):
        kls, proto, nama = struct.unpack_from(
            "<HHI", data_uji, off_metode + 8 * i)
        if jenis_uji[kls] == "Ljava/lang/Math;" and \
                teks_uji[nama] == "max":
            idx_max = i
    f_nilai = idx_field[("Luji/Uji;", "nilai", "I")]
    f_nama = idx_field[("Luji/Uji;", "nama",
                        "Ljava/lang/String;")]
    ukuran = [1, 1, 2, 3, 3, 5, 2, 2, 2, 1, 2, 2, 3, 3, 2,
              2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 2, 2, 2, 3,
              1, 1, 1, 2, 2, 1, 2, 3]
    posisi = []
    letak = 0
    for u in ukuran:
        posisi.append(letak)
        letak += u
    label = letak
    harap = [
        0x01 | 1 << 8 | 2 << 12,
        0x07 | 3 << 8 | 4 << 12,
        0x13 | 5 << 8, (-1234) % 65536,
        0x14 | 6 << 8, 305419896 % 65536,
        305419896 >> 16,
        0x17 | 7 << 8, (-2) % 65536, 0xFFFF,
        0x18 | 8 << 8, 305419896 % 65536, 305419896 >> 16,
        2271560481 % 65536, 2271560481 >> 16,
        0x1C | 1 << 8, idx_string,
        0x1F | 1 << 8, idx_string,
        0x20 | 2 << 8 | 1 << 12, idx_string,
        0x21 | 2 << 8 | 3 << 12,
        0x22 | 1 << 8, idx_string,
        0x23 | 3 << 8 | 2 << 12, idx_larik_i,
        0x24 | 0 << 8 | 3 << 12, idx_larik_i,
        1 | 2 << 4 | 3 << 8,
        0x25 | 3 << 8, idx_larik_i, 4,
        0x46 | 1 << 8, 3 | 2 << 8,
        0x4D | 1 << 8, 3 | 2 << 8,
        0x54 | 1 << 8 | 0 << 12, f_nama,
        0x59 | 2 << 8 | 0 << 12, f_nilai,
        0x60 | 2 << 8, f_nilai,
        0x69 | 1 << 8, f_nama,
        0x90 | 1 << 8, 2 | 3 << 8,
        0x9D | 4 << 8, 5 | 6 << 8,
        0xAB | 7 << 8, 8 | 9 << 8,
        0x31 | 1 << 8, 4 | 6 << 8,
        0x81 | 4 << 8 | 1 << 12,
        0x84 | 1 << 8 | 4 << 12,
        0xD0 | 1 << 8 | 2 << 12, (-100) % 65536,
        0xD8 | 1 << 8, 2 | (-5 % 256) << 8,
        0xE0 | 1 << 8, 2 | 3 << 8,
        0x77 | 2 << 8, idx_max, 10,
        0x27 | 1 << 8,
        0x1D | 1 << 8,
        0x1E | 1 << 8,
        0x32 | 1 << 8 | 2 << 12,
        (label - posisi[33]) % 65536,
        0x3A | 1 << 8, (label - posisi[34]) % 65536,
        0x28 | ((label - posisi[35]) % 256) << 8,
        0x29, (label - posisi[36]) % 65536,
        0x2A, (label - posisi[37]) % 65536, 0,
        0x0E,
    ]
    if unit != harap:
        for i in range(max(len(unit), len(harap))):
            a = unit[i] if i < len(unit) else None
            b = harap[i] if i < len(harap) else None
            if a != b:
                raise SystemExit(
                    "unit encoding beda di %d: %s != %s" %
                    (i, a, b))
    print("LULUS encoding instruksi lanjutan %d unit "
          "sesuai hitungan terpisah" % len(unit))

    # Mode tidak dikenal ditolak jelas, bukan DEX setengah.
    with open(os.path.join(folder, "dex-masuk.txt"),
              "w", encoding="utf-8") as f:
        f.write("id.pla.ujitoko\n%s\naneh\n" %
                os.path.join(folder, "aneh.dex"))
    hasil = jalankan([vm_host, dex_nbc], cwd=folder,
                     boleh_gagal=True)
    if hasil.returncode == 0 or \
            "mode penyusun DEX belum dikenal" not in \
            hasil.stdout:
        raise SystemExit("mode aneh tidak ditolak jelas")
    print("LULUS mode tidak dikenal ditolak jelas")
    print("SEMUA BUKTI PENYUSUN DEX LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
