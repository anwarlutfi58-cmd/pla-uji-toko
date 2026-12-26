/* Harness pembanding mesin C untuk bukti tahap 2.
 * Keputusan mesin di berkas ini disalin dari jalur_toko.h
 * (teks status, urutan penolakan, keadaan unduhan, tanda
 * notifikasi, jadwal, intent) dan jembatan mentah tiruannya
 * sama persis dengan uji-mesin/jembatan-tiruan.nus: setiap
 * panggilan dicatat "JEMBATAN nama arg...", jawaban tetap
 * menurut penanda. Pintu host mencatat "HOST nama arg..."
 * sama seperti mesin-toko/pintu.nus. Hanya alat bukti di
 * komputer, tidak masuk APK. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../jalur-pertama/runtime/vm.h"

static const char *SIDIK_RESMI =
    "3C:F4:FF:F1:73:AF:5E:17:D9:F3:18:F3:B8:71:E0:56:"
    "22:7B:A1:CA:BA:54:3F:EF:25:E7:A3:51:E1:13:C2:8F";

/* ---------- jembatan mentah tiruan ---------- */
static long long mock_waktu = 1000000;
static char mock_url[2048] = "";
static int mock_potong = 0;
static int mock_sesi_baru = 0;
static int mock_sesi_putus = 0;
static char mock_url_putus[2048] = "";
static struct { char jalur[256]; long long ukuran; }
    mock_ukuran[64] = {{"sebagian.apk", 5242880},
                       {"penuh.apk", 10485760}};
static int mock_jumlah_ukuran = 2;

static long long *mock_ukuran_cari(const char *jalur,
                                   int buat) {
    int i;
    for (i = 0; i < mock_jumlah_ukuran; i++)
        if (strcmp(mock_ukuran[i].jalur, jalur) == 0)
            return &mock_ukuran[i].ukuran;
    if (!buat || mock_jumlah_ukuran >= 64) return NULL;
    snprintf(mock_ukuran[mock_jumlah_ukuran].jalur, 256,
             "%s", jalur);
    mock_ukuran[mock_jumlah_ukuran].ukuran = 0;
    return &mock_ukuran[mock_jumlah_ukuran++].ukuran;
}

static double mentah_layar_lebar(void) {
    printf("JEMBATAN mentah_layar_lebar\n"); return 1080;
}
static double mentah_layar_tinggi(void) {
    printf("JEMBATAN mentah_layar_tinggi\n"); return 2400;
}
static void mentah_gambar_latar(double r, double g, double b) {
    printf("JEMBATAN mentah_gambar_latar %g %g %g\n", r, g, b);
}
static void mentah_gambar_kotak(double x, double y, double l,
                                double t, double r, double g,
                                double b) {
    printf("JEMBATAN mentah_gambar_kotak %g %g %g %g %g %g %g\n",
           x, y, l, t, r, g, b);
}
static void mentah_gambar_kotak_bulat(double x, double y,
                                      double l, double t,
                                      double radius, double r,
                                      double g, double b) {
    printf("JEMBATAN mentah_gambar_kotak_bulat "
           "%g %g %g %g %g %g %g %g\n",
           x, y, l, t, radius, r, g, b);
}
static void mentah_gambar_teks(double x, double y, double u,
                               const char *teks, double r,
                               double g, double b) {
    printf("JEMBATAN mentah_gambar_teks %g %g %g %s %g %g %g\n",
           x, y, u, teks, r, g, b);
}
static void mentah_catat_tombol(double x, double y, double l,
                                double t, const char *label) {
    printf("JEMBATAN mentah_catat_tombol %g %g %g %g %s\n",
           x, y, l, t, label);
}
static void mentah_catat_status(const char *teks) {
    printf("JEMBATAN mentah_catat_status %s\n", teks);
}
static const char *mentah_folder_aplikasi(void) {
    printf("JEMBATAN mentah_folder_aplikasi\n"); return ".";
}
static const char *mentah_abi(void) {
    printf("JEMBATAN mentah_abi\n"); return "arm64-v8a";
}
static long long mentah_sdk(void) {
    printf("JEMBATAN mentah_sdk\n"); return 34;
}
static long long mentah_versi_terpasang(const char *paket) {
    printf("JEMBATAN mentah_versi_terpasang %s\n", paket);
    if (strcmp(paket, "id.pla.manager") == 0) return 100;
    if (strcmp(paket, "id.pla.game") == 0) return 200;
    if (strcmp(paket, "id.pla.store") == 0) return 300;
    return -1;
}
static const char *mentah_nama_versi(const char *paket) {
    printf("JEMBATAN mentah_nama_versi %s\n", paket);
    if (strcmp(paket, "id.pla.manager") == 0) return "1.4.674";
    if (strcmp(paket, "id.pla.game") == 0) return "1.0.14";
    if (strcmp(paket, "id.pla.store") == 0) return "1.0.77";
    return "";
}
static long long mentah_buka(const char *paket) {
    printf("JEMBATAN mentah_buka %s\n", paket);
    return strcmp(paket, "id.pla.manager") == 0 ||
           strcmp(paket, "id.pla.game") == 0 ||
           strcmp(paket, "id.pla.store") == 0;
}
static const char *mentah_lepas(const char *paket,
                                const char *nama) {
    printf("JEMBATAN mentah_lepas %s %s\n", paket, nama);
    if (strstr(paket, "pending-gagal"))
        return "status=gagal;sebab=PendingIntent gagal dibuat";
    if (strstr(paket, "pemasang-tidak-ada"))
        return "status=gagal;sebab=PackageInstaller tidak ada";
    return "status=ok";
}
static char info_buf[512];
static const char *mentah_info_apk(const char *jalur) {
    printf("JEMBATAN mentah_info_apk %s\n", jalur);
    if (strstr(jalur, "pm-tidak-ada")) return "galat=pm";
    if (strstr(jalur, "rusak")) return "galat=rusak";
    if (strstr(jalur, "paket-beda"))
        snprintf(info_buf, sizeof(info_buf),
                 "paket=id.pla.lain;versi=151;sidik=%s",
                 SIDIK_RESMI);
    else if (strstr(jalur, "versi-rendah"))
        snprintf(info_buf, sizeof(info_buf),
                 "paket=id.pla.manager;versi=100;sidik=%s",
                 SIDIK_RESMI);
    else if (strstr(jalur, "versi-lama"))
        snprintf(info_buf, sizeof(info_buf),
                 "paket=id.pla.manager;versi=99;sidik=%s",
                 SIDIK_RESMI);
    else if (strstr(jalur, "sidik-campuran"))
        snprintf(info_buf, sizeof(info_buf),
                 "paket=id.pla.manager;versi=151;sidik=%s,AA:BB",
                 SIDIK_RESMI);
    else if (strstr(jalur, "sidik-beda"))
        return "paket=id.pla.manager;versi=151;sidik=AA:BB";
    else if (strstr(jalur, "sidik-tidak-terbaca"))
        return "paket=id.pla.manager;versi=151;"
               "sidik=@tidak_terbaca";
    else if (strstr(jalur, "tanpa-sidik"))
        return "paket=id.pla.manager;versi=151;sidik=";
    else
        snprintf(info_buf, sizeof(info_buf),
                 "paket=id.pla.manager;versi=151;sidik=%s",
                 SIDIK_RESMI);
    return info_buf;
}
static const char *mentah_pasang_sesi(const char *jalur,
                                      const char *paket,
                                      const char *nama,
                                      long long aksi,
                                      long long sumber) {
    printf("JEMBATAN mentah_pasang_sesi %s %s %s %lld %lld\n",
           jalur, paket, nama, aksi, sumber);
    if (strstr(jalur, "sesi-gagal"))
        return "status=gagal;sebab=sesi pemasangan gagal dibuat";
    if (strstr(jalur, "salin-gagal"))
        return "status=gagal;sebab=berkas tidak tersalin ke sesi";
    if (strstr(jalur, "pemasang-tidak-ada"))
        return "status=gagal;sebab=PackageInstaller tidak ada";
    return "status=ok";
}
static char internet_buf[65536];
static const char *mentah_internet_ambil(const char *url) {
    FILE *f;
    size_t n = 0;
    printf("JEMBATAN mentah_internet_ambil %s\n", url);
    f = fopen("katalog-jaringan.json", "rb");
    if (f) {
        n = fread(internet_buf, 1, sizeof(internet_buf) - 1, f);
        fclose(f);
    }
    internet_buf[n] = 0;
    return internet_buf;
}
static long long mentah_ukuran_berkas(const char *jalur) {
    long long *u;
    printf("JEMBATAN mentah_ukuran_berkas %s\n", jalur);
    u = mock_ukuran_cari(jalur, 0);
    return u ? *u : -1;
}
static long long mentah_sekarang_ms(void) {
    long long hasil;
    printf("JEMBATAN mentah_sekarang_ms\n");
    hasil = mock_waktu;
    mock_waktu += 5000;
    return hasil;
}
static const char *mentah_unduh_buka(const char *url,
                                     const char *rentang,
                                     long long batas_sambung,
                                     long long batas_baca) {
    printf("JEMBATAN mentah_unduh_buka %s %s %lld %lld\n",
           url, rentang, batas_sambung, batas_baca);
    snprintf(mock_url, sizeof(mock_url), "%s", url);
    mock_potong = 0;
    mock_sesi_baru = 1;
    if (strstr(url, "tidak-ada.apk"))
        return "kode=404;total_sisa=-1";
    if (strstr(url, "putus")) {
        static char hasil_putus[96];
        if (strcmp(url, mock_url_putus) != 0) {
            snprintf(mock_url_putus, sizeof(mock_url_putus),
                     "%s", url);
            mock_sesi_putus = 0;
        }
        mock_sesi_putus++;
        if (strstr(url, "putus-buka-gagal.apk") &&
            mock_sesi_putus == 1)
            return "kode=0;total_sisa=-1";
        if (rentang[0]) {
            long long sudah = strtoll(rentang + 6, NULL, 10);
            snprintf(hasil_putus, sizeof(hasil_putus),
                     "kode=206;total_sisa=%lld",
                     10485760LL - sudah);
            return hasil_putus;
        }
        return "kode=200;total_sisa=10485760";
    }
    if (strstr(url, "lanjut.apk") && rentang[0])
        return "kode=206;total_sisa=5242880";
    if (strstr(url, "kosong.apk"))
        return "kode=200;total_sisa=-1";
    return "kode=200;total_sisa=10485760";
}
static long long mentah_unduh_potongan(const char *jalur,
                                       long long tambah) {
    long long n = -1;
    printf("JEMBATAN mentah_unduh_potongan %s %lld\n",
           jalur, tambah);
    mock_waktu += 5000;
    if (strstr(mock_url, "putus-terus.apk")) {
        n = -2;
    } else if (strstr(mock_url, "putus-buka-gagal.apk")) {
        if (mock_potong == 0) n = 5242880;
        if (mock_potong == 1) n = 5242880;
        if (mock_potong == 2) n = -1;
    } else if (strstr(mock_url, "putus-ulang.apk")) {
        if (mock_sesi_putus <= 2) {
            if (mock_potong == 0) n = 2621440;
            if (mock_potong == 1) n = -2;
        } else {
            if (mock_potong == 0) n = 5242880;
            if (mock_potong == 1) n = -1;
        }
    } else if (strstr(mock_url, "putus")) {
        if (mock_sesi_putus <= 1) {
            if (mock_potong == 0) n = 2621440;
            if (mock_potong == 1) n = -2;
        } else {
            if (mock_potong == 0) n = 5242880;
            if (mock_potong == 1) n = 2621440;
            if (mock_potong == 2) n = -1;
        }
    } else if (strstr(mock_url, "kosong.apk")) {
        n = -1;
    } else if (strstr(mock_url, "lanjut.apk") &&
               mock_potong == 0) {
        n = 5242880;
    } else if (mock_potong == 0 || mock_potong == 1) {
        n = 5242880;
    }
    mock_potong++;
    if (mock_sesi_baru) {
        if (tambah == 0) {
            long long *u = mock_ukuran_cari(jalur, 1);
            if (u) *u = 0;
        }
        mock_sesi_baru = 0;
    }
    if (n > 0) {
        long long *u = mock_ukuran_cari(jalur, 1);
        if (u) *u += n;
    }
    return n;
}
static void mentah_unduh_tutup(void) {
    printf("JEMBATAN mentah_unduh_tutup\n");
}
static long long mentah_notifikasi(long long id,
                                   const char *kanal,
                                   const char *nama_kanal,
                                   long long penting,
                                   const char *judul,
                                   const char *isi,
                                   long long batas_ms) {
    printf("JEMBATAN mentah_notifikasi %lld %s %s %lld %s %s "
           "%lld\n", id, kanal, nama_kanal, penting, judul, isi,
           batas_ms);
    return strstr(judul, "gagal") ? 0 : 1;
}
static long long mentah_notifikasi_hapus(long long id) {
    printf("JEMBATAN mentah_notifikasi_hapus %lld\n", id);
    return 1;
}
static long long mentah_jadwal_alarm(long long kode,
                                     long long mulai,
                                     long long jeda) {
    printf("JEMBATAN mentah_jadwal_alarm %lld %lld %lld\n",
           kode, mulai, jeda);
    return 1;
}
static void mentah_umumkan(const char *teks) {
    printf("JEMBATAN mentah_umumkan %s\n", teks);
}
static void mentah_gambar_ulang(void) {
    printf("JEMBATAN mentah_gambar_ulang\n");
}
static void mentah_sinkron(void) {
    printf("JEMBATAN mentah_sinkron\n");
}
static void mentah_buka_konfirmasi(void) {
    printf("JEMBATAN mentah_buka_konfirmasi\n");
}

/* ---------- keputusan mesin, sama seperti mesin-toko ---------- */
static char mesin_status_teks[512] = "";
static void mesin_atur_status(const char *teks) {
    snprintf(mesin_status_teks, sizeof(mesin_status_teks),
             "%s", teks);
}
static void mesin_umumkan_nanti(const char *teks) {
    mentah_umumkan(teks);
}
static void mesin_bersih(char *tujuan, int ukuran,
                         const char *sumber) {
    int i = 0;
    for (; sumber[i] && i < ukuran - 1; i++) {
        char c = sumber[i];
        if (c == ';' || c == '=' || c == '\n' || c == '\r' ||
            c == '\t')
            c = ' ';
        tujuan[i] = c;
    }
    tujuan[i] = 0;
}
static char gagal_buf[512];
static const char *mesin_status_gagal(const char *sebab) {
    char bersih[256];
    mesin_bersih(bersih, sizeof(bersih), sebab);
    snprintf(gagal_buf, sizeof(gagal_buf),
             "status=gagal;sebab=%s",
             bersih[0] ? bersih : "tidak diketahui");
    return gagal_buf;
}
static void mesin_nilai_status(const char *teks,
                               const char *kunci, char *buf,
                               int ukuran) {
    char pola[64];
    const char *p;
    buf[0] = 0;
    snprintf(pola, sizeof(pola), "%s=", kunci);
    p = teks;
    while (p && *p) {
        if (strncmp(p, pola, strlen(pola)) == 0) {
            const char *awal = p + strlen(pola);
            const char *akhir = strchr(awal, ';');
            int n = akhir ? (int)(akhir - awal)
                          : (int)strlen(awal);
            if (n >= ukuran) n = ukuran - 1;
            memcpy(buf, awal, n);
            buf[n] = 0;
            return;
        }
        p = strchr(p, ';');
        if (p) p++;
    }
}
static const char *nama_tampil(const char *nama,
                               const char *paket) {
    return nama[0] ? nama : paket;
}
static const char *mesin_tombol_utama(long long terpasang,
                                      long long katalog) {
    if (terpasang < 0) return "Instal aplikasi";
    if (katalog > terpasang) return "Perbarui aplikasi";
    return "Buka";
}
static long long mesin_versi_terpasang(const char *paket) {
    if (!paket[0]) return -1;
    return mentah_versi_terpasang(paket);
}
static const char *mesin_nama_versi(const char *paket) {
    if (!paket[0]) return "";
    return mentah_nama_versi(paket);
}
static long long mesin_buka(const char *paket) {
    if (!paket[0]) return 0;
    return mentah_buka(paket);
}
static char hasil_buf[1024];
static const char *mesin_lepas(const char *paket,
                               const char *nama) {
    const char *hasil;
    char sebab[256], pesan[384];
    if (!paket[0]) return mesin_status_gagal("paket kosong");
    hasil = mentah_lepas(paket, nama);
    if (strstr(hasil, "status=gagal")) {
        mesin_nilai_status(hasil, "sebab", sebab, sizeof(sebab));
        return mesin_status_gagal(sebab);
    }
    snprintf(pesan, sizeof(pesan),
             "Menghapus %s: menunggu persetujuan di layar sistem",
             nama_tampil(nama, paket));
    mesin_atur_status(pesan);
    return "status=ok;keadaan=menunggu_sistem";
}
static long long mesin_periksa_apk(const char *jalur,
                                   const char *paket,
                                   long long versi_min,
                                   char *sebab, int ukuran) {
    const char *info = mentah_info_apk(jalur);
    char galat[64], paket_apk[160], versi_teks[64];
    char sidik_semua[512];
    long long versi_apk, terpasang;
    mesin_nilai_status(info, "galat", galat, sizeof(galat));
    if (strcmp(galat, "pm") == 0) {
        snprintf(sebab, ukuran, "PackageManager tidak ada");
        return -1;
    }
    if (galat[0]) {
        snprintf(sebab, ukuran,
                 "berkas APK tidak terbaca atau rusak");
        return -1;
    }
    mesin_nilai_status(info, "paket", paket_apk,
                       sizeof(paket_apk));
    if (strcmp(paket_apk, paket) != 0) {
        snprintf(sebab, ukuran,
                 "nama paket APK tidak cocok dengan katalog");
        return -1;
    }
    mesin_nilai_status(info, "versi", versi_teks,
                       sizeof(versi_teks));
    versi_apk = strtoll(versi_teks, NULL, 10);
    if (versi_apk < versi_min) {
        snprintf(sebab, ukuran,
                 "versi APK lebih rendah dari katalog, ditolak");
        return -1;
    }
    terpasang = mesin_versi_terpasang(paket);
    if (terpasang >= 0 && versi_apk < terpasang) {
        snprintf(sebab, ukuran,
                 "versi APK lebih rendah dari yang terpasang, "
                 "ditolak");
        return -1;
    }
    mesin_nilai_status(info, "sidik", sidik_semua,
                       sizeof(sidik_semua));
    if (strcmp(sidik_semua, "@tidak_terbaca") == 0) {
        snprintf(sebab, ukuran,
                 "penandatangan APK tidak terbaca, ditolak");
        return -1;
    }
    if (!sidik_semua[0]) {
        snprintf(sebab, ukuran,
                 "APK tanpa penandatangan, ditolak");
        return -1;
    }
    {
        char salin[512], *p = salin, *koma;
        snprintf(salin, sizeof(salin), "%s", sidik_semua);
        for (;;) {
            koma = strchr(p, ',');
            if (koma) *koma = 0;
            if (strcmp(p, SIDIK_RESMI) != 0) {
                snprintf(sebab, ukuran,
                         "sidik jari penandatangan bukan kunci "
                         "PLA resmi, ditolak sebelum dipasang");
                return -1;
            }
            if (!koma) break;
            p = koma + 1;
        }
    }
    return versi_apk;
}
static const char *mesin_pasang(const char *jalur,
                                const char *paket,
                                const char *nama,
                                long long versi_min) {
    char sebab[256], pesan[512];
    long long sdk, aksi = -1, sumber = -1;
    const char *hasil;
    if (!jalur[0] || !paket[0])
        return mesin_status_gagal("jalur atau paket kosong");
    if (mesin_periksa_apk(jalur, paket, versi_min, sebab,
                          sizeof(sebab)) < 0) {
        snprintf(pesan, sizeof(pesan), "Pemasangan ditolak: %s",
                 sebab);
        mesin_atur_status(pesan);
        mesin_umumkan_nanti(pesan);
        return mesin_status_gagal(sebab);
    }
    sdk = mentah_sdk();
    if (sdk >= 31) aksi = 2;
    if (sdk >= 33) sumber = 2;
    hasil = mentah_pasang_sesi(jalur, paket, nama, aksi, sumber);
    if (strstr(hasil, "status=gagal")) {
        mesin_nilai_status(hasil, "sebab", sebab, sizeof(sebab));
        if (strcmp(sebab, "berkas tidak tersalin ke sesi") == 0) {
            snprintf(pesan, sizeof(pesan),
                     "Pemasangan %s gagal: berkas tidak tersalin "
                     "ke sesi sistem", nama_tampil(nama, paket));
            mesin_atur_status(pesan);
        }
        return mesin_status_gagal(sebab);
    }
    snprintf(pesan, sizeof(pesan),
             "Memasang %s, tunggu sampai selesai",
             nama_tampil(nama, paket));
    mesin_atur_status(pesan);
    return "status=ok;keadaan=memasang";
}

/* Unduhan: lanjut otomatis sesudah putus, sama seperti
 * mesin-toko/unduhan.nus (perbaikan uji-v0.9, melampaui
 * mesin C lama yang langsung gagal sekali putus). */
static int unduh_berjalan, unduh_batal, unduh_selesai;
static long long unduh_byte, unduh_total, unduh_mulai_ms;
static char unduh_url[2048], unduh_jalur[1024];
static char unduh_sebab[256];
static int unduh_lanjut, unduh_persen_umum, unduh_coba;
static long long unduh_gambar_ms, unduh_tunggu_ms;
static const char *mesin_unduh_keadaan(void) {
    if (unduh_berjalan) return "mengunduh";
    if (unduh_selesai == 1) return "selesai";
    if (unduh_selesai == 3) return "dibatalkan";
    if (unduh_selesai == 2) return "gagal";
    return "diam";
}
static long long mesin_unduh_jeda_ms(int coba) {
    if (coba <= 1) return 2000;
    if (coba == 2) return 4000;
    if (coba == 3) return 8000;
    if (coba == 4) return 15000;
    return 30000;
}
static long long mesin_unduh_sambung(void) {
    long long sudah_ada, kode, sisa_total;
    char rentang[64], kode_teks[64], total_teks[64];
    const char *buka;
    sudah_ada = mentah_ukuran_berkas(unduh_jalur);
    if (sudah_ada < 0) sudah_ada = 0;
    rentang[0] = 0;
    if (sudah_ada > 0)
        snprintf(rentang, sizeof(rentang), "bytes=%lld-",
                 sudah_ada);
    buka = mentah_unduh_buka(unduh_url, rentang, 15000, 30000);
    mesin_nilai_status(buka, "kode", kode_teks, sizeof(kode_teks));
    kode = strtoll(kode_teks, NULL, 10);
    if (kode == 206 && sudah_ada > 0) {
        unduh_lanjut = 1;
    } else if (kode >= 200 && kode < 300) {
        sudah_ada = 0; unduh_lanjut = 0;
    } else {
        return kode;
    }
    mesin_nilai_status(buka, "total_sisa", total_teks,
                       sizeof(total_teks));
    sisa_total = strtoll(total_teks, NULL, 10);
    unduh_total = sisa_total > 0 ? sudah_ada + sisa_total : -1;
    unduh_byte = sudah_ada;
    return kode;
}
static void mesin_unduh_putus(const char *sebab) {
    mentah_unduh_tutup();
    unduh_coba++;
    if (unduh_coba > 10) {
        snprintf(unduh_sebab, sizeof(unduh_sebab),
                 "%s; sudah dicoba %d kali, tekan Coba lagi "
                 "untuk melanjutkan", sebab, unduh_coba - 1);
        unduh_selesai = 2;
        unduh_tunggu_ms = 0;
    } else {
        snprintf(unduh_sebab, sizeof(unduh_sebab),
                 "%s, mencoba lagi sendiri dari byte "
                 "terakhir", sebab);
        unduh_tunggu_ms = mentah_sekarang_ms() +
            mesin_unduh_jeda_ms(unduh_coba);
    }
    mentah_gambar_ulang();
}
static const char *mesin_unduh_mulai(const char *url,
                                     const char *jalur) {
    long long kode;
    if (!url[0] || !jalur[0])
        return mesin_status_gagal("url atau jalur kosong");
    if (unduh_berjalan)
        return mesin_status_gagal("unduhan lain sedang berjalan");
    if (strncmp(url, "https://github.com/anwarlutfi58-cmd/",
                36) != 0 &&
        strncmp(url, "https://raw.githubusercontent.com/"
                     "anwarlutfi58-cmd/", 50) != 0)
        return mesin_status_gagal(
            "alamat unduhan bukan GitHub resmi PLA");
    unduh_batal = 0; unduh_selesai = 0; unduh_byte = 0;
    unduh_total = -1; unduh_sebab[0] = 0; unduh_lanjut = 0;
    unduh_persen_umum = -1; unduh_gambar_ms = 0;
    unduh_coba = 0; unduh_tunggu_ms = 0;
    snprintf(unduh_url, sizeof(unduh_url), "%s", url);
    snprintf(unduh_jalur, sizeof(unduh_jalur), "%s", jalur);
    unduh_mulai_ms = mentah_sekarang_ms();
    kode = mesin_unduh_sambung();
    if (kode >= 200 && kode < 300) {
        unduh_berjalan = 1;
        return "status=ok;keadaan=mengunduh";
    }
    if (kode == 0 || kode >= 500) {
        char sebab_awal[128];
        unduh_berjalan = 1;
        if (kode >= 500)
            snprintf(sebab_awal, sizeof(sebab_awal),
                     "server menjawab kode %lld", kode);
        else
            snprintf(sebab_awal, sizeof(sebab_awal),
                     "sambungan unduhan gagal dibuka");
        mesin_unduh_putus(sebab_awal);
        if (unduh_selesai != 0) unduh_berjalan = 0;
        return "status=ok;keadaan=mengunduh";
    }
    snprintf(unduh_sebab, sizeof(unduh_sebab),
             "server menjawab kode %lld", kode);
    unduh_selesai = 2; unduh_berjalan = 0;
    mentah_unduh_tutup();
    return "status=ok;keadaan=mengunduh";
}
static const char *mesin_unduh_langkah(long long batas) {
    long long terbaca = 0;
    int kosong_berturut = 0, berhenti = 0;
    if (!unduh_berjalan) return mesin_unduh_keadaan();
    if (unduh_batal) {
        unduh_selesai = 3; unduh_berjalan = 0;
        unduh_tunggu_ms = 0;
        mentah_unduh_tutup();
        mentah_gambar_ulang();
        return mesin_unduh_keadaan();
    }
    if (unduh_tunggu_ms > 0) {
        long long kode;
        if (mentah_sekarang_ms() < unduh_tunggu_ms)
            return mesin_unduh_keadaan();
        unduh_tunggu_ms = mentah_sekarang_ms() + 120000;
        kode = mesin_unduh_sambung();
        unduh_tunggu_ms = 0;
        if (unduh_batal) {
            unduh_selesai = 3; unduh_berjalan = 0;
            mentah_unduh_tutup();
            mentah_gambar_ulang();
            return mesin_unduh_keadaan();
        }
        if (kode < 200 || kode >= 300) {
            char sebab_sambung[128];
            if (kode != 0)
                snprintf(sebab_sambung, sizeof(sebab_sambung),
                         "server menjawab kode %lld", kode);
            else
                snprintf(sebab_sambung, sizeof(sebab_sambung),
                         "sambungan unduhan gagal dibuka");
            mesin_unduh_putus(sebab_sambung);
            if (unduh_selesai != 0) unduh_berjalan = 0;
            return mesin_unduh_keadaan();
        }
        unduh_sebab[0] = 0;
    }
    while (!berhenti) {
        long long tambah, n;
        if (unduh_batal) {
            unduh_selesai = 3; berhenti = 1; break;
        }
        tambah = unduh_lanjut ? 1 : 0;
        n = mentah_unduh_potongan(unduh_jalur, tambah);
        if (n == -2) {
            mesin_unduh_putus(
                "sambungan putus di tengah unduhan");
            berhenti = 1;
        } else if (n < 0) {
            unduh_selesai = 1; berhenti = 1;
        } else if (n == 0) {
            kosong_berturut++;
            if (kosong_berturut > 100) {
                mesin_unduh_putus(
                    "sambungan putus di tengah unduhan");
                berhenti = 1;
            }
        } else {
            long long sekarang;
            kosong_berturut = 0;
            unduh_coba = 0;
            unduh_sebab[0] = 0;
            unduh_byte += n; terbaca += n;
            sekarang = mentah_sekarang_ms();
            if (sekarang - unduh_gambar_ms >= 500) {
                unduh_gambar_ms = sekarang;
                mentah_gambar_ulang();
            }
            if (unduh_total > 0) {
                long long persen = unduh_byte * 100 / unduh_total;
                if (persen >= unduh_persen_umum + 25 &&
                    persen < 100) {
                    char umum[96];
                    unduh_persen_umum = (int)persen;
                    snprintf(umum, sizeof(umum),
                             "Mengunduh %lld persen", persen);
                    mesin_umumkan_nanti(umum);
                }
            }
            if (terbaca >= batas) {
                if (unduh_total > 0 && unduh_byte >= unduh_total) {
                    long long akhir =
                        mentah_unduh_potongan(unduh_jalur, tambah);
                    if (akhir == -2) {
                        mesin_unduh_putus(
                            "sambungan putus di tengah "
                            "unduhan");
                    } else if (akhir < 0) {
                        unduh_selesai = 1;
                    } else {
                        unduh_byte += akhir;
                    }
                }
                berhenti = 1;
            }
        }
    }
    if (unduh_selesai != 0) {
        unduh_berjalan = 0;
        unduh_tunggu_ms = 0;
        mentah_unduh_tutup();
        mentah_gambar_ulang();
    }
    return mesin_unduh_keadaan();
}
static const char *mesin_unduh_status(void) {
    long long lewat = 0, kecepatan = 0, sisa = -1, persen = -1;
    char sebab_bersih[256];
    if (unduh_mulai_ms != 0)
        lewat = mentah_sekarang_ms() - unduh_mulai_ms;
    if (lewat > 0) kecepatan = unduh_byte * 1000 / lewat;
    if (unduh_total > unduh_byte && kecepatan > 0)
        sisa = (unduh_total - unduh_byte) / kecepatan;
    if (unduh_total > 0) persen = unduh_byte * 100 / unduh_total;
    mesin_bersih(sebab_bersih, sizeof(sebab_bersih), unduh_sebab);
    snprintf(hasil_buf, sizeof(hasil_buf),
             "status=ok;keadaan=%s;persen=%lld;byte=%lld;"
             "total=%lld;kecepatan=%lld;sisa_detik=%lld;sebab=%s",
             mesin_unduh_keadaan(), persen, unduh_byte,
             unduh_total, kecepatan, sisa, sebab_bersih);
    return hasil_buf;
}
static const char *mesin_unduh_batal(void) {
    if (unduh_berjalan) {
        unduh_batal = 1;
        return "status=ok;keadaan=membatalkan";
    }
    return "status=ok;keadaan=diam";
}

/* Notifikasi, jadwal, katalog, latar, intent */
static long long mesin_notifikasi(const char *judul,
                                  const char *isi) {
    if (!judul[0]) judul = "Pembaruan tersedia";
    return mentah_notifikasi(7701, "pla_pembaruan",
                             "Pembaruan aplikasi", 3, judul, isi,
                             600000);
}
static long long mesin_jadwal_periksa(void) {
    long long mulai = mentah_sekarang_ms() + 43200000LL;
    return mentah_jadwal_alarm(7703, mulai, 43200000LL);
}
static void jalur_katalog(char *buf, int ukuran) {
    const char *folder = mentah_folder_aplikasi();
    if (!folder[0])
        snprintf(buf, ukuran, "katalog-tersimpan.json");
    else
        snprintf(buf, ukuran, "%s/katalog-tersimpan.json", folder);
}
static void jalur_tanda(char *buf, int ukuran) {
    const char *folder = mentah_folder_aplikasi();
    if (!folder[0])
        snprintf(buf, ukuran, "tanda-notifikasi.txt");
    else
        snprintf(buf, ukuran, "%s/tanda-notifikasi.txt", folder);
}
static int mesin_katalog_sah(const char *teks) {
    int n = (int)strlen(teks);
    if (n == 0) return 0;
    if (teks[0] != '{' || teks[n - 1] != '}') return 0;
    if (!strstr(teks, "\"aplikasi\"")) return 0;
    if (strstr(teks, "\"aplikasi\":[]") ||
        strstr(teks, "\"aplikasi\": []")) return 0;
    return 1;
}
static int mesin_katalog_simpan(const char *teks) {
    char jalur[1024];
    FILE *f;
    if (!mesin_katalog_sah(teks)) return 0;
    jalur_katalog(jalur, sizeof(jalur));
    f = fopen(jalur, "wb");
    if (!f) return 0;
    fwrite(teks, 1, strlen(teks), f);
    fclose(f);
    return 1;
}
static char baca_buf[65536];
static const char *baca_berkas_teks(const char *jalur) {
    FILE *f = fopen(jalur, "rb");
    size_t n = 0;
    if (f) {
        n = fread(baca_buf, 1, sizeof(baca_buf) - 1, f);
        fclose(f);
    }
    baca_buf[n] = 0;
    return baca_buf;
}
static const char *mesin_katalog_baca(void) {
    char jalur[1024];
    jalur_katalog(jalur, sizeof(jalur));
    return baca_berkas_teks(jalur);
}
static long long mesin_periksa_latar(void) {
    const char *teks = mentah_internet_ambil(
        "https://raw.githubusercontent.com/anwarlutfi58-cmd/"
        "pla-store/main/katalog.json");
    char tanda_baru[2048] = "", tanda_lama[2048], jalur[1024];
    int jumlah = 0;
    const char *p;
    if (!mesin_katalog_sah(teks)) return -1;
    p = teks;
    while ((p = strstr(p, "\"package\"")) != NULL) {
        char paket[160];
        const char *batas, *q, *akhir;
        long long versi_katalog = -1, terpasang;
        int panjang;
        p += 9;
        q = strchr(p, '"');
        if (!q) break;
        q++;
        akhir = strchr(q, '"');
        if (!akhir) break;
        panjang = (int)(akhir - q);
        if (panjang >= (int)sizeof(paket))
            panjang = (int)sizeof(paket) - 1;
        memcpy(paket, q, panjang);
        paket[panjang] = 0;
        p = akhir + 1;
        batas = strstr(p, "\"package\"");
        q = p;
        while ((q = strstr(q, "\"versionCode\"")) != NULL &&
               (!batas || q < batas)) {
            long long v = 0;
            q += 13;
            while (*q && (*q < '0' || *q > '9') && *q != '-') q++;
            while (*q >= '0' && *q <= '9') {
                v = v * 10 + (*q - '0'); q++;
            }
            if (v > versi_katalog) versi_katalog = v;
        }
        if (versi_katalog < 0) continue;
        terpasang = mesin_versi_terpasang(paket);
        if (terpasang >= 0 && versi_katalog > terpasang) {
            char potong[220];
            jumlah++;
            snprintf(potong, sizeof(potong), "%s=%lld;",
                     paket, versi_katalog);
            strcat(tanda_baru, potong);
        }
    }
    if (jumlah == 0) return 0;
    jalur_tanda(jalur, sizeof(jalur));
    snprintf(tanda_lama, sizeof(tanda_lama), "%s",
             baca_berkas_teks(jalur));
    if (strcmp(tanda_lama, tanda_baru) == 0) return jumlah;
    {
        char isi[256];
        if (jumlah == 1)
            snprintf(isi, sizeof(isi),
                     "Satu aplikasi PLA bisa diperbarui. Ketuk "
                     "untuk membuka toko.");
        else
            snprintf(isi, sizeof(isi),
                     "%d aplikasi PLA bisa diperbarui. Ketuk "
                     "untuk membuka toko.", jumlah);
        if (mesin_notifikasi("Pembaruan tersedia", isi) == 1) {
            FILE *f = fopen(jalur, "wb");
            if (f) {
                fwrite(tanda_baru, 1, strlen(tanda_baru), f);
                fclose(f);
            }
        }
    }
    return jumlah;
}
static const char *mesin_sebab_status(long long status) {
    if (status == 3) return "dibatalkan pengguna";
    if (status == 2) return "diblokir sistem";
    if (status == 5) return "konflik tanda tangan berbeda";
    if (status == 7) return "tidak kompatibel dengan HP ini";
    if (status == 4) return "berkas APK tidak valid";
    if (status == 6) return "penyimpanan tidak cukup";
    if (status == 8) return "waktu pemasangan habis";
    return "gagal";
}
static long long mesin_tangani_intent(const char *aksi_intent,
                                      const char *aksi_toko,
                                      const char *paket,
                                      const char *nama,
                                      long long status,
                                      const char *pesan_sistem) {
    char pesan[512];
    const char *tampil;
    if (strstr(aksi_intent, "BOOT_COMPLETED")) {
        mesin_jadwal_periksa();
        return 1;
    }
    if (!strstr(aksi_intent, ".STATUS_TOKO")) return 0;
    if (strcmp(aksi_toko, "periksa_toko") == 0) {
        mesin_periksa_latar();
        mesin_jadwal_periksa();
        return 1;
    }
    if (status == -999) return 1;
    tampil = nama_tampil(nama, paket);
    if (status == -1) {
        snprintf(pesan, sizeof(pesan),
                 "%s %s: menunggu persetujuan di layar sistem",
                 strcmp(aksi_toko, "lepas") == 0 ? "Menghapus"
                                                 : "Memasang",
                 tampil);
        mesin_atur_status(pesan);
        mesin_umumkan_nanti(pesan);
        mentah_sinkron();
        mentah_buka_konfirmasi();
        return 1;
    }
    if (status == 0) {
        snprintf(pesan, sizeof(pesan), "%s %s", tampil,
                 strcmp(aksi_toko, "lepas") == 0
                     ? "selesai dihapus" : "berhasil terpasang");
    } else {
        snprintf(pesan, sizeof(pesan), "%s %s %s. %s", tampil,
                 strcmp(aksi_toko, "lepas") == 0
                     ? "gagal dihapus" : "gagal dipasang",
                 mesin_sebab_status(status), pesan_sistem);
    }
    mesin_atur_status(pesan);
    mesin_umumkan_nanti(pesan);
    mentah_sinkron();
    mentah_gambar_ulang();
    return 1;
}

/* ---------- pintu host ---------- */
static void format_nilai(FILE *out, NusValue v) {
    const char *s = nus_ke_teks(v);
    if (s) { fputs(s, out); return; }
    if (nus_daftar_panjang(v) > 0) {
        int i, n = nus_daftar_panjang(v);
        fputc('[', out);
        for (i = 0; i < n; i++) {
            if (i) fputs(", ", out);
            format_nilai(out, nus_daftar_ambil(v, i));
        }
        fputc(']', out);
        return;
    }
    if (v.jenis == NUS_BENAR_SALAH) {
        fputs(v.angka ? "benar" : "salah", out);
        return;
    }
    if (v.jenis == NUS_KOSONG) { fputs("kosong", out); return; }
    fprintf(out, "%g", nus_ke_angka(v));
}
static void cetak_stdout(void *userdata, const char *teks) {
    (void)userdata;
    fputs(teks, stdout);
}
static const char *arg_teks(NusValue *args, int argc, int i) {
    const char *s;
    if (i >= argc) return "";
    s = nus_ke_teks(args[i]);
    return s ? s : "";
}
static double arg_angka(NusValue *args, int argc, int i) {
    if (i >= argc) return 0;
    return nus_ke_angka(args[i]);
}
static NusValue host_mesin(NusVM *vm, void *userdata,
                           const char *nama, NusValue *args,
                           int argc) {
    int i;
    (void)vm; (void)userdata;
    printf("HOST %s", nama);
    for (i = 0; i < argc; i++) {
        putchar(' ');
        format_nilai(stdout, args[i]);
    }
    putchar('\n');
    if (strcmp(nama, "layar_lebar") == 0)
        return nus_angka(mentah_layar_lebar());
    if (strcmp(nama, "layar_tinggi") == 0)
        return nus_angka(mentah_layar_tinggi());
    if (strcmp(nama, "gambar_latar") == 0) {
        mentah_gambar_latar(arg_angka(args, argc, 0),
                            arg_angka(args, argc, 1),
                            arg_angka(args, argc, 2));
        return nus_kosong();
    }
    if (strcmp(nama, "gambar_kotak") == 0) {
        mentah_gambar_kotak(arg_angka(args, argc, 0),
                            arg_angka(args, argc, 1),
                            arg_angka(args, argc, 2),
                            arg_angka(args, argc, 3),
                            arg_angka(args, argc, 4),
                            arg_angka(args, argc, 5),
                            arg_angka(args, argc, 6));
        return nus_kosong();
    }
    if (strcmp(nama, "gambar_kotak_bulat") == 0) {
        mentah_gambar_kotak_bulat(arg_angka(args, argc, 0),
                                  arg_angka(args, argc, 1),
                                  arg_angka(args, argc, 2),
                                  arg_angka(args, argc, 3),
                                  arg_angka(args, argc, 4),
                                  arg_angka(args, argc, 5),
                                  arg_angka(args, argc, 6),
                                  arg_angka(args, argc, 7));
        return nus_kosong();
    }
    if (strcmp(nama, "gambar_teks") == 0) {
        mentah_gambar_teks(arg_angka(args, argc, 0),
                           arg_angka(args, argc, 1),
                           arg_angka(args, argc, 2),
                           arg_teks(args, argc, 3),
                           arg_angka(args, argc, 4),
                           arg_angka(args, argc, 5),
                           arg_angka(args, argc, 6));
        return nus_kosong();
    }
    if (strcmp(nama, "catat_tombol") == 0) {
        mentah_catat_tombol(arg_angka(args, argc, 0),
                            arg_angka(args, argc, 1),
                            arg_angka(args, argc, 2),
                            arg_angka(args, argc, 3),
                            arg_teks(args, argc, 4));
        return nus_kosong();
    }
    if (strcmp(nama, "catat_status") == 0) {
        mentah_catat_status(arg_teks(args, argc, 0));
        return nus_kosong();
    }
    if (strcmp(nama, "folder_aplikasi") == 0)
        return nus_teks(mentah_folder_aplikasi());
    if (strcmp(nama, "internet_ambil") == 0)
        return nus_teks(mentah_internet_ambil(
            arg_teks(args, argc, 0)));
    if (strcmp(nama, "toko_abi") == 0)
        return nus_teks(mentah_abi());
    if (strcmp(nama, "toko_versi_terpasang") == 0)
        return nus_angka((double)mesin_versi_terpasang(
            arg_teks(args, argc, 0)));
    if (strcmp(nama, "toko_nama_versi") == 0)
        return nus_teks(mesin_nama_versi(
            arg_teks(args, argc, 0)));
    if (strcmp(nama, "toko_buka") == 0)
        return nus_angka((double)mesin_buka(
            arg_teks(args, argc, 0)));
    if (strcmp(nama, "toko_lepas") == 0)
        return nus_teks(mesin_lepas(arg_teks(args, argc, 0),
                                    arg_teks(args, argc, 1)));
    if (strcmp(nama, "toko_pasang") == 0)
        return nus_teks(mesin_pasang(arg_teks(args, argc, 0),
                                     arg_teks(args, argc, 1),
                                     arg_teks(args, argc, 2),
                                     (long long)arg_angka(
                                         args, argc, 3)));
    if (strcmp(nama, "toko_status") == 0)
        return nus_teks(mesin_status_teks);
    if (strcmp(nama, "toko_unduh") == 0)
        return nus_teks(mesin_unduh_mulai(
            arg_teks(args, argc, 0), arg_teks(args, argc, 1)));
    if (strcmp(nama, "toko_unduh_status") == 0) {
        mesin_unduh_langkah(5242880);
        return nus_teks(mesin_unduh_status());
    }
    if (strcmp(nama, "toko_unduh_batal") == 0)
        return nus_teks(mesin_unduh_batal());
    if (strcmp(nama, "toko_notifikasi") == 0)
        return nus_angka((double)mesin_notifikasi(
            arg_teks(args, argc, 0), arg_teks(args, argc, 1)));
    if (strcmp(nama, "toko_notifikasi_hapus") == 0)
        return nus_angka((double)mentah_notifikasi_hapus(7701));
    if (strcmp(nama, "toko_jadwal_periksa") == 0)
        return nus_angka((double)mesin_jadwal_periksa());
    if (strcmp(nama, "mesin_periksa_latar") == 0)
        return nus_angka((double)mesin_periksa_latar());
    if (strcmp(nama, "mesin_tangani_intent") == 0)
        return nus_angka((double)mesin_tangani_intent(
            arg_teks(args, argc, 0), arg_teks(args, argc, 1),
            arg_teks(args, argc, 2), arg_teks(args, argc, 3),
            (long long)arg_angka(args, argc, 4),
            arg_teks(args, argc, 5)));
    if (strcmp(nama, "mesin_katalog_simpan") == 0)
        return nus_benar_salah(mesin_katalog_simpan(
            arg_teks(args, argc, 0)));
    if (strcmp(nama, "mesin_katalog_baca") == 0)
        return nus_teks(mesin_katalog_baca());
    if (strcmp(nama, "mesin_tombol_utama") == 0)
        return nus_teks(mesin_tombol_utama(
            (long long)arg_angka(args, argc, 0),
            (long long)arg_angka(args, argc, 1)));
    return nus_angka(0);
}

int main(void) {
    FILE *f;
    char baris[4096], jalur[1024], errbuf[512];
    unsigned char *data;
    long ukuran;
    NusVM *vm;
    f = fopen("runtime-masuk.txt", "r");
    if (!f) { perror("runtime-masuk.txt"); return 2; }
    if (!fgets(jalur, sizeof(jalur), f)) { fclose(f); return 2; }
    jalur[strcspn(jalur, "\r\n")] = 0;
    {
        FILE *g = fopen(jalur, "rb");
        if (!g) { perror(jalur); fclose(f); return 2; }
        fseek(g, 0, SEEK_END);
        ukuran = ftell(g);
        fseek(g, 0, SEEK_SET);
        data = (unsigned char *)malloc(ukuran > 0 ? ukuran : 1);
        if (fread(data, 1, ukuran, g) != (size_t)ukuran) {
            fclose(g); fclose(f); free(data); return 2;
        }
        fclose(g);
    }
    vm = nus_vm_buat();
    nus_vm_host(vm, host_mesin, NULL);
    nus_vm_cetak_callback(vm, cetak_stdout, NULL);
    if (!nus_vm_muat(vm, data, (unsigned int)ukuran,
                     errbuf, sizeof(errbuf))) {
        printf("MUAT GAGAL %s\n", errbuf);
        free(data); fclose(f); nus_vm_hancurkan(vm);
        return 0;
    }
    free(data);
    while (fgets(baris, sizeof(baris), f)) {
        char nama[256];
        char *p = baris;
        NusValue args[16], hasil;
        int argc = 0, ok;
        baris[strcspn(baris, "\r\n")] = 0;
        if (strncmp(p, "panggil ", 8) != 0) continue;
        p += 8;
        if (sscanf(p, "%255s", nama) != 1) continue;
        p += strlen(nama);
        while (*p && argc < 16) {
            char *akhir;
            double v = strtod(p, &akhir);
            if (akhir == p) break;
            args[argc++] = nus_angka(v);
            p = akhir;
        }
        ok = nus_vm_panggil(vm, nama, args, argc, &hasil);
        if (!ok) {
            printf("SELESAI %s galat=%s\n", nama,
                   nus_vm_galat(vm));
        } else if (nus_ke_teks(hasil)) {
            printf("SELESAI %s hasil=%s\n", nama,
                   nus_ke_teks(hasil));
        } else if (nus_daftar_panjang(hasil) > 0) {
            printf("SELESAI %s hasil=", nama);
            format_nilai(stdout, hasil);
            putchar('\n');
        } else {
            double v = nus_ke_angka(hasil);
            if (v == 0 && strcmp(nama, "kembali_layar") != 0)
                printf("SELESAI %s hasil=kosong\n", nama);
            else
                printf("SELESAI %s hasil=%g\n", nama, v);
        }
        nus_nilai_lepas(hasil);
    }
    fclose(f);
    nus_vm_hancurkan(vm);
    return 0;
}
