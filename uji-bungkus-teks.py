#!/usr/bin/env python3
"""Bukti bungkus teks gambar PlaUjiToko: teks kuning
panjang di kepala layar tidak lagi keluar tepi kanan.

Program tamu Nusantara kecil memasukkan
jembatan-dex/bungkus.nus, dikompilasi kompiler jalur
pertama (jalur-pertama/kompiler/nusantara.py), lalu
dijalankan di VM C jalur pertama (runtime/vm.c +
runtime/uji_host.c). Program tamu menghitung maks_huruf
dengan rumus yang sama persis dengan mentah_gambar_teks
di jembatan-dex/layar.nus: lebar tersedia = lebar layar
dikurangi x dan tepi kanan 4 persen lebar layar,
maks_huruf = lantai(lebar tersedia / (6 * skala)),
skala = ukuran / 10 dijepit 1..64.

Diperiksa untuk tiap kasus: maks_huruf tamu sama dengan
hitungan Python, tiap baris lebar pikselnya
(panjang * 6 * skala) tidak melewati lebar tersedia,
dan semua kata utuh berurutan (kata yang lebih panjang
dari satu baris dipotong paksa tanpa huruf hilang;
tanda baris baru yang sudah ada dihormati). Baris hasil
render teks dicetak sebagai bukti.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

AKAR = os.path.dirname(os.path.abspath(__file__))

TEKS_TANGKAPAN = (
    "Unduhan gagal: sambungan putus di tengah unduhan; "
    "tekan lagi untuk melanjutkan. Tekan Coba lagi untuk "
    "melanjutkan.")
TEKS_PANJANG = (
    "PLA Store adalah toko aplikasi PLA yang berdiri "
    "sendiri tanpa bergantung pada toko lain, katalognya "
    "diambil dari rilis resmi dan pemasangannya tetap "
    "memakai persetujuan pengguna di layar sistem "
    "Android.")
TEKS_BARIS_BARU = (
    "Baris pertama yang cukup panjang untuk dibungkus ke "
    "baris berikutnya\n"
    "Baris kedua tetap mulai dari awal sesudah tanda "
    "baris baru\n"
    "\n"
    "Paragraf sesudah baris kosong tetap utuh kata demi "
    "kata.")
TEKS_KATA_PANJANG = (
    "Alamat https://github.com/anwarlutfi58-cmd/pla-uji/"
    "releases/download/uji-v0.8/PlaUjiToko-uji-v0.8.apk "
    "tidak boleh hilang walau lebih panjang dari satu "
    "baris layar.")
TEKS_PENDEK = "PlaUjiToko siap"

# (nama, lebar layar, x, ukuran, teks, jenis pemeriksaan)
# Kasus 1 adalah geometri persis pesan kuning kepala
# layar pada lebar 1080: x = tepi 4 persen lebar,
# ukuran = 3,8 persen lebar.
KASUS = [
    ("tangkapan layar 1080", 1080, 43.2, 41.04,
     TEKS_TANGKAPAN, "kata"),
    ("tangkapan layar 720", 720, 28.8, 41.04,
     TEKS_TANGKAPAN, "kata"),
    ("tangkapan layar 480", 480, 19.2, 32,
     TEKS_TANGKAPAN, "kata"),
    ("teks panjang 1080", 1080, 43.2, 41.04,
     TEKS_PANJANG, "kata"),
    ("teks panjang 1440", 1440, 40, 32,
     TEKS_PANJANG, "kata"),
    ("tanda baris baru 720", 720, 28.8, 41.04,
     TEKS_BARIS_BARU, "baris-baru"),
    ("kata lebih panjang dari baris 480", 480, 19.2, 32,
     TEKS_KATA_PANJANG, "potong-paksa"),
    ("teks pendek tetap satu baris", 1080, 43.2, 41.04,
     TEKS_PENDEK, "satu-baris"),
]


def jalankan(perintah, cwd=None):
    hasil = subprocess.run(perintah, cwd=cwd,
                           capture_output=True, text=True)
    if hasil.returncode != 0:
        raise SystemExit("perintah gagal: %s\n%s%s" % (
            perintah[0], hasil.stdout[-2000:],
            hasil.stderr[-1000:]))
    return hasil.stdout


def hitung(lebar, x, ukuran):
    """Rumus yang sama dengan mentah_gambar_teks."""
    skala = ukuran / 10
    if not skala >= 1:
        skala = 1
    if skala > 64:
        skala = 64
    tersedia = lebar - x - lebar * 0.04
    maks = math.floor(tersedia / (6 * skala))
    if not maks >= 1:
        maks = 1
    return skala, tersedia, maks


def sumber_tamu():
    bungkus = os.path.join(AKAR, "jembatan-dex",
                           "bungkus.nus")
    baris = [
        "// Program tamu uji bungkus teks; dibuat oleh",
        "// uji-bungkus-teks.py, jangan disunting tangan.",
        'masukkan "%s"' % bungkus,
        "",
        "fungsi uji_kasus(nomor, lebar_layar, x, ukuran,",
        "        teks_uji) {",
        "    isi skala = ukuran / 10",
        "    jika bukan (skala >= 1) { skala = 1 }",
        "    jika skala > 64 { skala = 64 }",
        "    isi lebar_tersedia = lebar_layar - x -",
        "        lebar_layar * 0.04",
        "    isi maks_huruf = lantai(lebar_tersedia /",
        "        (6 * skala))",
        "    jika bukan (maks_huruf >= 1) { maks_huruf = 1 }",
        '    cetak("KASUS", nomor, maks_huruf)',
        "    isi daftar = jb_baris_teks(teks_uji,",
        "        maks_huruf)",
        "    isi i = 0",
        "    selama i < panjang(daftar) {",
        '        cetak("BARIS|" + daftar[i] + "|")',
        "        i = i + 1",
        "    }",
        '    cetak("SELESAI-KASUS")',
        "    kembali kosong",
        "}",
        "",
        "fungsi utama() {",
    ]
    for nomor, kasus in enumerate(KASUS, 1):
        _, lebar, x, ukuran, teks, _ = kasus
        baris.append("    uji_kasus(%d, %r, %r, %r, %s)" % (
            nomor, lebar, x, ukuran,
            json.dumps(teks, ensure_ascii=False)))
    baris.append("    kembali 0")
    baris.append("}")
    return "\n".join(baris) + "\n"


def urai_keluaran(keluaran):
    hasil = {}
    nomor = None
    for baris in keluaran.splitlines():
        if baris.startswith("KASUS "):
            bagian = baris.split()
            nomor = int(float(bagian[1]))
            hasil[nomor] = {"maks": int(float(bagian[2])),
                            "baris": []}
        elif baris.startswith("BARIS|") and \
                baris.endswith("|") and nomor is not None:
            hasil[nomor]["baris"].append(baris[6:-1])
        elif baris == "SELESAI-KASUS":
            nomor = None
    return hasil


def periksa(nomor, kasus, tamu):
    nama, lebar, x, ukuran, teks, jenis = kasus
    skala, tersedia, maks = hitung(lebar, x, ukuran)
    if nomor not in tamu:
        raise SystemExit("kasus %d tidak ada di keluaran "
                         "tamu" % nomor)
    baris = tamu[nomor]["baris"]
    print("KASUS %d %s: lebar=%s x=%s ukuran=%s "
          "skala=%.3f tersedia=%.2f maks_huruf=%d" % (
              nomor, nama, lebar, x, ukuran, skala,
              tersedia, maks))
    for satu in baris:
        print("|%s|" % satu)
    if tamu[nomor]["maks"] != maks:
        raise SystemExit(
            "kasus %d maks_huruf tamu %d, hitungan %d" % (
                nomor, tamu[nomor]["maks"], maks))
    if not baris:
        raise SystemExit("kasus %d tidak menghasilkan "
                         "baris" % nomor)
    terpanjang = 0
    for satu in baris:
        if len(satu) > maks:
            raise SystemExit(
                "kasus %d baris %d huruf melewati maks %d: "
                "%r" % (nomor, len(satu), maks, satu))
        piksel = len(satu) * 6 * skala
        if piksel > tersedia + 1e-9:
            raise SystemExit(
                "kasus %d baris %.2f piksel melewati "
                "tersedia %.2f: %r" % (
                    nomor, piksel, tersedia, satu))
        terpanjang = max(terpanjang, len(satu))
    if jenis == "potong-paksa":
        if max(len(k) for k in teks.split()) <= maks:
            raise SystemExit(
                "kasus %d tidak punya kata lebih panjang "
                "dari maks, uji potong paksa tidak sah"
                % nomor)
        gabung = "".join(baris).replace(" ", "")
        if gabung != teks.replace(" ", ""):
            raise SystemExit(
                "kasus %d huruf hilang/berubah sesudah "
                "potong paksa" % nomor)
        if terpanjang != maks:
            raise SystemExit(
                "kasus %d potongan paksa tidak selebar "
                "maks" % nomor)
    else:
        if max(len(k) for k in teks.split()) > maks:
            raise SystemExit(
                "kasus %d punya kata lebih panjang dari "
                "maks, pemeriksaan kata utuh tidak sah"
                % nomor)
        if " ".join(baris).split() != teks.split():
            raise SystemExit(
                "kasus %d kata tidak utuh berurutan" % nomor)
    if jenis == "baris-baru":
        if "" not in baris:
            raise SystemExit(
                "kasus %d baris kosong hilang" % nomor)
        if not any(s.startswith("Baris kedua")
                   for s in baris):
            raise SystemExit(
                "kasus %d tanda baris baru kedua tidak "
                "dihormati" % nomor)
        if not any(s.startswith("Paragraf sesudah")
                   for s in baris):
            raise SystemExit(
                "kasus %d paragraf sesudah baris kosong "
                "tidak mulai baris baru" % nomor)
    if jenis == "satu-baris" and baris != [teks]:
        raise SystemExit(
            "kasus %d teks pendek berubah: %r" % (
                nomor, baris))
    print("LULUS kasus %d: %d baris, terpanjang %d huruf "
          "= %.2f piksel <= %.2f piksel tersedia, semua "
          "kata utuh berurutan" % (
              nomor, len(baris), terpanjang,
              terpanjang * 6 * skala, tersedia))


def main():
    folder = tempfile.mkdtemp(prefix="uji-bungkus-teks-",
                              dir="/tmp")
    print("Folder bukti:", folder)
    vm_host = os.path.join(folder, "uji_host")
    jalankan(["gcc", "-O2", "-o", vm_host,
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "vm.c"),
              os.path.join(AKAR, "jalur-pertama", "runtime",
                           "uji_host.c"), "-lm"])
    tamu_nus = os.path.join(folder, "tamu-bungkus.nus")
    with open(tamu_nus, "w", encoding="utf-8") as f:
        f.write(sumber_tamu())
    tamu_nbc = os.path.join(folder, "tamu-bungkus.nbc")
    jalankan([sys.executable,
              os.path.join(AKAR, "jalur-pertama",
                           "kompiler", "nusantara.py"),
              "compile", tamu_nus, tamu_nbc])
    keluaran = jalankan([vm_host, tamu_nbc], cwd=folder)
    tamu = urai_keluaran(keluaran)
    for nomor, kasus in enumerate(KASUS, 1):
        periksa(nomor, kasus, tamu)
    print("SEMUA BUKTI BUNGKUS TEKS LULUS (%d kasus)"
          % len(KASUS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
