/* sms.c - emulador minimo de Master System para pruebas automaticas (HONG KONG 98)
 *
 * Uso: smsemu rom.sms [opciones]
 *   --frames N            fotogramas a ejecutar (defecto 300)
 *   --input fichero       guion de mando: lineas "desde hasta botones" (U D L R 1 2 P)
 *   --shot a,b,c          fotogramas en los que guardar captura PPM
 *   --shotevery N         captura cada N fotogramas
 *   --outdir dir          carpeta de capturas (defecto .)
 *   --wav fichero         vuelca el audio PSG a WAV 44100 Hz mono
 *   --dumpram fichero     vuelca la RAM (8 KB) al terminar
 *   --pal                 temporizacion PAL (313 lineas)
 *   --watch addr          imprime el byte de RAM addr en cada captura
 * Informa: uso maximo de CPU por fotograma (tiempo fuera de HALT), escrituras VRAM
 * demasiado rapidas durante la imagen activa, desbordes de sprites por linea.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "z80.h"

static uint8_t *rom; static int romsize, nbanks;
static uint8_t ram[8192];
static uint8_t bank[3] = {0, 1, 2};
static uint8_t vram[16384], cram[32], reg[16];
static uint16_t vaddr; static uint8_t vcode, vlatch, vbuf, vstatus;
static int line_pending, line_counter, cur_line, vscroll_latch;
static uint8_t joy1 = 0xFF, joy2 = 0xFF;
static long long total_cycles;
static long long last_vwrite = -1000;
static int fast_vwrites, fast_vwrite_frames, cur_frame;
static int sprite_ovf_lines;
static uint8_t fb[192][256][3];
static int nlines = 262;
static Z80 cpu;
static int tracepc[32], tracecnt[32], ntrace;
static int pokef[64], pokea[64], pokev[64], npoke;
static int holda[16], holdv[16], nhold;

/* PSG */
typedef struct { long long cyc; uint8_t v; } PsgEv;
static PsgEv *psgev; static int npsg, cappsg;

static uint8_t rd(void *c, uint16_t a) {
    (void)c;
    if (a < 0x400) return rom[a % romsize];
    if (a < 0x4000) return rom[(bank[0] % nbanks) * 0x4000 + a];
    if (a < 0x8000) return rom[(bank[1] % nbanks) * 0x4000 + (a - 0x4000)];
    if (a < 0xC000) return rom[(bank[2] % nbanks) * 0x4000 + (a - 0x8000)];
    return ram[a & 0x1FFF];
}
static void wr(void *c, uint16_t a, uint8_t v) {
    (void)c;
    if (a < 0xC000) return;
    ram[a & 0x1FFF] = v;
    if (a >= 0xFFFD) bank[a - 0xFFFD] = v;
}
static uint8_t in(void *c, uint8_t p) {
    (void)c;
    switch (p & 0xC1) {
    case 0x40: { int l = cur_line; if (nlines == 262) return l <= 0xDA ? l : l - 6; return l <= 0xF2 ? l : l - 57; }
    case 0x41: return 0x80;
    case 0x80: { uint8_t r = vbuf; vbuf = vram[vaddr & 0x3FFF]; vaddr = (vaddr + 1) & 0x3FFF; vlatch = 0; return r; }
    case 0x81: { uint8_t s = vstatus | 0x1F; vstatus = 0; vlatch = 0; line_pending = 0; return s; }
    case 0xC0: return joy1;
    case 0xC1: return joy2;
    }
    return 0xFF;
}
static void out(void *c, uint8_t p, uint8_t v) {
    (void)c;
    switch (p & 0xC1) {
    case 0x40: case 0x41:
        if (npsg >= cappsg) { cappsg = cappsg ? cappsg * 2 : 4096; psgev = realloc(psgev, cappsg * sizeof(PsgEv)); }
        psgev[npsg].cyc = total_cycles; psgev[npsg].v = v; npsg++;
        break;
    case 0x80:
        vlatch = 0;
        if (vcode == 3) cram[vaddr & 31] = v & 0x3F;
        else {
            /* comprobacion de seguridad: en imagen activa con pantalla encendida, el VDP necesita ~26 ciclos */
            if (cur_line < 192 && (reg[1] & 0x40) && total_cycles - last_vwrite < 26) {
                fast_vwrites++;
                if (fast_vwrite_frames == 0 || fast_vwrite_frames != cur_frame + 1) {
                    if (fast_vwrites < 6) fprintf(stderr, "AVISO: escritura VRAM rapida en imagen activa (frame %d linea %d pc %04X)\n", cur_frame, cur_line, cpu.pc);
                    fast_vwrite_frames = cur_frame + 1;
                }
            }
            vram[vaddr & 0x3FFF] = v;
        }
        last_vwrite = total_cycles;
        vbuf = v;
        vaddr = (vaddr + 1) & 0x3FFF;
        break;
    case 0x81:
        if (!vlatch) { vaddr = (vaddr & 0x3F00) | v; vlatch = 1; }
        else {
            vlatch = 0;
            vcode = v >> 6;
            vaddr = (vaddr & 0xFF) | ((v & 0x3F) << 8);
            if (vcode == 0) { vbuf = vram[vaddr]; vaddr = (vaddr + 1) & 0x3FFF; }
            else if (vcode == 2) reg[v & 0x0F] = vaddr & 0xFF;
        }
        break;
    }
}

static void color(int idx, uint8_t *o) {
    uint8_t c = cram[idx & 31];
    o[0] = (c & 3) * 85; o[1] = ((c >> 2) & 3) * 85; o[2] = ((c >> 4) & 3) * 85;
}

static void render_line(int L) {
    uint8_t line[256], prio[256];
    int backdrop = 16 + (reg[7] & 15);
    if (!(reg[1] & 0x40)) {
        for (int x = 0; x < 256; x++) color(backdrop, fb[L][x]);
        return;
    }
    int nt = (reg[2] & 0x0E) << 10;
    for (int x = 0; x < 256; x++) {
        int hs = ((reg[0] & 0x40) && L < 16) ? 0 : reg[8];
        int vs = ((reg[0] & 0x80) && x >= 192) ? 0 : vscroll_latch;
        int bx = (x - hs) & 0xFF;
        int by = (L + vs) % 224;
        int col = bx >> 3, px = bx & 7, row = by >> 3, py = by & 7;
        int ea = nt + (row * 32 + col) * 2;
        int e = vram[ea] | (vram[ea + 1] << 8);
        int tile = e & 0x1FF;
        if (e & 0x400) py = 7 - py;
        int bit = (e & 0x200) ? px : 7 - px;
        int pa = (tile * 32 + py * 4) & 0x3FFF;
        int ci = ((vram[pa] >> bit) & 1) | (((vram[pa + 1] >> bit) & 1) << 1) |
                 (((vram[pa + 2] >> bit) & 1) << 2) | (((vram[pa + 3] >> bit) & 1) << 3);
        line[x] = ci + ((e & 0x800) ? 16 : 0);
        prio[x] = (e & 0x1000) && ci;
    }
    /* sprites */
    int sat = (reg[5] & 0x7E) << 7;
    int h = (reg[1] & 2) ? 16 : 8;
    int count = 0;
    uint8_t spr[256]; memset(spr, 0, sizeof spr);
    for (int i = 0; i < 64; i++) {
        int y = vram[sat + i];
        if (y == 0xD0) break;
        int dy = (L - (y + 1)) & 0xFF;
        if (dy >= h) continue;
        if (++count > 8) { vstatus |= 0x40; sprite_ovf_lines++; break; }
        int sx = vram[sat + 128 + i * 2] - ((reg[0] & 8) ? 8 : 0);
        int n = vram[sat + 129 + i * 2];
        if (h == 16) n &= 0xFE;
        int tile = n + ((reg[6] & 4) ? 256 : 0) + (dy >= 8 ? 1 : 0);
        int pa = (tile * 32 + (dy & 7) * 4) & 0x3FFF;
        for (int px = 0; px < 8; px++) {
            int x = sx + px;
            if (x < 0 || x > 255) continue;
            int bit = 7 - px;
            int ci = ((vram[pa] >> bit) & 1) | (((vram[pa + 1] >> bit) & 1) << 1) |
                     (((vram[pa + 2] >> bit) & 1) << 2) | (((vram[pa + 3] >> bit) & 1) << 3);
            if (!ci) continue;
            if (spr[x]) { vstatus |= 0x20; continue; }
            spr[x] = 1;
            if (!prio[x]) line[x] = 16 + ci;
        }
    }
    for (int x = 0; x < 256; x++) {
        int ci = line[x];
        if ((reg[0] & 0x20) && x < 8) ci = backdrop;
        color(ci, fb[L][x]);
    }
}

static void save_ppm(const char *dir, int frame) {
    char fn[512]; snprintf(fn, sizeof fn, "%s/f%05d.ppm", dir, frame);
    FILE *f = fopen(fn, "wb"); if (!f) return;
    fprintf(f, "P6\n256 192\n255\n"); fwrite(fb, 1, sizeof fb, f); fclose(f);
}

/* ---- PSG -> WAV ---- */
static void write_wav(const char *fn, long long cycles_total) {
    const double clk = 3579545.0; const int rate = 44100;
    long long nsamp = (long long)(cycles_total / clk * rate);
    int16_t *buf = malloc(nsamp * 2);
    int per[4] = {1, 1, 1, 0x10}, vol[4] = {15, 15, 15, 15}, latch = 0;
    double cnt[4] = {0, 0, 0, 0}; int outp[4] = {1, 1, 1, 1};
    uint16_t lfsr = 0x8000; int noise_mode = 0, noise_rate = 0;
    static const double voltab[16] = {1, .794, .631, .501, .398, .316, .251, .2, .158, .126, .1, .079, .063, .05, .04, 0};
    int ev = 0;
    double ticks_per_sample = clk / 16.0 / rate;
    for (long long s = 0; s < nsamp; s++) {
        long long cyc = (long long)(s * clk / rate);
        while (ev < npsg && psgev[ev].cyc <= cyc) {
            uint8_t v = psgev[ev++].v;
            if (v & 0x80) {
                latch = (v >> 4) & 7; int ch = latch >> 1;
                if (latch & 1) vol[ch] = v & 15;
                else if (ch == 3) { noise_mode = (v >> 2) & 1; noise_rate = v & 3; lfsr = 0x8000; }
                else per[ch] = (per[ch] & 0x3F0) | (v & 15);
            } else {
                int ch = latch >> 1;
                if (latch & 1) vol[ch] = v & 15;
                else if (ch < 3) per[ch] = (per[ch] & 15) | ((v & 0x3F) << 4);
            }
        }
        double mix = 0;
        for (int c = 0; c < 3; c++) {
            int p = per[c] ? per[c] : 1;
            cnt[c] += ticks_per_sample;
            while (cnt[c] >= p) { cnt[c] -= p; outp[c] = -outp[c]; }
            if (p <= 1) outp[c] = 1;
            mix += outp[c] * voltab[vol[c]];
        }
        {
            int p = noise_rate == 3 ? (per[2] ? per[2] : 1) : (0x10 << noise_rate);
            cnt[3] += ticks_per_sample;
            while (cnt[3] >= p) {
                cnt[3] -= p;
                int fb_ = noise_mode ? (((lfsr) ^ (lfsr >> 3)) & 1) : (lfsr & 1);
                lfsr = (lfsr >> 1) | (fb_ << 15);
                outp[3] = (lfsr & 1) ? 1 : -1;
            }
            mix += outp[3] * voltab[vol[3]];
        }
        int v = (int)(mix * 6000);
        if (v > 32767) v = 32767; if (v < -32768) v = -32768;
        buf[s] = v;
    }
    FILE *f = fopen(fn, "wb");
    uint32_t dsz = nsamp * 2, rsz = 36 + dsz, sr = rate, br = rate * 2; uint16_t fmt = 1, ch = 1, ba = 2, bps = 16; uint32_t sixteen = 16;
    fwrite("RIFF", 1, 4, f); fwrite(&rsz, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f); fwrite(&sixteen, 4, 1, f);
    fwrite(&fmt, 2, 1, f); fwrite(&ch, 2, 1, f); fwrite(&sr, 4, 1, f); fwrite(&br, 4, 1, f); fwrite(&ba, 2, 1, f); fwrite(&bps, 2, 1, f);
    fwrite("data", 1, 4, f); fwrite(&dsz, 4, 1, f); fwrite(buf, 2, nsamp, f); fclose(f);
    free(buf);
}

/* ---- guion de mando ---- */
typedef struct { int a, b; uint8_t mask; int pause; } InEv;
static InEv inev[4096]; static int ninev;
static void load_input(const char *fn) {
    FILE *f = fopen(fn, "r"); if (!f) { perror(fn); exit(1); }
    char line[256];
    while (fgets(line, sizeof line, f)) {
        int a, b; char btn[64] = "";
        if (line[0] == '#') continue;
        if (sscanf(line, "%d %d %63s", &a, &b, btn) < 2) continue;
        uint8_t m = 0; int p = 0;
        for (char *c = btn; *c; c++) switch (*c) {
            case 'U': m |= 1; break; case 'D': m |= 2; break; case 'L': m |= 4; break; case 'R': m |= 8; break;
            case '1': m |= 16; break; case '2': m |= 32; break; case 'P': p = 1; break; }
        inev[ninev].a = a; inev[ninev].b = b; inev[ninev].mask = m; inev[ninev].pause = p; ninev++;
    }
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "uso: smsemu rom.sms [opciones]\n"); return 1; }
    int frames = 300, every = 0; const char *outdir = ".", *wav = NULL, *dump = NULL;
    int shots[1024], nshots = 0; int watch[16], nwatch = 0;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--frames")) frames = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--input")) load_input(argv[++i]);
        else if (!strcmp(argv[i], "--shot")) { char *s = argv[++i]; char *t = strtok(s, ","); while (t) { shots[nshots++] = atoi(t); t = strtok(NULL, ","); } }
        else if (!strcmp(argv[i], "--shotevery")) every = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--outdir")) outdir = argv[++i];
        else if (!strcmp(argv[i], "--wav")) wav = argv[++i];
        else if (!strcmp(argv[i], "--dumpram")) dump = argv[++i];
        else if (!strcmp(argv[i], "--pal")) nlines = 313;
        else if (!strcmp(argv[i], "--poke")) { sscanf(argv[++i], "%d:%x:%x", &pokef[npoke], &pokea[npoke], &pokev[npoke]); npoke++; }
        else if (!strcmp(argv[i], "--hold")) { sscanf(argv[++i], "%x:%x", &holda[nhold], &holdv[nhold]); nhold++; }
        else if (!strcmp(argv[i], "--trace")) tracepc[ntrace++] = strtol(argv[++i], NULL, 16);
        else if (!strcmp(argv[i], "--watch")) watch[nwatch++] = strtol(argv[++i], NULL, 0);
    }
    FILE *f = fopen(argv[1], "rb"); if (!f) { perror(argv[1]); return 1; }
    fseek(f, 0, SEEK_END); romsize = ftell(f); fseek(f, 0, SEEK_SET);
    rom = malloc(romsize < 0x4000 ? 0x4000 : romsize); memset(rom, 0xFF, romsize < 0x4000 ? 0x4000 : romsize);
    if (fread(rom, 1, romsize, f) != (size_t)romsize) return 1; fclose(f);
    if (romsize < 0x4000) romsize = 0x4000;
    nbanks = romsize / 0x4000;
    cpu.rd = rd; cpu.wr = wr; cpu.in = in; cpu.out = out; cpu.ctx = NULL;
    z80_reset(&cpu);
    int maxbusy = 0, maxbusy_frame = 0; long long busy_sum = 0;
    int prev_pause = 0;
    for (cur_frame = 0; cur_frame < frames; cur_frame++) {
        /* entrada */
        uint8_t m = 0; int p = 0;
        for (int i = 0; i < ninev; i++) if (cur_frame >= inev[i].a && cur_frame <= inev[i].b) { m |= inev[i].mask; p |= inev[i].pause; }
        joy1 = 0xFF & ~m; joy2 = 0xFF;
        for (int i = 0; i < npoke; i++) if (pokef[i] == cur_frame) ram[pokea[i] & 0x1FFF] = pokev[i];
        if (cur_frame > 400) for (int i = 0; i < nhold; i++) ram[holda[i] & 0x1FFF] = holdv[i];
        if (p && !prev_pause) z80_nmi(&cpu);
        prev_pause = p;
        int busy = 0;
        for (cur_line = 0; cur_line < nlines; cur_line++) {
            if (cur_line == 0) vscroll_latch = reg[9];
            if (cur_line < 192) render_line(cur_line);
            if (cur_line <= 192) {
                if (--line_counter < 0) { line_counter = reg[10]; line_pending = 1; }
            } else line_counter = reg[10];
            if (cur_line == 193) vstatus |= 0x80;
            int cyc = 0;
            while (cyc < 228) {
                if (((vstatus & 0x80) && (reg[1] & 0x20)) || (line_pending && (reg[0] & 0x10))) {
                    int c = z80_irq(&cpu); cyc += c; total_cycles += c; busy += c;
                }
                if (ntrace) for (int ti = 0; ti < ntrace; ti++) if (cpu.pc == tracepc[ti] && tracecnt[ti]++ < 5)
                    fprintf(stderr, "PC %04X frame %d line %d A=%02X BC=%02X%02X DE=%02X%02X HL=%02X%02X SP=%04X\n", cpu.pc, cur_frame, cur_line, cpu.a, cpu.b, cpu.c, cpu.d, cpu.e, cpu.h, cpu.l, cpu.sp);
                int was_halted = cpu.halted;
                int hadei = cpu.ei_delay;
                int c = z80_step(&cpu);
                if (hadei) cpu.ei_delay = 0;
                cyc += c; total_cycles += c;
                if (!was_halted) busy += c;
            }
        }
        int pct = busy * 100 / (228 * nlines);
        busy_sum += pct;
        if (pct > maxbusy && cur_frame > 2) { maxbusy = pct; maxbusy_frame = cur_frame; }
        int shoot = (every && cur_frame % every == 0);
        for (int i = 0; i < nshots; i++) if (shots[i] == cur_frame) shoot = 1;
        if (shoot) {
            save_ppm(outdir, cur_frame);
            if (nwatch) { printf("frame %d:", cur_frame); for (int i = 0; i < nwatch; i++) printf(" [%04X]=%02X", watch[i], ram[watch[i] & 0x1FFF]); printf("\n"); }
        }
    }
    printf("CPU: maximo %d%% (frame %d), medio %lld%%; PC final %04X; lineas con >8 sprites: %d; escrituras VRAM rapidas: %d\n",
           maxbusy, maxbusy_frame, busy_sum / (frames ? frames : 1), cpu.pc, sprite_ovf_lines, fast_vwrites);
    if (getenv("SMSDBG")) { fprintf(stderr, "regs:"); for (int i = 0; i < 11; i++) fprintf(stderr, " %02X", reg[i]); fprintf(stderr, " iff1=%d halted=%d sp=%04X vstatus=%02X\n", cpu.iff1, cpu.halted, cpu.sp, vstatus); }
    for (int ti = 0; ti < ntrace; ti++) fprintf(stderr, "PC %04X: %d veces\n", tracepc[ti], tracecnt[ti]);
    if (getenv("PSGLOG")) { FILE *pf = fopen(getenv("PSGLOG"), "w"); for (int i = 0; i < npsg; i++) fprintf(pf, "%lld %02X\n", psgev[i].cyc / (228 * nlines), psgev[i].v); fclose(pf); }
    if (wav) write_wav(wav, total_cycles);
    if (dump) { FILE *d = fopen(dump, "wb"); fwrite(ram, 1, 8192, d); fclose(d); }
    return 0;
}
