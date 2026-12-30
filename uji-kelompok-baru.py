#!/usr/bin/env python3
"""Bukti: aplikasi baru berkategori baru muncul sesudah
Segarkan Katalog tanpa menutup toko; lima kelompok lama
tetap di depan, kelompok kosong tidak tampil, aplikasi
baru tampil di kelompoknya dengan Instal aplikasi.
Program toko sungguhan dijalankan di VM C desktop dengan
tuan rumah tiruan; katalog segar disiapkan berkas uji.
"""
import json
import os
import subprocess
import sys
import tempfile

AKAR = os.path.dirname(os.path.abspath(__file__))


def aplikasi(nama, paket, kategori):
    return {"nama": nama, "package": paket, "repo": "uji",
            "catatan": nama + " update kali ini: uji.",
            "ikon": "", "kategori": kategori,
            "deskripsi": "Deskripsi " + nama + ".",
            "varian": [{"abi": "universal", "label": "Universal",
                        "repo": "uji", "status": "terbit",
                        "ukuranByte": 1048576,
                        "url": "https://github.com/anwarlutfi58-cmd/uji/releases/download/v1/app.apk",
                        "versionCode": 100, "versionName": "1.0.0"}]}


def katalog(daftar, versi):
    return json.dumps({"versiKatalog": versi, "aplikasi": daftar})


LAMA = [aplikasi("PLA Store", "id.pla.store", "Alat Bantu"),
        aplikasi("PLA Game", "com.pla.game", "Game"),
        aplikasi("PLA Player", "com.pla.player", "Musik dan Audio"),
        aplikasi("TTS2", "com.pla.tts", "Aksesibilitas")]
BARU = LAMA + [aplikasi("PLA Lukis", "com.pla.lukis", "Kreativitas"),
               aplikasi("PLA Catur", "com.pla.catur", "Game")]

UJI_NUS = r'''
isi label_tercatat = []
isi katalog_segar = ""
fungsi folder_aplikasi() { kembali "." }
fungsi internet_ambil(url) { kembali katalog_segar }
fungsi toko_abi() { kembali "arm64-v8a" }
fungsi toko_versi_terpasang(paket) { kembali -1 }
fungsi toko_notifikasi_hapus() { kembali 0 }
fungsi toko_jadwal_periksa() { kembali 0 }
fungsi toko_notifikasi(judul, isi_notif) { kembali 0 }
fungsi layar_lebar() { kembali 1080 }
fungsi layar_tinggi() { kembali 2400 }
fungsi gambar_latar(r, g, b) { kembali kosong }
fungsi gambar_kotak_bulat(x, y, l, t, radius, r, g, b) {
    kembali kosong
}
fungsi gambar_teks(x, y, ukuran, teks_gambar, r, g, b) {
    kembali kosong
}
fungsi catat_tombol(x, y, l, t, label) {
    tambah(label_tercatat, label)
    kembali kosong
}
fungsi catat_status(teks_status) { kembali kosong }

masukkan "TOKO/keadaan.nus"
masukkan "TOKO/katalog.nus"
masukkan "TOKO/aplikasi.nus"
masukkan "TOKO/utama.nus"
masukkan "TOKO/segarkan.nus"
masukkan "TOKO/unduhan.nus"
masukkan "TOKO/teks.nus"
masukkan "TOKO/tombol.nus"
masukkan "TOKO/layar.nus"
masukkan "TOKO/sentuh.nus"

fungsi cetak_label(judul) {
    cetak(judul)
    untuk label dalam label_tercatat { cetak("LABEL", label) }
    label_tercatat = []
}

fungsi ketuk_label(cari) {
    untuk t dalam tombol {
        jika t[4] == cari {
            sentuh(t[0] + 10, t[1] + 10, 0)
            kembali benar
        }
    }
    kembali salah
}

fungsi utama_uji() {
    katalog_segar = baca_berkas("katalog-segar.json")
    pakai_katalog(baca_berkas("katalog-lama.json"))
    gambar()
    cetak_label("SEBELUM-SEGARKAN")
    ketuk_label("Segarkan Katalog")
    cetak("PESAN", pesan)
    gambar()
    cetak_label("SESUDAH-SEGARKAN")
    ketuk_label("Kreativitas")
    gambar()
    cetak_label("KELOMPOK-BARU")
    ketuk_label("PLA Lukis")
    gambar()
    cetak_label("RINCIAN-BARU")
}

utama_uji()
'''


def main():
    with tempfile.TemporaryDirectory(prefix="pla-kelompok-",
                                     dir="/tmp") as folder:
        vm = os.path.join(folder, "uji_host")
        subprocess.run(["gcc", "-O2", "-DLANGKAH_MAKS=4000000000L",
                        "-o", vm,
                        os.path.join(AKAR, "jalur-pertama", "runtime", "vm.c"),
                        os.path.join(AKAR, "jalur-pertama", "runtime", "uji_host.c"),
                        "-lm"], check=True, capture_output=True)
        sumber = os.path.join(folder, "uji.nus")
        with open(sumber, "w", encoding="utf-8") as f:
            f.write(UJI_NUS.replace("TOKO", os.path.join(AKAR, "toko")))
        for nama, isi in (("katalog-lama.json", katalog(LAMA, 65)),
                          ("katalog-segar.json", katalog(BARU, 66))):
            with open(os.path.join(folder, nama), "w",
                      encoding="utf-8") as f:
                f.write(isi)
        nbc = os.path.join(folder, "uji.nbc")
        subprocess.run([sys.executable,
                        os.path.join(AKAR, "jalur-pertama", "kompiler",
                                     "nusantara.py"),
                        "compile", sumber, nbc],
                       check=True, capture_output=True)
        hasil = subprocess.run([vm, nbc], cwd=folder,
                               capture_output=True, text=True)
        print(hasil.stdout)
        if hasil.returncode != 0:
            print(hasil.stderr[-800:])
            return 1
        keluar = hasil.stdout
        sebelum = keluar.split("SESUDAH-SEGARKAN")[0]
        sesudah = keluar.split("SESUDAH-SEGARKAN")[1]
        periksa = [
            ("Kreativitas" not in sebelum,
             "sebelum segarkan kategori baru belum tampil"),
            ("Islami" not in keluar,
             "kelompok kosong Islami tidak tampil"),
            ("LABEL Kreativitas, 1 aplikasi" in sesudah,
             "sesudah segarkan kelompok baru tampil"),
            ("LABEL Game, 2 aplikasi" in sesudah,
             "jumlah Game tersusun ulang jadi 2"),
            (sesudah.index("Alat Bantu") < sesudah.index("Game") <
             sesudah.index("Musik dan Audio") <
             sesudah.index("Aksesibilitas") <
             sesudah.index("Kreativitas"),
             "lima lama di depan, baru sesudahnya"),
            ("Katalog terbaru terambil dan tersimpan. Ada 6 aplikasi"
             in keluar, "pesan segarkan kalimat utuh"),
            ("LABEL PLA Lukis, M Lutfi Anwar, belum terpasang"
             in keluar, "aplikasi baru tampil di kelompoknya"),
            ("LABEL Instal aplikasi PLA Lukis" in keluar,
             "tombol Instal aplikasi untuk aplikasi baru"),
        ]
        gagal = 0
        for lulus, keterangan in periksa:
            print(("LULUS " if lulus else "GAGAL ") + keterangan)
            if not lulus:
                gagal += 1
        return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
