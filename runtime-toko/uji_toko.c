/* Uji host jalur mulai PlaEqualizer dengan JNIEnv tiruan.
 *
 * Menjalankan JNI_OnLoad -> nativeMulai -> surfaceCreated/Changed ->
 * sentuh -> nativeHancur di Linux dengan ASAN/UBSAN, memakai tabel
 * JNI tiruan yang mencatat panggilan dan mengembalikan objek dummy.
 * Tujuannya menangkap dereferensi NULL, indeks tabel JNI salah, dan
 * argumen varargs yang tidak masuk akal di jalur mulai — kelas bug
 * yang membuat aplikasi crash begitu dibuka di HP fisik.
 * Ini BUKAN pengganti uji HP fisik.
 */
#include <stdarg.h>
#include <stddef.h>

void *malloc(size_t);
void free(void *);
void *memset(void *, int, size_t);
void *memcpy(void *, const void *, size_t);
size_t strlen(const char *);
int strcmp(const char *, const char *);
char *strcpy(char *, const char *);
char *strcat(char *, const char *);
int printf(const char *, ...);
int usleep(unsigned int);
void *fopen(const char *, const char *);
size_t fread(void *, size_t, size_t, void *);
int fseek(void *, long, int);
long ftell(void *);
int fclose(void *);
int vfprintf(void *, const char *, va_list);
extern void *stderr;

/* ---- objek/metode tiruan ---- */
typedef struct {
    char nama[160];      /* nama kelas / isi teks */
    int id;
    int visibility;      /* 0 VISIBLE, 8 GONE */
    int progress;
    int maks;
    int input_type;
    int ime_options;
    char petunjuk[160];
    int x, y, lebar, tinggi;
    int jumlah_anak;     /* addView */
    char teks[160];
    char keterangan[256];
    char elemen[4][160]; /* isi array String tiruan */
    int jumlah_elemen;
    int penting_akses;   /* setImportantForAccessibility */
    int label_untuk;     /* setLabelFor (TextView -> EditText) */
    int fokus_pembaca;   /* setScreenReaderFocusable */
    int pendengar_teks;  /* addTextChangedListener */
    int pendengar_fokus; /* setOnFocusChangeListener */
} ObjekTiruan;

typedef struct {
    char kelas[160];
    char nama[96];
    char tanda[160];
} MetodeTiruan;

static ObjekTiruan *objek_baru(const char *nama) {
    ObjekTiruan *o = (ObjekTiruan *)malloc(sizeof(ObjekTiruan));
    memset(o, 0, sizeof(*o));
    if (nama) {
        size_t i;
        for (i = 0; nama[i] && i < sizeof(o->nama) - 1; i++)
            o->nama[i] = nama[i];
    }
    return o;
}

static int jumlah_panggilan;
static int jumlah_register_natives;
static char pengumuman_terakhir[256];
static ObjekTiruan *tombol_tiruan[64];
static int jumlah_tombol_dibuat;
static ObjekTiruan *kolom_tiruan[64];
static int jumlah_kolom_dibuat;
static ObjekTiruan *keterangan_tiruan[64];
static int jumlah_keterangan_dibuat;
static ObjekTiruan *akar_tiruan;
static ObjekTiruan *permukaan_tiruan;
static char urutan_anak[256][64];
static int jumlah_urutan_anak;
static int jumlah_post_sinkron;
/* Simulasi jalur tangkap DSP Murni + eksepsi JNI. */
static int eksepsi_tiruan;
static const char *gagal_kelas;   /* kelas metode/konstruktor yang gagal */
static const char *gagal_nama;    /* nama metode yang melempar */
static int volume_tiruan = 7;      /* STREAM_MUSIC, maks 15 */
static int volume_akses_tiruan = 5; /* STREAM_ACCESSIBILITY, maks 10 */
static int musik_bisu_tiruan;
static int tolak_redam_tiruan;
static char label_aksi_notif[64];
static char label_aksi_semua[256]; /* semua label aksi notif terakhir */
static int jumlah_add_action;
static int aliran_tombol_volume = -1;
static int volume_penyedia_tiruan = -1;
static int jumlah_sesi_remote;
static int puncak_tulis_terakhir; /* puncak PCM16 x1000 */
static int jumlah_panel_volume;   /* FLAG_SHOW_UI panel DSP */
static int panel_aliran_terakhir = -1;
static int uid_kecuali_terakhir = -1;
static int usage_keluaran_terakhir = -1;
static int encoding_mask;
static char extra_aksi_tiruan[32];
static char intent_aksi_tiruan[96];
static int sesi_panel_tiruan;
static char paket_panel_tiruan[128];
static int rekam_berhenti = 1;
static int putar_berjalan;
static int jumlah_start_foreground;
static int jumlah_stop_self;
static int jumlah_baca_audio;
static int laju_format_terakhir;
static int jumlah_format_48000;
static int jumlah_format_44100;
static int simulasi_min_gagal_48000;
static int simulasi_state_gagal_48000;
static int simulasi_start_gagal_48000;
static int jumlah_get_play_state;
static int jumlah_get_playback_state_salah;
static unsigned char mock_buffer[8192];
static char urutan_dsp[64][64];
static int jumlah_urutan_dsp;
static void catat_urutan(const char *nama){ if(jumlah_urutan_dsp<64) strcpy(urutan_dsp[jumlah_urutan_dsp++],nama); }
static int jumlah_tulis_audio;
static int aksi_sentuh;
static float sentuh_x, sentuh_y;
/* Simulasi alur izin berurutan v9. */
static int izin_rekam_diberikan;   /* awal: belum diberikan */
static int izin_notif_diberikan;
static char pengumuman_log[256][256];
static int jumlah_pengumuman;
static char permintaan_izin_log[32][200];
static int jumlah_permintaan_izin;
static int jumlah_dialog_layar;    /* startActivityForResult */
static int kode_dialog_terakhir;
static int jumlah_tunda;           /* Handler.postDelayed */
static long long tunda_ms_terakhir;
/* Simulasi layanan latar Seketika v12 + label akar TalkBack. */
static int jumlah_start_foreground_service;
static int tipe_foreground_terakhir;
static int id_foreground_terakhir;
static int jumlah_stop_foreground;
static int jumlah_notify;
static char judul_notifikasi[160];
static char teks_notifikasi[160];
static int pending_flags_terakhir;
static int intent_flags_terakhir;
static int jumlah_pending_intent;
static int jumlah_efek_rantai;
static int jumlah_virtualizer;
static int jumlah_loudness;
static int jumlah_gema_dibuat;
static int jumlah_visualizer_metode_salah; /* AudioEffect pd Visualizer */
static int gema_sesi_terakhir = -1;
static int gema_prioritas_terakhir = -1;
static int gema_decay_terakhir = -1;
static int gema_room_terakhir = 9999;
static int gema_reverb_terakhir = 9999;
static int gema_reflections_terakhir = 9999;
static int bassboost_strength_terakhir = -1;
static int jumlah_bassboost_dibuat;
static double input_gain_terakhir = 999.0;
static double input_gain_kanal[2] = {999.0, 999.0};
static double eq_gain_terakhir[128];
static int jumlah_eq_gain;
static int jumlah_set_band_per_kanal;
static int jumlah_set_band_semua_kanal;
static int jumlah_metode_band_salah;
static int mbc_kanal_terakhir;
static char simpanan_tiruan[65536];
static char simpanan_kunci_terakhir[128];
static int jumlah_baca_simpanan;
static int mbc_aktif_terakhir[2][5];
static double mbc_rasio_terakhir[2][5];
static double mbc_post_terakhir[2][5];
static double mbc_potong_terakhir[2][5];
static double limiter_ambang_terakhir = 999.0;
static double limiter_rasio_terakhir = 0.0;

/* ---- tabel JNI tiruan ---- */
static void *tabel_jni_tiruan[256];
static void *tabel_vm_tiruan[16];
static void *env_tiruan = tabel_jni_tiruan;
static void *vm_tiruan = tabel_vm_tiruan;

static void *mock_find_class(void *env, const char *nama) {
    (void)env; jumlah_panggilan++;
    return objek_baru(nama);
}
static void *mock_exception_occurred(void *env) {
    (void)env;
    return eksepsi_tiruan ? (void *)objek_baru("eksepsi") : NULL;
}
static void mock_exception_clear(void *env) {
    (void)env; eksepsi_tiruan = 0;
}
static void mock_void1(void *env, void *a) { (void)env; (void)a; }
static void *mock_get_object_class(void *env, void *o) {
    (void)env; (void)o; return objek_baru("java/lang/SecurityException");
}
static void *mock_global_ref(void *env, void *o) {
    (void)env; return o;
}
static int mengandung_nama(const char *teks, const char *cari) {
    int i, j;
    for (i = 0; teks[i]; i++) {
        for (j = 0; cari[j] && teks[i + j] == cari[j]; j++) ;
        if (!cari[j]) return 1;
    }
    return 0;
}
static int harus_gagal(const char *kelas, const char *nama) {
    if (!gagal_nama || !nama || strcmp(gagal_nama, nama) != 0) return 0;
    if (gagal_kelas && (!kelas || !mengandung_nama(kelas, gagal_kelas)))
        return 0;
    eksepsi_tiruan = 1;
    return 1;
}
static void *mock_new_object(void *env, void *kelas, void *metode, ...) {
    const char *nama = kelas ? ((ObjekTiruan *)kelas)->nama : "objek";
    ObjekTiruan *o;
    va_list ap;
    (void)env; jumlah_panggilan++;
    if (harus_gagal(nama, "<init>")) return NULL;
    o = objek_baru(nama);
    o->visibility = 0;
    o->penting_akses = -1;
    if (strcmp(nama, "android/widget/Button") == 0 &&
        jumlah_tombol_dibuat < 64)
        tombol_tiruan[jumlah_tombol_dibuat++] = o;
    if (strcmp(nama, "android/widget/EditText") == 0 &&
        jumlah_kolom_dibuat < 64)
        kolom_tiruan[jumlah_kolom_dibuat++] = o;
    if (strcmp(nama, "android/widget/TextView") == 0 &&
        jumlah_keterangan_dibuat < 64)
        keterangan_tiruan[jumlah_keterangan_dibuat++] = o;
    if (mengandung_nama(nama, "BassBoost")) jumlah_bassboost_dibuat++;
    if (mengandung_nama(nama, "Virtualizer")) jumlah_virtualizer++;
    if (mengandung_nama(nama, "LoudnessEnhancer")) jumlah_loudness++;
    if (mengandung_nama(nama, "PresetReverb")) {
        jumlah_gema_dibuat++;
        if (metode) {
            va_start(ap, metode);
            gema_prioritas_terakhir = va_arg(ap, int);
            gema_sesi_terakhir = va_arg(ap, int);
            va_end(ap);
        }
    }
    if (mengandung_nama(nama, "BassBoost") ||
        mengandung_nama(nama, "LoudnessEnhancer") ||
        mengandung_nama(nama, "Virtualizer") ||
        mengandung_nama(nama, "MbcBand") ||
        mengandung_nama(nama, "Limiter") ||
        mengandung_nama(nama, "Visualizer"))
        jumlah_efek_rantai++;
    if (strcmp(nama, "android/widget/FrameLayout") == 0)
        akar_tiruan = o;
    if (mengandung_nama(nama, "SurfaceView"))
        permukaan_tiruan = o;
    if (metode && mengandung_nama(nama, "DynamicsProcessing$EqBand")) {
        va_start(ap, metode);
        (void)va_arg(ap, int);
        (void)va_arg(ap, double);
        if (jumlah_eq_gain < 128)
            eq_gain_terakhir[jumlah_eq_gain++] = va_arg(ap, double);
        else
            (void)va_arg(ap, double);
        va_end(ap);
    }
    if (metode && mengandung_nama(nama, "DynamicsProcessing$MbcBand")) {
        int aktif, jalur = -1;
        double potong, nilai[10];
        int k;
        va_start(ap, metode);
        aktif = va_arg(ap, int);
        potong = va_arg(ap, double);
        nilai[0] = potong;
        for (k = 1; k < 10; k++) nilai[k] = va_arg(ap, double);
        va_end(ap);
        {
            static int urutan_mbc;
            jalur = urutan_mbc % 5;
            mbc_kanal_terakhir = (urutan_mbc / 5) % 2;
            urutan_mbc++;
        }
        mbc_potong_terakhir[mbc_kanal_terakhir][jalur] = potong;
        mbc_aktif_terakhir[mbc_kanal_terakhir][jalur] = aktif;
        mbc_rasio_terakhir[mbc_kanal_terakhir][jalur] = nilai[3];
        mbc_post_terakhir[mbc_kanal_terakhir][jalur] = nilai[9];
    }
    if (metode && mengandung_nama(nama, "DynamicsProcessing$Limiter")) {
        va_start(ap, metode);
        (void)va_arg(ap, int);
        (void)va_arg(ap, int);
        (void)va_arg(ap, int);
        (void)va_arg(ap, double);
        (void)va_arg(ap, double);
        limiter_rasio_terakhir = va_arg(ap, double);
        limiter_ambang_terakhir = va_arg(ap, double);
        (void)va_arg(ap, double);
        va_end(ap);
    }
    if (metode && mengandung_nama(nama, "LayoutParams")) {
        va_start(ap, metode);
        o->lebar = va_arg(ap, int);
        o->tinggi = va_arg(ap, int);
        va_end(ap);
    }
    return o;
}
static void *mock_get_method(void *env, void *kelas, const char *nama,
                             const char *tanda) {
    MetodeTiruan *m = (MetodeTiruan *)malloc(sizeof(MetodeTiruan));
    (void)env; jumlah_panggilan++;
    /* Nama resmi DynamicsProcessing adalah
     * setPreEqBandByChannelIndex; "setPreEqBand" tidak ada
     * (akar v40: metode null -> semua kanal berubah). */
    if (strcmp(nama, "setPreEqBand") == 0) {
        jumlah_metode_band_salah++;
        eksepsi_tiruan = 1;
        free(m);
        return NULL;
    }
    memset(m, 0, sizeof(*m));
    if (kelas) strcpy(m->kelas, ((ObjekTiruan *)kelas)->nama);
    strcpy(m->nama, nama);
    strcpy(m->tanda, tanda);
    return m;
}
static void *mock_call_object(void *env, void *objek, void *metode, ...) {
    MetodeTiruan *m = (MetodeTiruan *)metode;
    (void)env; (void)objek; jumlah_panggilan++;
    if (!m) return NULL;
    if (harus_gagal(m->kelas, m->nama)) return NULL;
    if (strcmp(m->nama, "getString") == 0) {
        jumlah_baca_simpanan++;
        va_list ap; ObjekTiruan *kunci, *hasil;
        va_start(ap, metode);
        kunci = va_arg(ap, ObjekTiruan *);
        (void)va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (kunci) strcpy(simpanan_kunci_terakhir, kunci->nama);
        hasil = (ObjekTiruan *)calloc(1, sizeof(ObjekTiruan));
        strcpy(hasil->nama, "java/lang/String");
        /* teks simpanan bisa panjang: simpan di keterangan */
        snprintf(hasil->keterangan, sizeof(hasil->keterangan),
                 "%s", simpanan_tiruan);
        return hasil;
    }
    if (strcmp(m->nama, "putString") == 0) {
        va_list ap; ObjekTiruan *kunci, *isi;
        va_start(ap, metode);
        kunci = va_arg(ap, ObjekTiruan *);
        isi = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (kunci) strcpy(simpanan_kunci_terakhir, kunci->nama);
        if (isi) snprintf(simpanan_tiruan,
                          sizeof(simpanan_tiruan), "%s",
                          isi->nama);
        return objek;
    }
    if (strcmp(m->nama, "startForegroundService") == 0) {
        jumlah_start_foreground_service++;
        catat_urutan("startForegroundService");
    }
    if (strcmp(m->nama, "getMediaProjection") == 0)
        catat_urutan("getMediaProjection");
    if (strcmp(m->nama, "addMatchingUsage") == 0)
        catat_urutan("addMatchingUsage");
    if (strcmp(m->nama, "excludeUid") == 0) {
        va_list ap;
        va_start(ap, metode);
        uid_kecuali_terakhir = va_arg(ap, int);
        va_end(ap);
        catat_urutan("excludeUid");
    }
    if (strcmp(m->nama, "setUsage") == 0) {
        va_list ap;
        va_start(ap, metode);
        usage_keluaran_terakhir = va_arg(ap, int);
        va_end(ap);
    }
    if (strcmp(m->nama, "setEncoding") == 0) {
        va_list ap; int enc;
        va_start(ap, metode);
        enc = va_arg(ap, int);
        va_end(ap);
        if (enc >= 0 && enc < 8) encoding_mask |= 1 << enc;
    }
    if (strcmp(m->nama, "build") == 0 &&
        mengandung_nama(m->kelas, "AudioRecord$Builder"))
        catat_urutan("AudioRecord.build");
    if (strcmp(m->nama, "setSampleRate") == 0) {
        va_list ap;
        va_start(ap, metode);
        laju_format_terakhir = va_arg(ap, int);
        va_end(ap);
        if (laju_format_terakhir == 48000) jumlah_format_48000++;
        if (laju_format_terakhir == 44100) jumlah_format_44100++;
    }
    if (strcmp(m->nama, "getAbsolutePath") == 0)
        return objek_baru("");
    if (strcmp(m->nama, "getName") == 0)
        return objek_baru("java.lang.SecurityException");
    if (strcmp(m->nama, "getMessage") == 0)
        return objek_baru("layanan belum foreground (tiruan)");
    if (strcmp(m->nama, "getActivity") == 0 &&
        mengandung_nama(m->kelas, "PendingIntent")) {
        va_list ap;
        va_start(ap, metode);
        (void)va_arg(ap, ObjekTiruan *);
        (void)va_arg(ap, int);
        (void)va_arg(ap, ObjekTiruan *);
        pending_flags_terakhir = va_arg(ap, int);
        va_end(ap);
        jumlah_pending_intent++;
    }
    if (strcmp(m->nama, "getText") == 0) {
        ObjekTiruan *o = (ObjekTiruan *)objek;
        return objek_baru(o ? o->teks : "");
    }
    if (strcmp(m->nama, "toString") == 0) {
        ObjekTiruan *o = (ObjekTiruan *)objek;
        return objek_baru(o ? o->nama : "");
    }
    if (strcmp(m->nama, "addFlags") == 0) {
        va_list ap;
        va_start(ap, metode);
        intent_flags_terakhir = va_arg(ap, int);
        va_end(ap);
    }
    if (strcmp(m->nama, "putExtra") == 0) {
        va_list ap; ObjekTiruan *kunci, *nilai;
        va_start(ap, metode);
        kunci = va_arg(ap, ObjekTiruan *);
        nilai = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (kunci && nilai && strcmp(kunci->nama, "aksi") == 0)
            strcpy(extra_aksi_tiruan, nilai->nama);
        return objek;
    }
    if (strcmp(m->nama, "getIntent") == 0)
        return objek_baru("IntentPanel");
    if (strcmp(m->nama, "getAction") == 0 &&
        mengandung_nama(m->kelas, "Intent"))
        return objek_baru(intent_aksi_tiruan);
    if (strcmp(m->nama, "getStringExtra") == 0) {
        va_list ap; ObjekTiruan *kunci;
        va_start(ap, metode);
        kunci = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (kunci && mengandung_nama(kunci->nama, "PACKAGE_NAME"))
            return objek_baru(paket_panel_tiruan);
        return objek_baru(extra_aksi_tiruan);
    }
    if (strcmp(m->nama, "addAction") == 0) {
        va_list ap; ObjekTiruan *label;
        va_start(ap, metode);
        (void)va_arg(ap, int);
        label = va_arg(ap, ObjekTiruan *);
        (void)va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (label) {
            if (label_aksi_semua[0] == '\0')
                strcpy(label_aksi_notif, label->nama);
            strcat(label_aksi_semua, "|");
            strcat(label_aksi_semua, label->nama);
        }
        jumlah_add_action++;
        return objek;
    }
    if (strcmp(m->nama, "setContentTitle") == 0 ||
        strcmp(m->nama, "setContentText") == 0) {
        va_list ap;
        ObjekTiruan *arg;
        va_start(ap, metode);
        arg = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (arg && strcmp(m->nama, "setContentTitle") == 0) {
            strcpy(judul_notifikasi, arg->nama);
            label_aksi_semua[0] = '\0';
            label_aksi_notif[0] = '\0';
        }
        if (arg && strcmp(m->nama, "setContentText") == 0)
            strcpy(teks_notifikasi, arg->nama);
    }
    return objek_baru(m->nama);
}
static int mock_call_int(void *env, void *objek, void *metode, ...) {
    MetodeTiruan *m = (MetodeTiruan *)metode;
    ObjekTiruan *o = (ObjekTiruan *)objek;
    (void)env; jumlah_panggilan++;
    if (!m) return 0;
    if (o && mengandung_nama(o->nama, "Visualizer") &&
        mengandung_nama(m->kelas, "AudioEffect"))
        jumlah_visualizer_metode_salah++;
    if (strcmp(m->nama, "checkSelfPermission") == 0) {
        va_list ap; ObjekTiruan *izin;
        va_start(ap, metode);
        izin = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (izin && mengandung_nama(izin->nama, "RECORD_AUDIO"))
            return izin_rekam_diberikan ? 0 : -1;
        if (izin && mengandung_nama(izin->nama, "POST_NOTIFICATIONS"))
            return izin_notif_diberikan ? 0 : -1;
        return -1;
    }
    if (strcmp(m->nama, "getIntExtra") == 0) {
        va_list ap; ObjekTiruan *kunci;
        va_start(ap, metode);
        kunci = va_arg(ap, ObjekTiruan *);
        va_end(ap);
        if (kunci && mengandung_nama(kunci->nama, "AUDIO_SESSION"))
            return sesi_panel_tiruan;
        return 0;
    }
    if (strcmp(m->nama, "getActionMasked") == 0) return aksi_sentuh;
    if (strcmp(m->nama, "getChannelCount") == 0) return 2;
    if (strcmp(m->nama, "getId") == 0) return o ? o->id : -1;
    if (strcmp(m->nama, "getDecayTime") == 0)
        return gema_decay_terakhir;
    if (strcmp(m->nama, "getLeft") == 0) return o ? o->x : 0;
    if (strcmp(m->nama, "getTop") == 0) return o ? o->y : 0;
    if (harus_gagal(m->kelas, m->nama)) return -1;
    if (strcmp(m->nama, "getMinBufferSize") == 0) {
        va_list ap;
        int laju;
        va_start(ap, metode);
        laju = va_arg(ap, int);
        (void)va_arg(ap, int);
        (void)va_arg(ap, int);
        va_end(ap);
        if (simulasi_min_gagal_48000 && laju == 48000)
            return -2; /* ERROR_BAD_VALUE */
        return laju == 44100 ? 3528 : 3840;
    }
    if (strcmp(m->nama, "getState") == 0) {
        if (simulasi_state_gagal_48000 &&
            laju_format_terakhir == 48000 &&
            mengandung_nama(m->kelas, "AudioRecord"))
            return 0; /* STATE_UNINITIALIZED */
        return 1;
    }
    if (strcmp(m->nama, "getPlayState") == 0) {
        jumlah_get_play_state++;
        return putar_berjalan ? 3 : 1;
    }
    if (strcmp(m->nama, "getPlaybackState") == 0) {
        jumlah_get_playback_state_salah++;
        return 3;
    }
    if (strcmp(m->nama, "getRecordingState") == 0)
        return rekam_berhenti ? 1 : 3;
    if (strcmp(m->nama, "getStreamVolume") == 0) {
        va_list ap; int aliran;
        va_start(ap, metode); aliran = va_arg(ap, int); va_end(ap);
        return aliran == 10 ? volume_akses_tiruan : volume_tiruan;
    }
    if (strcmp(m->nama, "getStreamMaxVolume") == 0) {
        va_list ap; int aliran;
        va_start(ap, metode); aliran = va_arg(ap, int); va_end(ap);
        return aliran == 10 ? 10 : 15;
    }
    if (strcmp(m->nama, "read") == 0) {
        short *pcm = (short *)mock_buffer;
        int i;
        jumlah_baca_audio++;
        for (i = 0; i < 2048; i++) pcm[i] = (i % 32 < 16) ? 12000 : -12000;
        return rekam_berhenti ? -1 : 4096;
    }
    if (strcmp(m->nama, "myUid") == 0) return 12345;
    if (strcmp(m->nama, "write") == 0) {
        /* Keluaran v33 PCM16 aksesibilitas (jalur v30). */
        short *pcm = (short *)mock_buffer;
        int i; float puncak = 0.0f;
        va_list ap; int byte;
        va_start(ap, metode);
        (void)va_arg(ap, ObjekTiruan *);
        byte = va_arg(ap, int);
        va_end(ap);
        jumlah_tulis_audio++;
        for (i = 0; i < byte / 2 && i < 2048; i++) {
            float v = (pcm[i] < 0 ? -pcm[i] : pcm[i]) / 32768.0f;
            if (v > puncak) puncak = v;
        }
        puncak_tulis_terakhir = (int)(puncak * 1000.0f);
        return byte;
    }
    return 0;
}
static float mock_call_float(void *env, void *objek, void *metode, ...) {
    MetodeTiruan *m = (MetodeTiruan *)metode;
    (void)env; (void)objek; jumlah_panggilan++;
    if (m && strcmp(m->nama, "getStreamVolumeDb") == 0) {
        va_list ap; int aliran, indeks;
        va_start(ap, metode);
        aliran = va_arg(ap, int);
        indeks = va_arg(ap, int);
        (void)va_arg(ap, int);
        va_end(ap);
        /* Kurva tiruan musik umum: 15 indeks, maks 0 dB,
         * tiap langkah 3,2 dB. Aksesibilitas tidak disentuh
         * v32 sama sekali. */
        return aliran == 10 ? -42.0f + 3.0f * indeks
                            : -48.0f + 3.2f * indeks;
    }
    if (m && strcmp(m->nama, "getX") == 0) return sentuh_x;
    if (m && strcmp(m->nama, "getY") == 0) return sentuh_y;
    return 0.0f;
}
static void mock_call_void(void *env, void *objek, void *metode, ...) {
    MetodeTiruan *m = (MetodeTiruan *)metode;
    ObjekTiruan *o = (ObjekTiruan *)objek;
    va_list ap;
    (void)env; jumlah_panggilan++;
    if (!m || !o) return;
    if (mengandung_nama(o->nama, "Visualizer") &&
        mengandung_nama(m->kelas, "AudioEffect"))
        jumlah_visualizer_metode_salah++;
    if (harus_gagal(m->kelas, m->nama)) return;
    if (strcmp(m->nama, "startRecording") == 0 &&
        simulasi_start_gagal_48000 &&
        laju_format_terakhir == 48000) {
        simulasi_start_gagal_48000 = 0;
        eksepsi_tiruan = 1;
        catat_urutan("startRecording");
        return;
    }
    if (strcmp(m->nama, "requestPermissions") == 0) {
        va_list ap2; ObjekTiruan *daftar; int kode;
        va_start(ap2, metode);
        daftar = va_arg(ap2, ObjekTiruan *);
        kode = va_arg(ap2, int);
        va_end(ap2);
        if (jumlah_permintaan_izin < 32) {
            char *tujuan = permintaan_izin_log[jumlah_permintaan_izin++];
            int i;
            tujuan[0] = '\0';
            for (i = 0; daftar && i < daftar->jumlah_elemen; i++) {
                strcat(tujuan, daftar->elemen[i]);
                strcat(tujuan, " ");
            }
            {
                char kode_teks[32];
                int j = 0, k = kode;
                kode_teks[j++] = '#';
                if (k >= 1000) kode_teks[j++] = '0' + k / 1000;
                kode_teks[j++] = '0' + (k / 100) % 10;
                kode_teks[j++] = '0' + (k / 10) % 10;
                kode_teks[j++] = '0' + k % 10;
                kode_teks[j] = '\0';
                strcat(tujuan, kode_teks);
            }
        }
        return;
    }
    if (strcmp(m->nama, "startActivityForResult") == 0) {
        va_list ap2;
        va_start(ap2, metode);
        (void)va_arg(ap2, ObjekTiruan *);
        kode_dialog_terakhir = va_arg(ap2, int);
        va_end(ap2);
        jumlah_dialog_layar++;
        return;
    }
    if (strcmp(m->nama, "startForeground") == 0) {
        jumlah_start_foreground++;
        catat_urutan("startForeground");
    }
    if (strcmp(m->nama, "registerCallback") == 0)
        catat_urutan("registerCallback");
    if (strcmp(m->nama, "startRecording") == 0)
        catat_urutan("startRecording");
    if (strcmp(m->nama, "play") == 0 &&
        mengandung_nama(m->kelas, "AudioTrack"))
        catat_urutan("AudioTrack.play");
    if (strcmp(m->nama, "stopSelf") == 0) jumlah_stop_self++;
    if (strcmp(m->nama, "stop") == 0 &&
        mengandung_nama(m->kelas, "AudioRecord"))
        rekam_berhenti = 1;
    if (strcmp(m->nama, "play") == 0 &&
        mengandung_nama(m->kelas, "AudioTrack"))
        putar_berjalan = 1;
    if ((strcmp(m->nama, "pause") == 0 ||
         strcmp(m->nama, "stop") == 0) &&
        mengandung_nama(m->kelas, "AudioTrack"))
        putar_berjalan = 0;
    if (strcmp(m->nama, "startRecording") == 0) rekam_berhenti = 0;
    va_start(ap, metode);
    if (strcmp(m->nama, "startForeground") == 0) {
        id_foreground_terakhir = va_arg(ap, int);
        (void)va_arg(ap, ObjekTiruan *);
        if (mengandung_nama(m->tanda, "Notification;I"))
            tipe_foreground_terakhir = va_arg(ap, int);
    } else if (strcmp(m->nama, "stopForeground") == 0) {
        jumlah_stop_foreground++;
        (void)va_arg(ap, int);
    } else if (strcmp(m->nama, "notify") == 0) {
        jumlah_notify++;
        (void)va_arg(ap, int);
        (void)va_arg(ap, ObjekTiruan *);
    } else if (strcmp(m->nama, "setImportantForAccessibility") == 0) {
        o->penting_akses = va_arg(ap, int);
    } else if (strcmp(m->nama, "setLabelFor") == 0) {
        o->label_untuk = va_arg(ap, int);
    } else if (strcmp(m->nama, "setScreenReaderFocusable") == 0) {
        o->fokus_pembaca = va_arg(ap, int);
    } else if (strcmp(m->nama, "setStreamVolume") == 0) {
        int aliran = va_arg(ap, int);
        int nilai = va_arg(ap, int);
        if (aliran == 10) volume_akses_tiruan = nilai;
        else if (!(tolak_redam_tiruan &&
                   nilai != volume_tiruan)) {
            volume_tiruan = nilai;
            if (nilai > 0) musik_bisu_tiruan = 0;
        }
    } else if (strcmp(m->nama, "adjustStreamVolume") == 0) {
        int aliran = va_arg(ap, int);
        int arah = va_arg(ap, int);
        int bendera = va_arg(ap, int);
        if (bendera & 1) { /* FLAG_SHOW_UI */
            jumlah_panel_volume++;
            panel_aliran_terakhir = aliran;
        }
        if (arah == -100 && !tolak_redam_tiruan)
            musik_bisu_tiruan = 1;
        if (arah == 100) musik_bisu_tiruan = 0;
    } else if (strcmp(m->nama, "setStreamMute") == 0) {
        (void)va_arg(ap, int);
        if (!tolak_redam_tiruan)
            musik_bisu_tiruan = va_arg(ap, int);
        else (void)va_arg(ap, int);
    } else if (strcmp(m->nama, "setCurrentVolume") == 0) {
        volume_penyedia_tiruan = va_arg(ap, int);
    } else if (strcmp(m->nama, "setPlaybackToRemote") == 0) {
        jumlah_sesi_remote++;
        (void)va_arg(ap, ObjekTiruan *);
    } else if (strcmp(m->nama, "setVolumeControlStream") == 0) {
        aliran_tombol_volume = va_arg(ap, int);
    } else
    if (strcmp(m->nama, "setPreset") == 0) {
        gema_decay_terakhir = va_arg(ap, int);
        gema_room_terakhir = gema_decay_terakhir;
    } else
    if (mengandung_nama(m->kelas, "PresetReverb") &&
        (strcmp(m->nama, "setRoomLevel") == 0 ||
         strcmp(m->nama, "setReverbLevel") == 0 ||
         strcmp(m->nama, "setReflectionsLevel") == 0 ||
         strcmp(m->nama, "setDecayTime") == 0)) {
        int nilai = va_arg(ap, int);
        if (strcmp(m->nama, "setRoomLevel") == 0)
            gema_room_terakhir = nilai;
        if (strcmp(m->nama, "setReverbLevel") == 0)
            gema_reverb_terakhir = nilai;
        if (strcmp(m->nama, "setReflectionsLevel") == 0)
            gema_reflections_terakhir = nilai;
        if (strcmp(m->nama, "setDecayTime") == 0)
            gema_decay_terakhir = nilai;
    } else
    if (strcmp(m->nama, "setStrength") == 0 &&
        mengandung_nama(m->kelas, "BassBoost"))
        bassboost_strength_terakhir = va_arg(ap, int);
    else if (strcmp(m->nama, "setInputGainAllChannelsTo") == 0) {
        input_gain_terakhir = va_arg(ap, double);
        jumlah_eq_gain = 0;
    }
    else if (strcmp(m->nama, "setInputGainbyChannel") == 0) {
        int kanal = va_arg(ap, int);
        input_gain_terakhir = va_arg(ap, double);
        if (kanal >= 0 && kanal < 2)
            input_gain_kanal[kanal] = input_gain_terakhir;
        if (kanal == 0) jumlah_eq_gain = 0;
    }
    else if (strcmp(m->nama, "setPreEqBandByChannelIndex") == 0) {
        (void)va_arg(ap, int); (void)va_arg(ap, int);
        (void)va_arg(ap, ObjekTiruan *);
        jumlah_set_band_per_kanal++;
    }
    else if (strcmp(m->nama, "setPreEqBandAllChannelsTo") == 0) {
        (void)va_arg(ap, int); (void)va_arg(ap, ObjekTiruan *);
        jumlah_set_band_semua_kanal++;
    }
    else if (strcmp(m->nama, "setId") == 0) o->id = va_arg(ap, int);
    else if (strcmp(m->nama, "setVisibility") == 0)
        o->visibility = va_arg(ap, int);
    else if (strcmp(m->nama, "setProgress") == 0)
        o->progress = va_arg(ap, int);
    else if (strcmp(m->nama, "setInputType") == 0)
        o->input_type = va_arg(ap, int);
    else if (strcmp(m->nama, "setImeOptions") == 0)
        o->ime_options = va_arg(ap, int);
    else if (strcmp(m->nama, "addTextChangedListener") == 0) {
        (void)va_arg(ap, ObjekTiruan *);
        o->pendengar_teks++;
    } else if (strcmp(m->nama, "setOnFocusChangeListener") == 0) {
        (void)va_arg(ap, ObjekTiruan *);
        o->pendengar_fokus++;
    } else if (strcmp(m->nama, "setHint") == 0) {
        ObjekTiruan *arg = va_arg(ap, ObjekTiruan *);
        if (arg) strcpy(o->petunjuk, arg->nama);
    } else if (strcmp(m->nama, "setSelection") == 0)
        (void)va_arg(ap, int);
    else if (strcmp(m->nama, "setMax") == 0) o->maks = va_arg(ap, int);
    else if (strcmp(m->nama, "setText") == 0) {
        ObjekTiruan *arg = va_arg(ap, ObjekTiruan *);
        if (arg) strcpy(o->teks, arg->nama);
    } else if (strcmp(m->nama, "setContentDescription") == 0) {
        ObjekTiruan *arg = va_arg(ap, ObjekTiruan *);
        if (arg) strcpy(o->keterangan, arg->nama);
    } else if (strcmp(m->nama, "announceForAccessibility") == 0) {
        ObjekTiruan *arg = va_arg(ap, ObjekTiruan *);
        if (arg) {
            strcpy(pengumuman_terakhir, arg->nama);
            if (jumlah_pengumuman < 256)
                strcpy(pengumuman_log[jumlah_pengumuman++],
                       arg->nama);
        }
    } else if (strcmp(m->nama, "addView") == 0) {
        ObjekTiruan *anak = va_arg(ap, ObjekTiruan *);
        ObjekTiruan *params = va_arg(ap, ObjekTiruan *);
        o->jumlah_anak++;
        if (anak && jumlah_urutan_anak < 256)
            strcpy(urutan_anak[jumlah_urutan_anak++], anak->nama);
        if (anak && params) {
            anak->x = params->x; anak->y = params->y;
            anak->lebar = params->lebar; anak->tinggi = params->tinggi;
        }
    } else if (strcmp(m->nama, "setLayoutParams") == 0) {
        ObjekTiruan *params = va_arg(ap, ObjekTiruan *);
        if (params) {
            o->x = params->x; o->y = params->y;
            o->lebar = params->lebar; o->tinggi = params->tinggi;
        }
    } else if (strcmp(m->nama, "setMargins") == 0) {
        o->x = va_arg(ap, int);
        o->y = va_arg(ap, int);
    }
    va_end(ap);
}
static const char *mock_get_string_chars(void *env, void *teks,
                                         unsigned char *salin) {
    (void)env; (void)salin;
    return teks ? ((ObjekTiruan *)teks)->nama : "";
}
static void mock_release_string_chars(void *env, void *teks,
                                      const char *chars) {
    (void)env; (void)teks; (void)chars;
}
static unsigned char mock_call_boolean(void *env, void *o, void *metode,
                                       ...) {
    MetodeTiruan *m = (MetodeTiruan *)metode;
    (void)env; (void)o; jumlah_panggilan++;
    if (!m) return 0;
    if (harus_gagal(m->kelas, m->nama)) return 0;
    if (strcmp(m->nama, "isFocused") == 0) return 0;
    if (strcmp(m->nama, "isStreamMute") == 0)
        return musik_bisu_tiruan ? 1 : 0;
    if (strcmp(m->nama, "post") == 0) jumlah_post_sinkron++;
    if (strcmp(m->nama, "postDelayed") == 0) {
        va_list ap;
        va_start(ap, metode);
        (void)va_arg(ap, ObjekTiruan *);
        tunda_ms_terakhir = va_arg(ap, long long);
        va_end(ap);
        jumlah_tunda++;
    }
    return 1;
}
static short mock_call_short(void *env, void *o, void *m_v, ...) {
    MetodeTiruan *m = (MetodeTiruan *)m_v;
    (void)env; (void)o; jumlah_panggilan++;
    if (m && harus_gagal(m->kelas, m->nama)) return 0;
    if (m && strcmp(m->nama, "getRoomLevel") == 0)
        return (short)gema_room_terakhir;
    if (m && strcmp(m->nama, "getReverbLevel") == 0)
        return (short)gema_reverb_terakhir;
    if (m && strcmp(m->nama, "getPreset") == 0)
        return (short)gema_decay_terakhir;
    return 0;
}
static int mock_get_static_int_field(void *env, void *kelas, void *field) {
    (void)env; (void)kelas; (void)field;
    return 34; /* SDK_INT */
}
static void *mock_new_string(void *env, const char *teks) {
    (void)env; return objek_baru(teks);
}
static void *mock_new_object_array(void *env, int n, void *kelas,
                                   void *awal) {
    ObjekTiruan *o;
    (void)env; (void)kelas; (void)awal;
    o = objek_baru("array");
    o->jumlah_elemen = n < 4 ? n : 4;
    return o;
}
static void mock_set_array_element(void *env, void *arr, int i, void *v) {
    ObjekTiruan *a = (ObjekTiruan *)arr;
    ObjekTiruan *nilai = (ObjekTiruan *)v;
    (void)env;
    if (a && nilai && i >= 0 && i < 4)
        strcpy(a->elemen[i], nilai->nama);
}
static int mock_register_natives(void *env, void *kelas,
                                 const void *metode, int jumlah) {
    (void)env; (void)kelas; (void)metode;
    jumlah_register_natives += jumlah;
    return 0;
}
static int mock_get_java_vm(void *env, void **vm) {
    (void)env; *vm = &vm_tiruan; return 0;
}
static void *mock_direct_buffer(void *env, void *objek) {
    (void)env; (void)objek; return mock_buffer;
}
static int mock_get_env(void *vm, void **env, int versi) {
    (void)vm; (void)versi; *env = &env_tiruan; return 0;
}
static int mock_attach(void *vm, void **env, void *args) {
    (void)vm; (void)args; *env = &env_tiruan; return 0;
}
static int mock_detach(void *vm) { (void)vm; return 0; }

static signed char fft_tiruan[512];
static int fft_mode_cerdas; /* 0 spektrum, 1 DJ, 2 Pop */
static void *mock_new_byte_array(void *env, int len) {
    (void)env; (void)len; jumlah_panggilan++;
    memset(fft_tiruan, 0, sizeof(fft_tiruan));
    if (fft_mode_cerdas != 3)
        fft_tiruan[24] = 100; /* bin ~12 = 1 kHz kuat */
    if (fft_mode_cerdas == 1) {
        int b;
        fft_tiruan[2] = 120;
        fft_tiruan[4] = 60; fft_tiruan[6] = 60;
        for (b = 4; b < 12; b++) fft_tiruan[b * 2] = 30;
        for (b = 12; b < 47; b++) fft_tiruan[b * 2] = 35;
        for (b = 47; b < 140; b++) fft_tiruan[b * 2] = 90;
    } else if (fft_mode_cerdas == 2) {
        int b;
        fft_tiruan[2] = 30;
        fft_tiruan[4] = 40; fft_tiruan[6] = 40;
        for (b = 4; b < 12; b++) fft_tiruan[b * 2] = 50;
        for (b = 12; b < 47; b++) fft_tiruan[b * 2] = 110;
        for (b = 47; b < 140; b++) fft_tiruan[b * 2] = 60;
    }
    return objek_baru("byte[]");
}
static signed char *mock_get_byte_array(void *env, void *arr,
                                        unsigned char *copy) {
    (void)env; (void)arr; (void)copy;
    return fft_mode_cerdas == 4 ? NULL : fft_tiruan;
}
static int mock_get_array_length(void *env, void *arr) {
    (void)env; (void)arr; return 512;
}
static void mock_release_byte_array(void *env, void *arr,
                                    signed char *data, int mode) {
    (void)env; (void)arr; (void)data; (void)mode;
}
static void siapkan_tabel(void) {
    memset(tabel_jni_tiruan, 0, sizeof(tabel_jni_tiruan));
    memset(tabel_vm_tiruan, 0, sizeof(tabel_vm_tiruan));
    tabel_jni_tiruan[6] = (void *)mock_find_class;
    tabel_jni_tiruan[15] = (void *)mock_exception_occurred;
    tabel_jni_tiruan[17] = (void *)mock_exception_clear;
    tabel_jni_tiruan[21] = (void *)mock_global_ref;
    tabel_jni_tiruan[22] = (void *)mock_void1;
    tabel_jni_tiruan[23] = (void *)mock_void1;
    tabel_jni_tiruan[28] = (void *)mock_new_object;
    tabel_jni_tiruan[31] = (void *)mock_get_object_class;
    tabel_jni_tiruan[33] = (void *)mock_get_method;
    tabel_jni_tiruan[34] = (void *)mock_call_object;
    tabel_jni_tiruan[37] = (void *)mock_call_boolean;
    tabel_jni_tiruan[46] = (void *)mock_call_short;
    tabel_jni_tiruan[49] = (void *)mock_call_int;
    tabel_jni_tiruan[55] = (void *)mock_call_float;
    tabel_jni_tiruan[61] = (void *)mock_call_void;
    tabel_jni_tiruan[113] = (void *)mock_get_method;
    tabel_jni_tiruan[114] = (void *)mock_call_object;
    tabel_jni_tiruan[129] = (void *)mock_call_int;
    tabel_jni_tiruan[144] = (void *)mock_get_method;
    tabel_jni_tiruan[150] = (void *)mock_get_static_int_field;
    tabel_jni_tiruan[25] = (void *)mock_global_ref;
    tabel_jni_tiruan[167] = (void *)mock_new_string;
    tabel_jni_tiruan[169] = (void *)mock_get_string_chars;
    tabel_jni_tiruan[170] = (void *)mock_release_string_chars;
    tabel_jni_tiruan[171] = (void *)mock_get_array_length;
    tabel_jni_tiruan[172] = (void *)mock_new_object_array;
    tabel_jni_tiruan[174] = (void *)mock_set_array_element;
    tabel_jni_tiruan[215] = (void *)mock_register_natives;
    tabel_jni_tiruan[219] = (void *)mock_get_java_vm;
    tabel_jni_tiruan[230] = (void *)mock_direct_buffer;
    tabel_jni_tiruan[176] = (void *)mock_new_byte_array;
    tabel_jni_tiruan[184] = (void *)mock_get_byte_array;
    tabel_jni_tiruan[192] = (void *)mock_release_byte_array;
    tabel_vm_tiruan[4] = (void *)mock_attach;
    tabel_vm_tiruan[5] = (void *)mock_detach;
    tabel_vm_tiruan[6] = (void *)mock_get_env;
}

/* ---- stub Android native ---- */
static unsigned int piksel_tiruan[1080 * 2400];
static int frame_diposting;
static long piksel_berwarna;

typedef struct {
    int width, height, stride, format;
    void *bits;
    unsigned int reserved[6];
} PenyanggaTiruan;

void ANativeWindow_acquire(void *j) { (void)j; }
void ANativeWindow_release(void *j) { (void)j; }
int ANativeWindow_setBuffersGeometry(void *j, int w, int h, int f) {
    (void)j; (void)w; (void)h; (void)f; return 0;
}
int ANativeWindow_lock(void *j, PenyanggaTiruan *p, void *batas) {
    (void)j; (void)batas;
    p->width = 1080; p->height = 2400; p->stride = 1080;
    p->format = 1; p->bits = piksel_tiruan;
    return 0;
}
int ANativeWindow_unlockAndPost(void *j) {
    long i;
    (void)j;
    frame_diposting++;
    piksel_berwarna = 0;
    for (i = 0; i < 1080L * 2400L; i++)
        if (piksel_tiruan[i] != 0 && piksel_tiruan[i] != 0xff000000u)
            piksel_berwarna++;
    return 0;
}
int ANativeWindow_getWidth(void *j) { (void)j; return 1080; }
int ANativeWindow_getHeight(void *j) { (void)j; return 2400; }
void *ANativeWindow_fromSurface(void *env, void *surface) {
    (void)env; (void)surface;
    return (void *)piksel_tiruan; /* penunjuk jendela dummy */
}
void *AAssetManager_fromJava(void *env, void *manager) {
    (void)env; return manager;
}

typedef struct {
    unsigned char *data;
    long panjang;
    long posisi;
} AsetTiruan;

static const char *jalur_nbc = "../dist/equalizer.nbc";

void *AAssetManager_open(void *manager, const char *nama, int mode) {
    void *f;
    AsetTiruan *aset;
    (void)manager; (void)nama; (void)mode;
    f = fopen(jalur_nbc, "rb");
    if (!f) return NULL;
    fseek(f, 0, 2);
    aset = (AsetTiruan *)malloc(sizeof(AsetTiruan));
    aset->panjang = ftell(f);
    fseek(f, 0, 0);
    aset->data = (unsigned char *)malloc((size_t)aset->panjang);
    aset->posisi = 0;
    if (fread(aset->data, 1, (size_t)aset->panjang, f)
            != (size_t)aset->panjang) {
        fclose(f);
        return NULL;
    }
    fclose(f);
    return aset;
}
int AAsset_read(void *aset_v, void *buf, size_t jumlah) {
    AsetTiruan *aset = (AsetTiruan *)aset_v;
    long sisa = aset->panjang - aset->posisi;
    if (sisa <= 0) return 0;
    if ((long)jumlah > sisa) jumlah = (size_t)sisa;
    memcpy(buf, aset->data + aset->posisi, jumlah);
    aset->posisi += (long)jumlah;
    return (int)jumlah;
}
long AAsset_getLength(void *aset_v) {
    return ((AsetTiruan *)aset_v)->panjang;
}
void AAsset_close(void *aset_v) {
    AsetTiruan *aset = (AsetTiruan *)aset_v;
    free(aset->data);
    free(aset);
}

void *ALooper_prepare(int pilihan) { (void)pilihan; return objek_baru("looper"); }
int ALooper_pollOnce(int batas, int *fd, int *peristiwa, void **data) {
    (void)batas; (void)fd; (void)peristiwa; (void)data;
    return -1;
}
void ALooper_wake(void *looper) { (void)looper; }
void AInputQueue_attachLooper(void *a, void *l, int i, void *c, void *d) {
    (void)a; (void)l; (void)i; (void)c; (void)d;
}
void AInputQueue_detachLooper(void *a) { (void)a; }
int AInputQueue_getEvent(void *a, void **e) { (void)a; (void)e; return -1; }
int AInputQueue_preDispatchEvent(void *a, void *e) {
    (void)a; (void)e; return 0;
}
void AInputQueue_finishEvent(void *a, void *e, int ditangani) {
    (void)a; (void)e; (void)ditangani;
}
int AInputEvent_getType(const void *e) { (void)e; return 2; }
int AMotionEvent_getAction(const void *e) { (void)e; return aksi_sentuh; }
float AMotionEvent_getX(const void *e, unsigned long i) {
    (void)e; (void)i; return sentuh_x;
}
float AMotionEvent_getY(const void *e, unsigned long i) {
    (void)e; (void)i; return sentuh_y;
}

int __android_log_print(int prioritas, const char *tag,
                        const char *format, ...) {
    va_list ap;
    (void)prioritas;
    printf("[%s] ", tag);
    va_start(ap, format);
    vfprintf(stderr, format, ap);
    va_end(ap);
    printf("\n");
    return 0;
}

/* ---- simbol runtime yang diuji ---- */
int JNI_OnLoad(void *vm, void *cadangan);
void Java_id_pla_ujitoko_MainActivity_nativeMulai(void *env, void *thiz);
void Java_id_pla_ujitoko_MainActivity_nativeHancur(void *env, void *thiz);
unsigned char Java_id_pla_ujitoko_MainActivity_nativeKembali(
    void *env, void *thiz);
void Java_id_pla_ujitoko_PendengarPermukaan_nativeDibuat(
    void *env, void *thiz, void *holder);
void Java_id_pla_ujitoko_PendengarPermukaan_nativeBerubah(
    void *env, void *thiz, void *holder, int format, int w, int h);
void Java_id_pla_ujitoko_PendengarKlik_nativeKlik(
    void *env, void *thiz, void *view);
void Java_id_pla_ujitoko_PendengarSinkron_nativeSinkron(
    void *env, void *thiz);
void Java_id_pla_ujitoko_PenerimaAksi_nativeAksiNotifikasi(
    void *env, void *thiz, void *konteks, void *intent);

static int mengandung(const char *teks, const char *cari) {
    int i, j;
    for (i = 0; teks[i]; i++) {
        for (j = 0; cari[j] && teks[i + j] == cari[j]; j++) ;
        if (!cari[j]) return 1;
    }
    return 0;
}
static int tombol_terlihat(void) {
    int i, n = 0;
    for (i = 0; i < jumlah_tombol_dibuat; i++)
        if (tombol_tiruan[i]->visibility == 0) n++;
    return n;
}
static void cetak_tombol(const char *tahap) {
    int i;
    printf("== %s: %d tombol terlihat ==\n", tahap, tombol_terlihat());
    for (i = 0; i < jumlah_tombol_dibuat; i++)
        if (tombol_tiruan[i]->visibility == 0)
            printf("  [%d] %s\n", i, tombol_tiruan[i]->teks);
    printf("  pengumuman: %s\n", pengumuman_terakhir);
}
static int cari_tombol(const char *cari) {
    int i;
    for (i = 0; i < jumlah_tombol_dibuat; i++)
        if (tombol_tiruan[i]->visibility == 0 &&
            mengandung(tombol_tiruan[i]->teks, cari))
            return i;
    return -1;
}
static void klik(int i) {
    Java_id_pla_ujitoko_PendengarKlik_nativeKlik(
        &env_tiruan, objek_baru("PendengarKlik"), tombol_tiruan[i]);
    Java_id_pla_ujitoko_PendengarSinkron_nativeSinkron(
        &env_tiruan, objek_baru("PendengarSinkron"));
}

int main(int argc, char **argv) {
    void *aktivitas, *holder;
    int i;
    if (argc > 1) jalur_nbc = argv[1];
    siapkan_tabel();
    memset(piksel_tiruan, 0, sizeof(piksel_tiruan));
    if (JNI_OnLoad(&vm_tiruan, NULL) != 0x00010006) {
        printf("GAGAL: JNI_OnLoad versi salah\n");
        return 1;
    }
    aktivitas = objek_baru("MainActivity");
    holder = objek_baru("SurfaceHolder");
    Java_id_pla_ujitoko_MainActivity_nativeMulai(&env_tiruan, aktivitas);
    Java_id_pla_ujitoko_PendengarPermukaan_nativeDibuat(
        &env_tiruan, objek_baru("PendengarPermukaan"), holder);
    Java_id_pla_ujitoko_PendengarPermukaan_nativeBerubah(
        &env_tiruan, objek_baru("PendengarPermukaan"), holder, 1,
        1080, 2400);
    Java_id_pla_ujitoko_PendengarSinkron_nativeSinkron(
        &env_tiruan, objek_baru("PendengarSinkron"));
    cetak_tombol("awal");
    printf("Button=%d keterangan=%d EditText=%d anak akar=%d\n",
           jumlah_tombol_dibuat, jumlah_keterangan_dibuat,
           jumlah_kolom_dibuat,
           akar_tiruan ? akar_tiruan->jumlah_anak : -1);
    if (jumlah_kolom_dibuat != 0) {
        printf("GAGAL: varian toko masih membuat EditText\n");
        return 1;
    }
    i = cari_tombol("Alat Bantu");
    if (i < 0) {
        printf("GAGAL: kelompok Alat Bantu tidak tampil\n");
        return 1;
    }
    klik(i);
    cetak_tombol("kelompok Alat Bantu");
    i = cari_tombol("PLA Manager");
    if (i < 0) {
        printf("GAGAL: PLA Manager tidak tampil di kelompok\n");
        return 1;
    }
    klik(i);
    cetak_tombol("rincian PLA Manager");
    if (cari_tombol("Instal aplikasi") < 0 &&
        cari_tombol("Perbarui aplikasi") < 0 &&
        cari_tombol("Buka") < 0) {
        printf("GAGAL: tombol Instal/Perbarui/Buka tidak ada\n");
        return 1;
    }
    if (!Java_id_pla_ujitoko_MainActivity_nativeKembali(
            &env_tiruan, aktivitas)) {
        printf("GAGAL: kembali dari rincian tidak ditangani\n");
        return 1;
    }
    Java_id_pla_ujitoko_PendengarSinkron_nativeSinkron(
        &env_tiruan, objek_baru("PendengarSinkron"));
    cetak_tombol("sesudah kembali");
    if (!Java_id_pla_ujitoko_MainActivity_nativeKembali(
            &env_tiruan, aktivitas)) {
        printf("GAGAL: kembali ke beranda tidak ditangani\n");
        return 1;
    }
    Java_id_pla_ujitoko_PendengarSinkron_nativeSinkron(
        &env_tiruan, objek_baru("PendengarSinkron"));
    cetak_tombol("beranda lagi");
    i = cari_tombol("Segarkan");
    if (i < 0) {
        printf("GAGAL: tombol Segarkan tidak ada di beranda\n");
        return 1;
    }
    if (i >= 0) {
        klik(i);
        cetak_tombol("sesudah Segarkan (internet tiruan gagal)");
        if (cari_tombol("Alat Bantu") < 0 &&
            cari_tombol("PLA Manager") < 0) {
            printf("GAGAL: katalog hilang sesudah Segarkan gagal\n");
            return 1;
        }
    }
    Java_id_pla_ujitoko_PenerimaAksi_nativeAksiNotifikasi(
        &env_tiruan, objek_baru("PenerimaAksi"), aktivitas,
        objek_baru("Intent"));
    Java_id_pla_ujitoko_MainActivity_nativeHancur(&env_tiruan,
                                                  aktivitas);
    printf("UJI TOKO LULUS\n");
    return 0;
}
