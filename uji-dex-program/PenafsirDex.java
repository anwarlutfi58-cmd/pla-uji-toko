// Penafsir DEX subset untuk bukti backend Nusantara ke DEX
// di komputer. Berkas .dex hasil backend dibaca apa adanya
// (tabel, code_item, tries/handlers) lalu instruksinya
// dijalankan di JVM; kelas pustaka Java asli dipakai lewat
// refleksi, kelas hasil backend (Program, Bantu, Teks,
// Lempar, Jembatan) ditafsirkan dari DEX itu sendiri.
// Ini bukan ART dan bukan bukti jalan di HP; buktinya
// adalah keluaran program yang sama dibandingkan dengan
// VM C / bukti tahap sebelumnya.
//
// Pakai: java PenafsirDex berkas.dex KelasAwal... --utama
// KelasAwal dipanggil __awal() berurutan, lalu Program.utama().
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class PenafsirDex {
    static class Objek {
        String kelas;
        HashMap<String, Object> bidang = new HashMap<>();
        Objek(String kelas) { this.kelas = kelas; }
    }

    static class LemparJava extends RuntimeException {
        Object objek;
        LemparJava(Object objek) { this.objek = objek; }
    }

    static class Kode {
        int register, masuk, keluar;
        int[] unit;
        // coba: [awal, akhir, [jenis, alamat, ...]]
        ArrayList<Object[]> coba = new ArrayList<>();
    }

    static class KelasDex {
        String induk;
        HashMap<String, Kode> metode = new HashMap<>();
        HashMap<String, Object> statis = new HashMap<>();
    }

    byte[] data;
    String[] teks;
    String[] jenis;
    String[] protoKembali;
    String[][] protoParam;
    String[][] fieldRef;   // kelas, nama, jenis
    String[][] metodeRef;  // kelas, nama, kembali, param...
    String[][] metodeParam;
    String[] metodeKunci;
    Object[] cacheInvokeTerdefinisi;
    Method[] cacheMetodeJava;
    Constructor<?>[] cacheCtorJava;
    Class<?>[][] cacheJenisParam;
    HashMap<String, KelasDex> kelas = new HashMap<>();
    HashMap<String, Object> cacheRefleksi = new HashMap<>();

    PenafsirDex(byte[] data) throws Exception {
        this.data = data;
        if (data[0] != 'd' || data[1] != 'e' || data[2] != 'x') {
            throw new IllegalArgumentException("bukan DEX");
        }
        int jmlTeks = u32(56), offTeks = u32(60);
        int jmlJenis = u32(64), offJenis = u32(68);
        int jmlProto = u32(72), offProto = u32(76);
        int jmlField = u32(80), offField = u32(84);
        int jmlMetode = u32(88), offMetode = u32(92);
        int jmlKelas = u32(96), offKelas = u32(100);
        teks = new String[jmlTeks];
        for (int i = 0; i < jmlTeks; i++) {
            teks[i] = teksPada(u32(offTeks + 4 * i));
        }
        jenis = new String[jmlJenis];
        for (int i = 0; i < jmlJenis; i++) {
            jenis[i] = teks[u32(offJenis + 4 * i)];
        }
        protoKembali = new String[jmlProto];
        protoParam = new String[jmlProto][];
        for (int i = 0; i < jmlProto; i++) {
            int kembali = u32(offProto + 12 * i + 4);
            int offParam = u32(offProto + 12 * i + 8);
            protoKembali[i] = jenis[kembali];
            if (offParam == 0) {
                protoParam[i] = new String[0];
            } else {
                int jumlah = u32(offParam);
                protoParam[i] = new String[jumlah];
                for (int j = 0; j < jumlah; j++) {
                    protoParam[i][j] =
                        jenis[u16(offParam + 4 + 2 * j)];
                }
            }
        }
        fieldRef = new String[jmlField][];
        for (int i = 0; i < jmlField; i++) {
            int k = u16(offField + 8 * i);
            int j = u16(offField + 8 * i + 2);
            int n = u32(offField + 8 * i + 4);
            fieldRef[i] = new String[]{jenis[k], teks[n],
                                       jenis[j]};
        }
        metodeRef = new String[jmlMetode][];
        metodeParam = new String[jmlMetode][];
        metodeKunci = new String[jmlMetode];
        cacheInvokeTerdefinisi = new Object[jmlMetode];
        cacheMetodeJava = new Method[jmlMetode];
        cacheCtorJava = new Constructor<?>[jmlMetode];
        cacheJenisParam = new Class<?>[jmlMetode][];
        for (int i = 0; i < jmlMetode; i++) {
            int k = u16(offMetode + 8 * i);
            int p = u16(offMetode + 8 * i + 2);
            int n = u32(offMetode + 8 * i + 4);
            String[] ref = new String[3 + protoParam[p].length];
            ref[0] = jenis[k];
            ref[1] = teks[n];
            ref[2] = protoKembali[p];
            System.arraycopy(protoParam[p], 0, ref, 3,
                             protoParam[p].length);
            metodeRef[i] = ref;
            metodeParam[i] = protoParam[p];
            metodeKunci[i] = kunciMetode(ref[1], ref[2],
                                         protoParam[p]);
        }
        for (int i = 0; i < jmlKelas; i++) {
            int dasar = offKelas + 32 * i;
            String deskriptor = jenis[u32(dasar)];
            int idxInduk = u32(dasar + 8);
            KelasDex entri = new KelasDex();
            entri.induk = idxInduk == -1 ? ""
                : jenis[idxInduk];
            kelas.put(deskriptor, entri);
            int offData = u32(dasar + 24);
            if (offData != 0) {
                bacaClassData(entri, offData);
            }
        }
    }

    int u16(int off) {
        return (data[off] & 0xFF) |
            ((data[off + 1] & 0xFF) << 8);
    }

    int u32(int off) {
        return (data[off] & 0xFF) |
            ((data[off + 1] & 0xFF) << 8) |
            ((data[off + 2] & 0xFF) << 16) |
            ((data[off + 3] & 0xFF) << 24);
    }

    int[] uleb(int pos) {
        int hasil = 0, geser = 0;
        while (true) {
            int b = data[pos++] & 0xFF;
            hasil |= (b & 0x7F) << geser;
            if ((b & 0x80) == 0) {
                return new int[]{hasil, pos};
            }
            geser += 7;
        }
    }

    int[] sleb(int pos) {
        int hasil = 0, geser = 0;
        while (true) {
            int b = data[pos++] & 0xFF;
            hasil |= (b & 0x7F) << geser;
            geser += 7;
            if ((b & 0x80) == 0) {
                if ((b & 0x40) != 0) {
                    hasil -= 1 << geser;
                }
                return new int[]{hasil, pos};
            }
        }
    }

    String teksPada(int off) {
        int[] r = uleb(off);
        int pos = r[1], akhir = pos;
        while (data[akhir] != 0) {
            akhir++;
        }
        byte[] mentah = Arrays.copyOfRange(data, pos, akhir);
        // MUTF-8: C0 80 adalah NUL.
        ByteArrayOutputStream bersih =
            new ByteArrayOutputStream();
        for (int i = 0; i < mentah.length; i++) {
            if ((mentah[i] & 0xFF) == 0xC0 && i + 1 <
                    mentah.length &&
                    (mentah[i + 1] & 0xFF) == 0x80) {
                bersih.write(0);
                i++;
            } else {
                bersih.write(mentah[i]);
            }
        }
        return new String(bersih.toByteArray(),
                          StandardCharsets.UTF_8);
    }

    void bacaClassData(KelasDex entri, int pos) {
        int[] r = uleb(pos); int jmlFs = r[0]; pos = r[1];
        r = uleb(pos); int jmlFi = r[0]; pos = r[1];
        r = uleb(pos); int jmlMl = r[0]; pos = r[1];
        r = uleb(pos); int jmlMv = r[0]; pos = r[1];
        int idx = 0;
        for (int i = 0; i < jmlFs; i++) {
            r = uleb(pos); idx += r[0]; pos = r[1];
            r = uleb(pos); pos = r[1];
            entri.statis.put(fieldRef[idx][1], null);
        }
        idx = 0;
        for (int i = 0; i < jmlFi; i++) {
            r = uleb(pos); idx += r[0]; pos = r[1];
            r = uleb(pos); pos = r[1];
        }
        for (int jumlah : new int[]{jmlMl, jmlMv}) {
            idx = 0;
            for (int i = 0; i < jumlah; i++) {
                r = uleb(pos); idx += r[0]; pos = r[1];
                r = uleb(pos); pos = r[1];
                r = uleb(pos); int offKode = r[0]; pos = r[1];
                String[] ref = metodeRef[idx];
                String kunci = kunciMetode(ref[1], ref[2],
                    Arrays.copyOfRange(ref, 3, ref.length));
                entri.metode.put(kunci,
                    offKode == 0 ? null
                        : bacaCodeItem(offKode));
            }
        }
    }

    Kode bacaCodeItem(int off) {
        Kode kode = new Kode();
        kode.register = u16(off);
        kode.masuk = u16(off + 2);
        kode.keluar = u16(off + 4);
        int jmlCoba = u16(off + 6);
        int jmlInsn = u32(off + 12);
        kode.unit = new int[jmlInsn];
        for (int i = 0; i < jmlInsn; i++) {
            kode.unit[i] = u16(off + 16 + 2 * i);
        }
        if (jmlCoba > 0) {
            int pos = off + 16 + 2 * jmlInsn;
            if (jmlInsn % 2 == 1) {
                pos += 2;
            }
            int[][] mentah = new int[jmlCoba][3];
            for (int i = 0; i < jmlCoba; i++) {
                mentah[i][0] = u32(pos + 8 * i);
                mentah[i][1] = u16(pos + 8 * i + 4);
                mentah[i][2] = u16(pos + 8 * i + 6);
            }
            int posDaftar = pos + 8 * jmlCoba;
            for (int[] cobaSatu : mentah) {
                int p = posDaftar + cobaSatu[2];
                int[] r = sleb(p);
                int ukuran = r[0]; p = r[1];
                ArrayList<Object> penangkap =
                    new ArrayList<>();
                for (int i = 0; i < Math.abs(ukuran); i++) {
                    r = uleb(p); int idxJenis = r[0];
                    p = r[1];
                    r = uleb(p); int alamat = r[0]; p = r[1];
                    penangkap.add(jenis[idxJenis]);
                    penangkap.add(alamat);
                }
                if (ukuran <= 0) {
                    r = uleb(p); p = r[1];
                    penangkap.add(null);
                    penangkap.add(r[0]);
                }
                kode.coba.add(new Object[]{
                    cobaSatu[0], cobaSatu[0] + cobaSatu[1],
                    penangkap});
            }
        }
        return kode;
    }

    static String kunciMetode(String nama, String kembali,
                              String[] param) {
        return nama + "(" + String.join(",", param) + ")" +
            kembali;
    }

    String kelasDariNilai(Object v) {
        if (v == null) {
            return null;
        }
        if (v instanceof Objek) {
            return ((Objek) v).kelas;
        }
        Class<?> c = v.getClass();
        if (c.isArray()) {
            return c.getName().replace('.', '/');
        }
        return "L" + c.getName().replace('.', '/') + ";";
    }

    boolean dapatDitugaskan(String kelasNilai, String target)
            throws Exception {
        if (kelasNilai == null) {
            return true;
        }
        if (target.equals("Ljava/lang/Object;")) {
            return true;
        }
        String kini = kelasNilai;
        while (kini != null && !kini.isEmpty()) {
            if (kini.equals(target)) {
                return true;
            }
            if (kelas.containsKey(kini)) {
                kini = kelas.get(kini).induk;
            } else {
                break;
            }
        }
        if (!kelas.containsKey(target) && kini != null &&
                !kini.isEmpty()) {
            // Rantai induk kelas terdefinisi berakhir di
            // kelas Java, misalnya Lempar ke
            // RuntimeException lalu Exception.
            Class<?> a = kelasJava(kini);
            Class<?> b = kelasJava(target);
            return a != null && b != null &&
                b.isAssignableFrom(a);
        }
        return false;
    }

    Class<?> kelasJava(String deskriptor) throws Exception {
        Object cache = cacheRefleksi.get("kelas:" + deskriptor);
        if (cache != null) {
            return (Class<?>) cache;
        }
        Class<?> hasil;
        switch (deskriptor) {
            case "V": hasil = void.class; break;
            case "Z": hasil = boolean.class; break;
            case "B": hasil = byte.class; break;
            case "S": hasil = short.class; break;
            case "C": hasil = char.class; break;
            case "I": hasil = int.class; break;
            case "J": hasil = long.class; break;
            case "F": hasil = float.class; break;
            case "D": hasil = double.class; break;
            default:
                if (deskriptor.startsWith("[")) {
                    hasil = Class.forName(
                        deskriptor.replace('/', '.'));
                } else {
                    hasil = Class.forName(deskriptor
                        .substring(1, deskriptor.length() - 1)
                        .replace('/', '.'));
                }
        }
        cacheRefleksi.put("kelas:" + deskriptor, hasil);
        return hasil;
    }

    static int keInt(Object v) {
        if (v == null) {
            return 0;
        }
        if (v instanceof Boolean) {
            return (Boolean) v ? 1 : 0;
        }
        if (v instanceof Character) {
            return (Character) v;
        }
        return ((Number) v).intValue();
    }

    static long keLong(Object v) {
        if (v == null) {
            return 0;
        }
        if (v instanceof Boolean) {
            return (Boolean) v ? 1 : 0;
        }
        if (v instanceof Character) {
            return (Character) v;
        }
        return ((Number) v).longValue();
    }

    static double keDouble(Object v) {
        if (v == null) {
            return 0;
        }
        if (v instanceof Boolean) {
            return (Boolean) v ? 1 : 0;
        }
        if (v instanceof Character) {
            return (Character) v;
        }
        return ((Number) v).doubleValue();
    }

    Object konversiArg(Object v, String deskriptor) {
        switch (deskriptor) {
            case "Z": return keInt(v) != 0;
            case "B": return (byte) keInt(v);
            case "S": return (short) keInt(v);
            case "C": return (char) keInt(v);
            case "I": return keInt(v);
            case "J": return keLong(v);
            case "F": return (float) keDouble(v);
            case "D": return keDouble(v);
            default: return v;
        }
    }

    Object panggilStatis(String deskriptor, String nama,
                         Object[] args) throws Exception {
        KelasDex entri = kelas.get(deskriptor);
        for (Map.Entry<String, Kode> e :
                entri.metode.entrySet()) {
            String kunci = e.getKey();
            if (kunci.startsWith(nama + "(")) {
                String param = kunci.substring(
                    nama.length() + 1, kunci.indexOf(')'));
                int jumlah = param.isEmpty() ? 0
                    : param.split(",").length;
                if (jumlah == args.length) {
                    return jalankan(deskriptor, kunci, args);
                }
            }
        }
        throw new NoSuchMethodException(deskriptor + "." +
                                        nama);
    }

    static HashMap<String, Long> hitungPanggilan =
        new HashMap<>();
    static long totalPanggilan = 0;

    Object jalankan(String deskriptor, String kunci,
                    Object[] args) throws Exception {
        if (Boolean.getBoolean("penafsir.debug")) {
            String nama = deskriptor + "." + kunci;
            hitungPanggilan.merge(nama, 1L, Long::sum);
            if (++totalPanggilan % 2000000 == 0) {
                System.err.println("PANGGILAN " +
                    totalPanggilan);
                hitungPanggilan.entrySet().stream()
                    .sorted((x, y) -> Long.compare(
                        y.getValue(), x.getValue()))
                    .limit(40)
                    .forEach(e -> System.err.println(
                        "  " + e.getValue() + " " +
                        e.getKey()));
            }
        }
        Kode kode = kelas.get(deskriptor).metode.get(kunci);
        if (kode == null) {
            throw new NoSuchMethodException(deskriptor + " " +
                                            kunci);
        }
        return eksekusi(deskriptor, kunci, kode, args);
    }

    Object eksekusi(String deskriptor, String kunci,
                    Kode kode, Object[] args)
            throws Exception {
        Object[] regs = new Object[kode.register];
        int mulai = kode.register - kode.masuk;
        int posArg = 0;
        for (Object v : args) {
            regs[mulai + posArg] = v;
            posArg++;
            if (v instanceof PenandaLebar) {
                regs[mulai + posArg - 1] =
                    ((PenandaLebar) v).nilai;
                posArg++;
            }
        }
        Object hasil = null;
        Object pengecualian = null;
        int pc = 0;
        long langkah = 0;
        int[] unit = kode.unit;
        while (true) {
            if (++langkah > 4000000000L) {
                throw new RuntimeException(
                    "terlalu banyak langkah DEX");
            }
            int pcKini = pc;
            try {
                int u = unit[pc];
                int op = u & 0xFF;
                int a = (u >> 8) & 0xF;
                int b = (u >> 12) & 0xF;
                int aa = (u >> 8) & 0xFF;
                switch (op) {
                    case 0x00:
                        pc++; break;
                    case 0x01: case 0x04: case 0x07:
                        regs[a] = regs[b]; pc++; break;
                    case 0x02: case 0x05: case 0x08:
                        regs[aa] = regs[unit[pc + 1]];
                        pc += 2; break;
                    case 0x03: case 0x06: case 0x09:
                        regs[unit[pc + 1]] =
                            regs[unit[pc + 2]];
                        pc += 3; break;
                    case 0x0A: case 0x0B: case 0x0C:
                        regs[aa] = hasil; hasil = null;
                        pc++; break;
                    case 0x0D:
                        regs[aa] = pengecualian;
                        pengecualian = null; pc++; break;
                    case 0x0E:
                        return null;
                    case 0x0F: case 0x10: case 0x11:
                        return regs[aa];
                    case 0x12: {
                        int nilai = b >= 8 ? b - 16 : b;
                        regs[a] = nilai == 0 ? null : nilai;
                        pc++; break;
                    }
                    case 0x13:
                        regs[aa] = (int) (short) unit[pc + 1];
                        pc += 2; break;
                    case 0x14:
                        regs[aa] = unit[pc + 1] |
                            (unit[pc + 2] << 16);
                        pc += 3; break;
                    case 0x15:
                        regs[aa] = unit[pc + 1] << 16;
                        pc += 2; break;
                    case 0x16:
                        regs[aa] = (long) (short) unit[pc + 1];
                        pc += 2; break;
                    case 0x17:
                        regs[aa] = (long) (unit[pc + 1] |
                            (unit[pc + 2] << 16));
                        pc += 3; break;
                    case 0x18: {
                        long bit = (unit[pc + 1] & 0xFFFFL) |
                            ((unit[pc + 2] & 0xFFFFL) << 16) |
                            ((unit[pc + 3] & 0xFFFFL) << 32) |
                            ((unit[pc + 4] & 0xFFFFL) << 48);
                        regs[aa] =
                            Double.longBitsToDouble(bit);
                        pc += 5; break;
                    }
                    case 0x19:
                        regs[aa] = Double.longBitsToDouble(
                            (unit[pc + 1] & 0xFFFFL) << 48);
                        pc += 2; break;
                    case 0x1A:
                        regs[aa] = teks[unit[pc + 1]];
                        pc += 2; break;
                    case 0x1B:
                        regs[aa] = teks[unit[pc + 1] |
                            (unit[pc + 2] << 16)];
                        pc += 3; break;
                    case 0x1C:
                        regs[aa] = kelasJava(
                            jenis[unit[pc + 1]]);
                        pc += 2; break;
                    case 0x1F: {
                        String target = jenis[unit[pc + 1]];
                        Object v = regs[aa];
                        if (v != null && !dapatDitugaskan(
                                kelasDariNilai(v), target)) {
                            throw new LemparJava(
                                new ClassCastException(
                                    kelasDariNilai(v) +
                                    " ke " + target));
                        }
                        pc += 2; break;
                    }
                    case 0x20: {
                        String target = jenis[unit[pc + 1]];
                        Object v = regs[b];
                        regs[a] = v != null &&
                            dapatDitugaskan(
                                kelasDariNilai(v), target)
                            ? 1 : 0;
                        pc += 2; break;
                    }
                    case 0x21:
                        if (regs[b] == null) {
                            throw new LemparJava(
                                new NullPointerException());
                        }
                        regs[a] = regs[b] instanceof Object[]
                            ? ((Object[]) regs[b]).length
                            : regs[b] instanceof byte[]
                            ? ((byte[]) regs[b]).length
                            : Array.getLength(regs[b]);
                        pc++; break;
                    case 0x22:
                        regs[aa] = new Objek(
                            jenis[unit[pc + 1]]);
                        pc += 2; break;
                    case 0x23: {
                        int ukuran = keInt(regs[b]);
                        if (ukuran < 0) {
                            throw new LemparJava(new
                                NegativeArraySizeException());
                        }
                        String deskriptorLarik =
                            jenis[unit[pc + 1]];
                        regs[a] = Array.newInstance(
                            kelasJava(deskriptorLarik
                                .substring(1)), ukuran);
                        pc += 2; break;
                    }
                    case 0x24: case 0x25: {
                        String deskriptorLarik =
                            jenis[unit[pc + 1]];
                        int[] regsArg;
                        if (op == 0x24) {
                            int jumlah = b;
                            int[] semua = {unit[pc + 2] & 0xF,
                                (unit[pc + 2] >> 4) & 0xF,
                                (unit[pc + 2] >> 8) & 0xF,
                                (unit[pc + 2] >> 12) & 0xF, a};
                            regsArg = Arrays.copyOf(semua,
                                                    jumlah);
                        } else {
                            regsArg = new int[aa];
                            for (int i = 0; i < aa; i++) {
                                regsArg[i] =
                                    unit[pc + 2] + i;
                            }
                        }
                        Object larik = Array.newInstance(
                            kelasJava(deskriptorLarik
                                .substring(1)), regsArg.length);
                        for (int i = 0; i < regsArg.length;
                                i++) {
                            Array.set(larik, i,
                                konversiArg(regs[regsArg[i]],
                                    deskriptorLarik
                                        .substring(1)));
                        }
                        hasil = larik;
                        pc += 3; break;
                    }
                    case 0x27:
                        if (regs[aa] == null) {
                            throw new LemparJava(
                                new NullPointerException());
                        }
                        throw new LemparJava(regs[aa]);
                    case 0x28:
                        pc += (byte) aa; break;
                    case 0x29:
                        pc += (short) unit[pc + 1]; break;
                    case 0x2A:
                        pc += unit[pc + 1] |
                            (unit[pc + 2] << 16); break;
                    case 0x2D: case 0x2E:
                    case 0x2F: case 0x30:
                    case 0x31: {
                        Object x = regs[unit[pc + 1] & 0xFF];
                        Object y = regs[
                            (unit[pc + 1] >> 8) & 0xFF];
                        if (op == 0x31) {
                            regs[aa] = Long.compare(
                                keLong(x), keLong(y));
                        } else {
                            double dx = keDouble(x);
                            double dy = keDouble(y);
                            if (Double.isNaN(dx) ||
                                    Double.isNaN(dy)) {
                                regs[aa] = (op == 0x2D ||
                                    op == 0x2F) ? -1 : 1;
                            } else if (dx < dy) {
                                regs[aa] = -1;
                            } else if (dx > dy) {
                                regs[aa] = 1;
                            } else {
                                // -0 sama dengan 0 di DEX,
                                // beda dari Double.compare.
                                regs[aa] = 0;
                            }
                        }
                        pc += 2; break;
                    }
                    default:
                        if (op >= 0x32 && op <= 0x37) {
                            Object x = regs[a], y = regs[b];
                            boolean lompat;
                            switch (op) {
                                case 0x32:
                                    lompat = samaRef(x, y);
                                    break;
                                case 0x33:
                                    lompat = !samaRef(x, y);
                                    break;
                                case 0x34:
                                    lompat = keInt(x) <
                                        keInt(y); break;
                                case 0x35:
                                    lompat = keInt(x) >=
                                        keInt(y); break;
                                case 0x36:
                                    lompat = keInt(x) >
                                        keInt(y); break;
                                default:
                                    lompat = keInt(x) <=
                                        keInt(y);
                            }
                            pc += lompat
                                ? (short) unit[pc + 1] : 2;
                        } else if (op >= 0x38 && op <= 0x3D) {
                            Object x = regs[aa];
                            boolean lompat;
                            switch (op) {
                                case 0x38:
                                    lompat = x == null ||
                                        (x instanceof Integer &&
                                         (Integer) x == 0);
                                    break;
                                case 0x39:
                                    lompat = !(x == null ||
                                        (x instanceof Integer &&
                                         (Integer) x == 0));
                                    break;
                                case 0x3A:
                                    lompat = keInt(x) < 0;
                                    break;
                                case 0x3B:
                                    lompat = keInt(x) >= 0;
                                    break;
                                case 0x3C:
                                    lompat = keInt(x) > 0;
                                    break;
                                default:
                                    lompat = keInt(x) <= 0;
                            }
                            pc += lompat
                                ? (short) unit[pc + 1] : 2;
                        } else if (op >= 0x44 && op <= 0x51) {
                            int bb = unit[pc + 1] & 0xFF;
                            int c = (unit[pc + 1] >> 8) & 0xFF;
                            Object larik = regs[bb];
                            int indeks = keInt(regs[c]);
                            if (larik == null) {
                                throw new LemparJava(new
                                    NullPointerException());
                            }
                            if (op <= 0x4A) {
                                Object v;
                                if (larik instanceof Object[]) {
                                    v = ((Object[]) larik)
                                        [indeks];
                                } else if (larik instanceof
                                        byte[]) {
                                    v = ((byte[]) larik)
                                        [indeks];
                                } else {
                                    v = Array.get(larik,
                                                  indeks);
                                }
                                if (op == 0x47) {
                                    regs[aa] = (Boolean) v
                                        ? 1 : 0;
                                } else if (op != 0x46 &&
                                        (v instanceof Byte ||
                                        v instanceof Short ||
                                        v instanceof Character)) {
                                    // aget-byte/char/short
                                    // memberi int; aget-object
                                    // (0x46) memberi objeknya
                                    // apa adanya seperti ART.
                                    regs[aa] = keInt(v);
                                } else {
                                    regs[aa] = v;
                                }
                            } else if (larik instanceof
                                    Object[]) {
                                ((Object[]) larik)[indeks] =
                                    regs[aa];
                            } else if (larik instanceof
                                    byte[]) {
                                ((byte[]) larik)[indeks] =
                                    (byte) keInt(regs[aa]);
                            } else {
                                String elemen = elemenAput(op);
                                Array.set(larik, indeks,
                                    konversiArg(regs[aa],
                                                elemen));
                            }
                            pc += 2;
                        } else if (op >= 0x52 && op <= 0x5F) {
                            String[] ref =
                                fieldRef[unit[pc + 1]];
                            Object objek = regs[b];
                            if (objek == null) {
                                throw new LemparJava(new
                                    NullPointerException());
                            }
                            if (op <= 0x58) {
                                regs[a] = ambilField(objek,
                                                     ref);
                            } else {
                                aturField(objek, ref,
                                          regs[a]);
                            }
                            pc += 2;
                        } else if (op >= 0x60 && op <= 0x6D) {
                            String[] ref =
                                fieldRef[unit[pc + 1]];
                            if (op <= 0x66) {
                                regs[aa] = ambilSfield(ref);
                            } else {
                                aturSfield(ref, regs[aa]);
                            }
                            pc += 2;
                        } else if ((op >= 0x6E && op <= 0x72) ||
                                (op >= 0x74 && op <= 0x78)) {
                            String[] ref =
                                metodeRef[unit[pc + 1]];
                            int[] regsArg;
                            if (op <= 0x72) {
                                int[] semua = {
                                    unit[pc + 2] & 0xF,
                                    (unit[pc + 2] >> 4) & 0xF,
                                    (unit[pc + 2] >> 8) & 0xF,
                                    (unit[pc + 2] >> 12) & 0xF,
                                    a};
                                regsArg = Arrays.copyOf(
                                    semua, b);
                            } else {
                                regsArg = new int[aa];
                                for (int i = 0; i < aa; i++) {
                                    regsArg[i] =
                                        unit[pc + 2] + i;
                                }
                            }
                            Object[] kata =
                                new Object[regsArg.length];
                            for (int i = 0;
                                    i < regsArg.length; i++) {
                                kata[i] = regs[regsArg[i]];
                            }
                            int jenisInvoke = op <= 0x72
                                ? op : op - 6;
                            hasil = invoke(jenisInvoke,
                                unit[pc + 1], ref, kata);
                            if (ref[1].equals("<init>") &&
                                    hasil != null) {
                                // Konstruktor kelas Java:
                                // objek asli menggantikan
                                // penanda new-instance.
                                regs[regsArg[0]] = hasil;
                            }
                            pc += 3;
                        } else if (op >= 0x7B && op <= 0x8F) {
                            regs[a] = uner(op, regs[b]);
                            pc++;
                        } else if (op >= 0x90 && op <= 0xAF) {
                            regs[aa] = biner(op - 0x90,
                                regs[unit[pc + 1] & 0xFF],
                                regs[(unit[pc + 1] >> 8) &
                                     0xFF]);
                            pc += 2;
                        } else if (op >= 0xB0 && op <= 0xCF) {
                            regs[a] = biner(op - 0xB0,
                                            regs[a], regs[b]);
                            pc++;
                        } else if (op >= 0xD0 && op <= 0xD7) {
                            regs[a] = biner(op - 0xD0,
                                regs[b],
                                (int) (short) unit[pc + 1]);
                            pc += 2;
                        } else if (op == 0xD8) {
                            regs[a] = biner(1,
                                (int) (short) unit[pc + 1],
                                regs[b]);
                            pc += 2;
                        } else if (op >= 0xD9 && op <= 0xE2) {
                            regs[aa] = biner(op - 0xD8,
                                regs[unit[pc + 1] & 0xFF],
                                (int) (byte) (unit[pc + 1] >>
                                              8));
                            pc += 2;
                        } else {
                            throw new RuntimeException(
                                "opcode DEX tidak ditiru: " +
                                Integer.toHexString(op) +
                                " di " + deskriptor + " " +
                                kunci + " pc " + pc);
                        }
                }
            } catch (LemparJava lempar) {
                Object objek = lempar.objek;
                String kelasObjek = objek instanceof Throwable
                    ? kelasDariNilai(objek)
                    : kelasDariNilai(objek);
                int alamat = cariPenangkap(kode, pcKini,
                                           kelasObjek);
                if (alamat < 0) {
                    throw lempar;
                }
                pengecualian = objek;
                pc = alamat;
            } catch (Throwable t) {
                int alamat = cariPenangkap(kode, pcKini,
                                           kelasDariNilai(t));
                if (alamat < 0) {
                    throw t;
                }
                pengecualian = t;
                pc = alamat;
            }
        }
    }

    static class PenandaLebar {
        Object nilai;
        PenandaLebar(Object nilai) { this.nilai = nilai; }
    }

    int cariPenangkap(Kode kode, int pc, String kelasObjek)
            throws Exception {
        for (Object[] cobaSatu : kode.coba) {
            int awal = (Integer) cobaSatu[0];
            int akhir = (Integer) cobaSatu[1];
            if (awal <= pc && pc < akhir) {
                @SuppressWarnings("unchecked")
                ArrayList<Object> penangkap =
                    (ArrayList<Object>) cobaSatu[2];
                for (int i = 0; i < penangkap.size(); i += 2) {
                    String jenisTangkap =
                        (String) penangkap.get(i);
                    if (jenisTangkap == null ||
                            dapatDitugaskan(kelasObjek,
                                            jenisTangkap)) {
                        return (Integer) penangkap.get(i + 1);
                    }
                }
            }
        }
        return -1;
    }

    static boolean samaRef(Object x, Object y) {
        if (x instanceof Number && y instanceof Number &&
                !(x instanceof Double) &&
                !(y instanceof Double) &&
                !(x instanceof Float) &&
                !(y instanceof Float)) {
            return ((Number) x).longValue() ==
                ((Number) y).longValue();
        }
        return x == y;
    }

    static String elemenAput(int op) {
        switch (op) {
            case 0x4B: return "I";
            case 0x4C: return "J";
            case 0x4D: return "Ljava/lang/Object;";
            case 0x4E: return "Z";
            case 0x4F: return "B";
            case 0x50: return "C";
            default: return "S";
        }
    }

    Object ambilField(Object objek, String[] ref)
            throws Exception {
        if (objek instanceof Objek) {
            return ((Objek) objek).bidang.get(ref[1]);
        }
        Field f = cariField(ref);
        return f.get(objek);
    }

    void aturField(Object objek, String[] ref, Object nilai)
            throws Exception {
        if (objek instanceof Objek) {
            ((Objek) objek).bidang.put(ref[1], nilai);
            return;
        }
        Field f = cariField(ref);
        f.set(objek, konversiArg(nilai, ref[2]));
    }

    Object ambilSfield(String[] ref) throws Exception {
        if (kelas.containsKey(ref[0])) {
            return kelas.get(ref[0]).statis.get(ref[1]);
        }
        return cariField(ref).get(null);
    }

    void aturSfield(String[] ref, Object nilai)
            throws Exception {
        if (kelas.containsKey(ref[0])) {
            kelas.get(ref[0]).statis.put(ref[1], nilai);
            return;
        }
        cariField(ref).set(null, konversiArg(nilai, ref[2]));
    }

    Field cariField(String[] ref) throws Exception {
        String kunci = "field:" + ref[0] + "." + ref[1];
        Object cache = cacheRefleksi.get(kunci);
        if (cache != null) {
            return (Field) cache;
        }
        Field f = kelasJava(ref[0]).getField(ref[1]);
        f.setAccessible(true);
        cacheRefleksi.put(kunci, f);
        return f;
    }

    Object invoke(int jenisInvoke, int idxRef, String[] ref,
                  Object[] kata) throws Exception {
        String kelasRef = ref[0], nama = ref[1],
               kembali = ref[2];
        String[] param = metodeParam[idxRef];
        Object penerima = null;
        int pos = 0;
        if (jenisInvoke != 0x71) {
            penerima = kata[0];
            pos = 1;
        }
        Object[] args = new Object[param.length];
        for (int i = 0; i < param.length; i++) {
            args[i] = kata[pos];
            pos += (param[i].equals("D") ||
                    param[i].equals("J")) ? 2 : 1;
        }
        String kelasCari = penerima instanceof Objek
            ? ((Objek) penerima).kelas : kelasRef;
        String kunci = metodeKunci[idxRef];
        // Cache resolusi metode terdefinisi per ref dan
        // kelas penerima.
        @SuppressWarnings("unchecked")
        HashMap<String, Object[]> cacheKelas =
            (HashMap<String, Object[]>)
                cacheInvokeTerdefinisi[idxRef];
        if (cacheKelas == null) {
            cacheKelas = new HashMap<>();
            cacheInvokeTerdefinisi[idxRef] = cacheKelas;
        }
        Object[] terdefinisi = cacheKelas.get(kelasCari);
        if (terdefinisi == null &&
                !cacheKelas.containsKey(kelasCari)) {
            String kini = kelasCari;
            while (kini != null && kelas.containsKey(kini)) {
                if (kelas.get(kini).metode
                        .containsKey(kunci)) {
                    terdefinisi = new Object[]{kini, kunci};
                    break;
                }
                kini = kelas.get(kini).induk;
            }
            cacheKelas.put(kelasCari, terdefinisi);
        }
        if (terdefinisi != null) {
            {
                String kini = (String) terdefinisi[0];
                Object[] semua;
                if (penerima == null) {
                    semua = tandaiLebar(args, param);
                } else {
                    Object[] gabung =
                        new Object[args.length + 1];
                    gabung[0] = penerima;
                    System.arraycopy(
                        tandaiLebar(args, param), 0, gabung,
                        1, args.length);
                    semua = gabung;
                }
                return jalankan(kini, kunci, semua);
            }
        }
        return invokeJava(jenisInvoke, idxRef, kelasRef, nama,
                          kembali, param, penerima, args);
    }

    Object[] tandaiLebar(Object[] args, String[] param) {
        boolean adaLebar = false;
        for (String p : param) {
            if (p.equals("D") || p.equals("J")) {
                adaLebar = true;
                break;
            }
        }
        if (!adaLebar) {
            return args;
        }
        Object[] hasil = new Object[args.length];
        for (int i = 0; i < args.length; i++) {
            hasil[i] = (param[i].equals("D") ||
                        param[i].equals("J"))
                ? new PenandaLebar(args[i]) : args[i];
        }
        return hasil;
    }

    Object invokeJava(int jenisInvoke, int idxRef,
                      String kelasRef, String nama,
                      String kembali, String[] param,
                      Object penerima, Object[] args)
            throws Exception {
        if (penerima instanceof Objek) {
            // Metode Object pada objek kelas hasil backend.
            if (nama.equals("toString")) {
                String deskriptor =
                    ((Objek) penerima).kelas;
                return deskriptor.substring(
                    1, deskriptor.length() - 1)
                    .replace('/', '.') + "@" +
                    Integer.toHexString(
                        System.identityHashCode(penerima));
            }
            if (nama.equals("hashCode")) {
                return System.identityHashCode(penerima);
            }
            if (nama.equals("equals")) {
                return penerima == args[0] ? 1 : 0;
            }
            if (nama.equals("<init>") &&
                    (kelasRef.equals(
                        "Ljava/lang/Object;") ||
                     kelasRef.equals(
                        "Ljava/lang/RuntimeException;") ||
                     kelasRef.equals(
                        "Ljava/lang/Exception;") ||
                     kelasRef.equals(
                        "Ljava/lang/Throwable;"))) {
                return null;
            }
            if (!nama.equals("<init>")) {
                throw new RuntimeException(
                "panggilan Java pada objek DEX tidak " +
                "ditiru: " + kelasRef + "." + nama);
            }
        }

        // Jalur cepat panggilan pustaka yang paling sering:
        // refleksi Method.invoke adalah biaya terbesar
        // penafsir pada skenario toko penuh.
        Object cepat = invokeCepat(kelasRef, nama, kembali,
                                   param, penerima, args);
        if (cepat != TIDAK_CEPAT) {
            return cepat;
        }
        Class<?>[] jenisParam = cacheJenisParam[idxRef];
        if (jenisParam == null) {
            jenisParam = new Class<?>[param.length];
            for (int i = 0; i < param.length; i++) {
                jenisParam[i] = kelasJava(param[i]);
            }
            cacheJenisParam[idxRef] = jenisParam;
        }
        Object[] argsJava = new Object[param.length];
        for (int i = 0; i < param.length; i++) {
            argsJava[i] = konversiArg(args[i], param[i]);
        }
        try {
            if (nama.equals("<init>")) {
                Constructor<?> ctor = cacheCtorJava[idxRef];
                if (ctor == null) {
                    ctor = kelasJava(kelasRef)
                        .getConstructor(jenisParam);
                    ctor.setAccessible(true);
                    cacheCtorJava[idxRef] = ctor;
                }
                return ctor.newInstance(argsJava);
            }
            Method metode = cacheMetodeJava[idxRef];
            if (metode == null) {
                metode = cariMetodeJava(kelasRef, nama,
                                        jenisParam);
                cacheMetodeJava[idxRef] = metode;
            }
            Object hasil = metode.invoke(
                jenisInvoke == 0x71 ? null : penerima,
                argsJava);
            if (kembali.equals("Z")) {
                return (Boolean) hasil ? 1 : 0;
            }
            if (kembali.equals("B") ||
                    kembali.equals("S") ||
                    kembali.equals("C")) {
                return keInt(hasil);
            }
            return hasil;
        } catch (InvocationTargetException e) {
            throw new LemparJava(e.getCause());
        }
    }

    static final Object TIDAK_CEPAT = new Object();

    Object invokeCepat(String kelasRef, String nama,
                       String kembali, String[] param,
                       Object penerima, Object[] args) {
        try {
            switch (kelasRef) {
                case "Ljava/lang/Double;":
                    if (nama.equals("valueOf")) {
                        return keDouble(args[0]);
                    }
                    if (nama.equals("doubleValue")) {
                        return keDouble(penerima);
                    }
                    if (nama.equals("intValue")) {
                        return (int) keDouble(penerima);
                    }
                    if (nama.equals("longValue")) {
                        return (long) keDouble(penerima);
                    }
                    if (nama.equals("floatValue")) {
                        return (float) keDouble(penerima);
                    }
                    if (nama.equals("parseDouble")) {
                        return Double.parseDouble(
                            (String) args[0]);
                    }
                    break;
                case "Ljava/lang/Boolean;":
                    if (nama.equals("valueOf")) {
                        return keInt(args[0]) != 0;
                    }
                    if (nama.equals("booleanValue")) {
                        return penerima instanceof Boolean
                            ? ((Boolean) penerima ? 1 : 0)
                            : keInt(penerima);
                    }
                    break;
                case "Ljava/util/ArrayList;": {
                    if (nama.equals("<init>")) {
                        return new ArrayList<>();
                    }
                    ArrayList<Object> daftar =
                        (ArrayList<Object>) penerima;
                    if (nama.equals("add")) {
                        daftar.add(args[args.length - 1]);
                        return 1;
                    }
                    if (nama.equals("get")) {
                        return daftar.get(keInt(args[0]));
                    }
                    if (nama.equals("set")) {
                        return daftar.set(keInt(args[0]),
                                          args[1]);
                    }
                    if (nama.equals("size")) {
                        return daftar.size();
                    }
                    if (nama.equals("remove")) {
                        return daftar.remove(keInt(args[0]));
                    }
                    if (nama.equals("contains")) {
                        return daftar.contains(args[0])
                            ? 1 : 0;
                    }
                    if (nama.equals("clear")) {
                        daftar.clear();
                        return null;
                    }
                    if (nama.equals("toArray")) {
                        return daftar.toArray();
                    }
                    break;
                }
                case "Ljava/util/LinkedHashMap;": {
                    if (nama.equals("<init>")) {
                        return new LinkedHashMap<>();
                    }
                    LinkedHashMap<Object, Object> kamus =
                        (LinkedHashMap<Object, Object>)
                            penerima;
                    if (nama.equals("put")) {
                        return kamus.put(args[0], args[1]);
                    }
                    if (nama.equals("get")) {
                        return kamus.get(args[0]);
                    }
                    if (nama.equals("containsKey")) {
                        return kamus.containsKey(args[0])
                            ? 1 : 0;
                    }
                    if (nama.equals("remove")) {
                        return kamus.remove(args[0]);
                    }
                    if (nama.equals("size")) {
                        return kamus.size();
                    }
                    if (nama.equals("keySet")) {
                        return kamus.keySet();
                    }
                    if (nama.equals("clear")) {
                        kamus.clear();
                        return null;
                    }
                    break;
                }
                case "Ljava/util/Set;":
                case "Ljava/util/Collection;":
                case "Ljava/util/List;":
                    if (nama.equals("toArray")) {
                        return ((Collection<?>) penerima)
                            .toArray();
                    }
                    if (nama.equals("size")) {
                        return ((Collection<?>) penerima)
                            .size();
                    }
                    break;
                case "Ljava/lang/String;":
                    if (nama.equals("<init>")) {
                        if (param.length == 2) {
                            return new String(
                                (byte[]) args[0],
                                (String) args[1]);
                        }
                        return new String((byte[]) args[0]);
                    }
                    if (nama.equals("getBytes")) {
                        return ((String) penerima)
                            .getBytes((String) args[0]);
                    }
                    if (nama.equals("length")) {
                        return ((String) penerima).length();
                    }
                    if (nama.equals("charAt")) {
                        return (int) ((String) penerima)
                            .charAt(keInt(args[0]));
                    }
                    if (nama.equals("equals")) {
                        return penerima.equals(args[0])
                            ? 1 : 0;
                    }
                    if (nama.equals("toString")) {
                        return penerima;
                    }
                    if (nama.equals("isEmpty")) {
                        return ((String) penerima).isEmpty()
                            ? 1 : 0;
                    }
                    if (nama.equals("valueOf")) {
                        return String.valueOf(args[0]);
                    }
                    break;
                case "Ljava/lang/StringBuilder;": {
                    if (nama.equals("<init>")) {
                        return args.length == 0
                            ? new StringBuilder()
                            : new StringBuilder(
                                (String) args[0]);
                    }
                    StringBuilder sb =
                        (StringBuilder) penerima;
                    if (nama.equals("append")) {
                        switch (param[0]) {
                            case "I": sb.append(keInt(args[0]));
                                break;
                            case "J": sb.append(keLong(args[0]));
                                break;
                            case "Z":
                                sb.append(keInt(args[0]) != 0);
                                break;
                            case "F":
                                sb.append((float)
                                    keDouble(args[0]));
                                break;
                            case "D":
                                sb.append(keDouble(args[0]));
                                break;
                            case "C":
                                sb.append((char)
                                    keInt(args[0]));
                                break;
                            default:
                                sb.append((String) args[0]);
                        }
                        return sb;
                    }
                    if (nama.equals("toString")) {
                        return sb.toString();
                    }
                    if (nama.equals("length")) {
                        return sb.length();
                    }
                    break;
                }
                case "Ljava/lang/Math;":
                    switch (nama) {
                        case "floor":
                            return Math.floor(
                                keDouble(args[0]));
                        case "abs":
                            return param[0].equals("D")
                                ? (Object) Math.abs(
                                    keDouble(args[0]))
                                : (Object) Math.abs(
                                    keInt(args[0]));
                        case "sqrt":
                            return Math.sqrt(keDouble(args[0]));
                        case "pow":
                            return Math.pow(keDouble(args[0]),
                                            keDouble(args[1]));
                        case "sin":
                            return Math.sin(keDouble(args[0]));
                        case "cos":
                            return Math.cos(keDouble(args[0]));
                        case "tan":
                            return Math.tan(keDouble(args[0]));
                        case "log":
                            return Math.log(keDouble(args[0]));
                        case "exp":
                            return Math.exp(keDouble(args[0]));
                        case "max":
                            return Math.max(keDouble(args[0]),
                                            keDouble(args[1]));
                        case "min":
                            return Math.min(keDouble(args[0]),
                                            keDouble(args[1]));
                    }
                    break;
                case "Ljava/lang/System;":
                    if (nama.equals("arraycopy")) {
                        System.arraycopy(args[0],
                            keInt(args[1]), args[2],
                            keInt(args[3]), keInt(args[4]));
                        return null;
                    }
                    if (nama.equals("currentTimeMillis")) {
                        return System.currentTimeMillis();
                    }
                    break;
                case "Ljava/io/ByteArrayOutputStream;": {
                    if (nama.equals("<init>")) {
                        return new ByteArrayOutputStream();
                    }
                    ByteArrayOutputStream aliran =
                        (ByteArrayOutputStream) penerima;
                    if (nama.equals("write")) {
                        if (param.length == 3) {
                            aliran.write((byte[]) args[0],
                                keInt(args[1]),
                                keInt(args[2]));
                        } else if (param[0].equals("[B")) {
                            aliran.write((byte[]) args[0]);
                        } else {
                            aliran.write(keInt(args[0]));
                        }
                        return null;
                    }
                    if (nama.equals("toByteArray")) {
                        return aliran.toByteArray();
                    }
                    break;
                }
                case "Ljava/io/File;": {
                    if (nama.equals("<init>")) {
                        return new File((String) args[0]);
                    }
                    File berkas = (File) penerima;
                    switch (nama) {
                        case "exists":
                            return berkas.exists() ? 1 : 0;
                        case "isFile":
                            return berkas.isFile() ? 1 : 0;
                        case "isDirectory":
                            return berkas.isDirectory()
                                ? 1 : 0;
                        case "delete":
                            return berkas.delete() ? 1 : 0;
                        case "mkdir":
                            return berkas.mkdir() ? 1 : 0;
                        case "length":
                            return berkas.length();
                        case "list":
                            return berkas.list();
                    }
                    break;
                }
                case "Ljava/io/FileInputStream;": {
                    if (nama.equals("<init>")) {
                        return new FileInputStream(
                            (String) args[0]);
                    }
                    FileInputStream aliran =
                        (FileInputStream) penerima;
                    if (nama.equals("read")) {
                        return aliran.read((byte[]) args[0]);
                    }
                    if (nama.equals("close")) {
                        aliran.close();
                        return null;
                    }
                    break;
                }
                case "Ljava/io/FileOutputStream;": {
                    if (nama.equals("<init>")) {
                        return args.length > 1
                            ? new FileOutputStream(
                                (String) args[0],
                                keInt(args[1]) != 0)
                            : new FileOutputStream(
                                (String) args[0]);
                    }
                    FileOutputStream aliran =
                        (FileOutputStream) penerima;
                    if (nama.equals("write")) {
                        if (param[0].equals("[B")) {
                            aliran.write((byte[]) args[0]);
                        } else {
                            aliran.write(keInt(args[0]));
                        }
                        return null;
                    }
                    if (nama.equals("close")) {
                        aliran.close();
                        return null;
                    }
                    break;
                }
                case "Ljava/lang/Integer;":
                    if (nama.equals("parseInt")) {
                        return Integer.parseInt(
                            (String) args[0]);
                    }
                    if (nama.equals("valueOf")) {
                        return keInt(args[0]);
                    }
                    if (nama.equals("intValue")) {
                        return keInt(penerima);
                    }
                    break;
                case "Ljava/lang/Byte;":
                case "Ljava/lang/Short;":
                case "Ljava/lang/Character;":
                case "Ljava/lang/Long;":
                case "Ljava/lang/Float;":
                    if (nama.equals("valueOf")) {
                        switch (kelasRef) {
                            case "Ljava/lang/Byte;":
                                return (byte) keInt(args[0]);
                            case "Ljava/lang/Short;":
                                return (short) keInt(args[0]);
                            case "Ljava/lang/Character;":
                                return (char) keInt(args[0]);
                            case "Ljava/lang/Long;":
                                return keLong(args[0]);
                            default:
                                return (float)
                                    keDouble(args[0]);
                        }
                    }
                    if (nama.endsWith("Value")) {
                        return kembali.equals("D") ||
                                kembali.equals("F")
                            ? (Object) keDouble(penerima)
                            : (Object) keInt(penerima);
                    }
                    break;
                case "Ljava/lang/Object;":
                    if (nama.equals("toString")) {
                        return String.valueOf(penerima);
                    }
                    if (nama.equals("hashCode")) {
                        return penerima.hashCode();
                    }
                    if (nama.equals("equals")) {
                        return penerima.equals(args[0])
                            ? 1 : 0;
                    }
                    break;
            }
        } catch (LemparJava lempar) {
            throw lempar;
        } catch (Throwable t) {
            throw new LemparJava(t);
        }
        return TIDAK_CEPAT;
    }

    Method cariMetodeJava(String kelasRef, String nama,
                          Class<?>[] jenisParam)
            throws Exception {
        Class<?> c = kelasJava(kelasRef);
        try {
            Method m = c.getMethod(nama, jenisParam);
            m.setAccessible(true);
            return m;
        } catch (NoSuchMethodException e) {
            // Metode antarmuka yang diwarisi kelas penerima
            // dicari lewat getMethod kelas itu sendiri di
            // pemanggil berikutnya; di sini coba deklarasi.
            for (Method m : c.getMethods()) {
                if (m.getName().equals(nama) &&
                        Arrays.equals(m.getParameterTypes(),
                                      jenisParam)) {
                    m.setAccessible(true);
                    return m;
                }
            }
            throw e;
        }
    }

    static Object uner(int op, Object v) {
        switch (op) {
            case 0x7B: return -keInt(v);
            case 0x7C: return ~keInt(v);
            case 0x7D: return -keLong(v);
            case 0x7E: return ~keLong(v);
            case 0x7F: return (float) -keDouble(v);
            case 0x80: return -keDouble(v);
            case 0x81: return keLong(v);
            case 0x82: return (float) keInt(v);
            case 0x83: return (double) keInt(v);
            case 0x84: return keInt(v);
            case 0x85: return (float) keLong(v);
            case 0x86: return (double) keLong(v);
            case 0x87: case 0x8A:
                return (int) keDouble(v);
            case 0x88: case 0x8B:
                return (long) keDouble(v);
            case 0x89: return keDouble(v);
            case 0x8C: return (float) keDouble(v);
            case 0x8D: return (int) (byte) keInt(v);
            case 0x8E: return keInt(v) & 0xFFFF;
            case 0x8F: return (int) (short) keInt(v);
            default: throw new RuntimeException("uner " + op);
        }
    }

    static Object biner(int jenis, Object x, Object y) {
        if (jenis <= 10) {
            return binerInt(jenis, keInt(x), keInt(y));
        }
        if (jenis <= 21) {
            return binerLong(jenis - 11, keLong(x),
                             keLong(y));
        }
        if (jenis <= 26) {
            return (float) binerDouble(jenis - 22,
                keDouble(x), keDouble(y));
        }
        return binerDouble(jenis - 27, keDouble(x),
                           keDouble(y));
    }

    static Object binerInt(int jenis, int x, int y) {
        switch (jenis) {
            case 0: return x + y;
            case 1: return x - y;
            case 2: return x * y;
            case 3:
                if (y == 0) {
                    throw new LemparJava(
                        new ArithmeticException("/ by zero"));
                }
                return x / y;
            case 4:
                if (y == 0) {
                    throw new LemparJava(
                        new ArithmeticException("/ by zero"));
                }
                return x % y;
            case 5: return x & y;
            case 6: return x | y;
            case 7: return x ^ y;
            case 8: return x << y;
            case 9: return x >> y;
            default: return x >>> y;
        }
    }

    static Object binerLong(int jenis, long x, long y) {
        switch (jenis) {
            case 0: return x + y;
            case 1: return x - y;
            case 2: return x * y;
            case 3:
                if (y == 0) {
                    throw new LemparJava(
                        new ArithmeticException("/ by zero"));
                }
                return x / y;
            case 4:
                if (y == 0) {
                    throw new LemparJava(
                        new ArithmeticException("/ by zero"));
                }
                return x % y;
            case 5: return x & y;
            case 6: return x | y;
            case 7: return x ^ y;
            case 8: return x << y;
            case 9: return x >> y;
            default: return x >>> y;
        }
    }

    static double binerDouble(int jenis, double x, double y) {
        switch (jenis) {
            case 0: return x + y;
            case 1: return x - y;
            case 2: return x * y;
            case 3: return x / y;
            default: return x % y;
        }
    }

    public static void main(String[] args) throws Exception {
        // args: berkas.dex paket KelasAwal... 
        // KelasAwal dipanggil __awal, lalu Program.utama.
        byte[] data = Files.readAllBytes(Paths.get(args[0]));
        String paket = args[1].replace('.', '/');
        PenafsirDex dex = new PenafsirDex(data);
        try {
        for (int i = 2; i < args.length; i++) {
            dex.panggilStatis("L" + paket + "/" + args[i] +
                              ";", "__awal", new Object[0]);
        }
        Object hasil = dex.panggilStatis(
            "L" + paket + "/Program;", "utama",
            new Object[0]);
        System.out.flush();
        if (hasil != null) {
            System.err.println("HASIL_UTAMA " + hasil);
        }
        } catch (LemparJava lempar) {
            System.out.flush();
            Object objek = lempar.objek;
            if (objek instanceof Objek) {
                Objek o = (Objek) objek;
                Object nilai = o.bidang.get("nilai");
                if (nilai instanceof Objek &&
                        ((Objek) nilai).bidang
                            .containsKey("b")) {
                    nilai = new String((byte[]) ((Objek)
                        nilai).bidang.get("b"),
                        StandardCharsets.UTF_8);
                }
                System.err.println("LEMPAR_TAK_TERTANGKAP " +
                    o.kelas + " " + nilai);
            } else {
                System.err.println("LEMPAR_TAK_TERTANGKAP " +
                    objek);
            }
            System.exit(1);
        }
    }
}
