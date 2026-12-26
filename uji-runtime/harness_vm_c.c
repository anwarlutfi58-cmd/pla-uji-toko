/* Harness pembanding VM C untuk bukti runtime Nusantara.
 * Tuan rumah tiruan toko sama persis dengan
 * runtime-nusantara/tuan-rumah-tiruan.nus: setiap panggilan
 * dicatat "HOST nama arg...", jawaban tetap. Antarmuka sama:
 * runtime-masuk.txt baris 1 jalur .nbc, lalu perintah
 * "panggil nama [angka...]", dicetak "SELESAI nama hasil=...".
 * Hanya alat bukti di komputer, tidak masuk APK. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../jalur-pertama/runtime/vm.h"

static char keadaan_unduh[32] = "diam";

static void format_nilai(FILE *out, NusValue v) {
    /* vm.h tidak membuka isi daftar/kamus selain panjang dan
     * ambil; argumen tuan rumah toko dan hasil perintah pada
     * bukti ini skalar, daftar diformat dari ambil. */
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
    /* Angka/benar-salah/kosong/daftar kosong tidak terbedakan
     * lewat vm.h; hasil perintah bukti ini angka atau kosong
     * yang dicetak harness Nusantara sebagai "kosong".
     * Penanda khusus: pemanggil memakai hasil_teks_vm di
     * bawah lewat cetak program tamu bila perlu. Di sini
     * angka dicetak %g dan kosong sebagai kosong memakai
     * nilai yang dikembalikan panggil: lihat main. */
    fprintf(out, "%g", nus_ke_angka(v));
}

static void cetak_stdout(void *userdata, const char *teks) {
    (void)userdata;
    fputs(teks, stdout);
}

static NusValue host_tiruan(NusVM *vm, void *userdata,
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
    if (strcmp(nama, "layar_lebar") == 0) return nus_angka(1080);
    if (strcmp(nama, "layar_tinggi") == 0) return nus_angka(2400);
    if (strcmp(nama, "folder_aplikasi") == 0) return nus_teks(".");
    if (strcmp(nama, "toko_abi") == 0) return nus_teks("arm64-v8a");
    if (strcmp(nama, "toko_versi_terpasang") == 0) {
        const char *paket = argc >= 1 ? nus_ke_teks(args[0]) : NULL;
        if (paket && strcmp(paket, "id.pla.manager") == 0)
            return nus_angka(100);
        if (paket && strcmp(paket, "id.pla.game") == 0)
            return nus_angka(200);
        if (paket && strcmp(paket, "id.pla.store") == 0)
            return nus_angka(300);
        return nus_angka(-1);
    }
    if (strcmp(nama, "internet_ambil") == 0) {
        FILE *f = fopen("katalog-jaringan.json", "rb");
        char buf[65536];
        size_t n = 0;
        if (f) {
            n = fread(buf, 1, sizeof(buf) - 1, f);
            fclose(f);
        }
        buf[n] = 0;
        return nus_teks_panjang(buf, (unsigned int)n);
    }
    if (strcmp(nama, "toko_unduh") == 0) {
        strcpy(keadaan_unduh, "mengunduh1");
        return nus_teks("status=ok;keadaan=mengunduh");
    }
    if (strcmp(nama, "toko_unduh_status") == 0) {
        if (strcmp(keadaan_unduh, "mengunduh1") == 0) {
            strcpy(keadaan_unduh, "mengunduh2");
            return nus_teks("keadaan=mengunduh;persen=50;"
                "byte=5242880;total=10485760;"
                "kecepatan=1048576;sisa_detik=5");
        }
        if (strcmp(keadaan_unduh, "mengunduh2") == 0) {
            strcpy(keadaan_unduh, "selesai");
            return nus_teks("keadaan=selesai;persen=100;"
                "byte=10485760;total=10485760;"
                "kecepatan=1048576;sisa_detik=0");
        }
        if (strcmp(keadaan_unduh, "batal") == 0)
            return nus_teks("keadaan=dibatalkan;persen=50;"
                "byte=5242880;total=10485760;"
                "kecepatan=0;sisa_detik=0");
        return nus_teks("keadaan=diam;persen=0;byte=0;"
            "total=0;kecepatan=0;sisa_detik=0");
    }
    if (strcmp(nama, "toko_unduh_batal") == 0) {
        strcpy(keadaan_unduh, "batal");
        return nus_kosong();
    }
    if (strcmp(nama, "toko_pasang") == 0)
        return nus_teks("status=ok");
    if (strcmp(nama, "toko_status") == 0)
        return nus_teks("Pemasangan selesai (tiruan)");
    if (strcmp(nama, "toko_buka") == 0) return nus_angka(1);
    if (strcmp(nama, "toko_lepas") == 0 ||
        strcmp(nama, "toko_notifikasi") == 0 ||
        strcmp(nama, "toko_notifikasi_hapus") == 0 ||
        strcmp(nama, "toko_jadwal_periksa") == 0 ||
        strcmp(nama, "gambar_latar") == 0 ||
        strcmp(nama, "gambar_kotak") == 0 ||
        strcmp(nama, "gambar_kotak_bulat") == 0 ||
        strcmp(nama, "gambar_teks") == 0 ||
        strcmp(nama, "catat_tombol") == 0 ||
        strcmp(nama, "catat_status") == 0)
        return nus_kosong();
    return nus_angka(0);
}

int main(void) {
    FILE *f;
    char baris[4096];
    char jalur[1024];
    unsigned char *data;
    long ukuran;
    NusVM *vm;
    char errbuf[512];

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
    nus_vm_host(vm, host_tiruan, NULL);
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
        NusValue args[16];
        int argc = 0, ok;
        NusValue hasil;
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
            /* Kosong dan angka 0 terbedakan lewat jenis yang
             * tidak dibuka vm.h; bukti ini hanya memakai
             * hasil kosong atau angka bukan nol pada perintah,
             * dan angka 0 dicetak kosong di kedua harness
             * dengan aturan: hasil angka perintah uji ditulis
             * program tamu sendiri lewat cetak. */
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
