/* z80.c - nucleo Z80 para el emulador de pruebas de HONG KONG 98 */
#include <stdint.h>
#include <string.h>
#include "z80.h"

#define FS 0x80
#define FZ 0x40
#define FY 0x20
#define FH 0x10
#define FX 0x08
#define FP 0x04
#define FN 0x02
#define FC 0x01

static uint8_t szp[256], sz[256];
static int inited = 0;

static void init_tables(void) {
    for (int i = 0; i < 256; i++) {
        int p = 0;
        for (int b = 0; b < 8; b++) p ^= (i >> b) & 1;
        sz[i] = (i & 0x80) | (i == 0 ? FZ : 0) | (i & (FY | FX));
        szp[i] = sz[i] | (p ? 0 : FP);
    }
    inited = 1;
}

static const uint8_t cyc_main[256] = {
 4,10, 7, 6, 4, 4, 7, 4, 4,11, 7, 6, 4, 4, 7, 4,
 8,10, 7, 6, 4, 4, 7, 4,12,11, 7, 6, 4, 4, 7, 4,
 7,10,16, 6, 4, 4, 7, 4, 7,11,16, 6, 4, 4, 7, 4,
 7,10,13, 6,11,11,10, 4, 7,11,13, 6, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 7, 7, 7, 7, 7, 7, 4, 7, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 4, 4, 4, 4, 4, 4, 7, 4, 4, 4, 4, 4, 4, 4, 7, 4,
 5,10,10,10,10,11, 7,11, 5,10,10, 0,10,17, 7,11,
 5,10,10,11,10,11, 7,11, 5, 4,10,11,10, 0, 7,11,
 5,10,10,19,10,11, 7,11, 5, 4,10, 4,10, 0, 7,11,
 5,10,10, 4,10,11, 7,11, 5, 6,10, 4,10, 0, 7,11 };

#define RB(a) z->rd(z->ctx, (uint16_t)(a))
#define WB(a, v) z->wr(z->ctx, (uint16_t)(a), (uint8_t)(v))

static inline uint16_t RW(Z80 *z, uint16_t a) { return RB(a) | (RB(a + 1) << 8); }
static inline void WW(Z80 *z, uint16_t a, uint16_t v) { WB(a, v & 0xFF); WB(a + 1, v >> 8); }
static inline uint8_t FETCH(Z80 *z) { uint8_t v = RB(z->pc); z->pc++; return v; }
static inline uint16_t FETCHW(Z80 *z) { uint16_t v = RW(z, z->pc); z->pc += 2; return v; }
static inline void PUSH(Z80 *z, uint16_t v) { z->sp -= 2; WW(z, z->sp, v); }
static inline uint16_t POP(Z80 *z) { uint16_t v = RW(z, z->sp); z->sp += 2; return v; }

#define A z->a
#define F z->f

static inline void add8(Z80 *z, uint8_t v, int c) {
    int r = A + v + c;
    F = sz[r & 0xFF] | ((r >> 8) & FC) | ((A ^ v ^ r) & FH) |
        ((((A ^ ~v) & (A ^ r)) & 0x80) ? FP : 0);
    A = r;
}
static inline void sub8(Z80 *z, uint8_t v, int c) {
    int r = A - v - c;
    F = sz[r & 0xFF] | ((r >> 8) & FC) | FN | ((A ^ v ^ r) & FH) |
        ((((A ^ v) & (A ^ r)) & 0x80) ? FP : 0);
    A = r;
}
static inline void cp8(Z80 *z, uint8_t v) {
    int r = A - v;
    F = (sz[r & 0xFF] & ~(FY | FX)) | (v & (FY | FX)) | ((r >> 8) & FC) | FN | ((A ^ v ^ r) & FH) |
        ((((A ^ v) & (A ^ r)) & 0x80) ? FP : 0);
}
static inline void alu(Z80 *z, int op, uint8_t v) {
    switch (op) {
    case 0: add8(z, v, 0); break;
    case 1: add8(z, v, F & FC); break;
    case 2: sub8(z, v, 0); break;
    case 3: sub8(z, v, F & FC); break;
    case 4: A &= v; F = szp[A] | FH; break;
    case 5: A ^= v; F = szp[A]; break;
    case 6: A |= v; F = szp[A]; break;
    case 7: cp8(z, v); break;
    }
}
static inline uint8_t inc8(Z80 *z, uint8_t v) {
    uint8_t r = v + 1;
    F = (F & FC) | sz[r] | ((r & 0x0F) == 0 ? FH : 0) | (r == 0x80 ? FP : 0);
    return r;
}
static inline uint8_t dec8(Z80 *z, uint8_t v) {
    uint8_t r = v - 1;
    F = (F & FC) | sz[r] | FN | ((r & 0x0F) == 0x0F ? FH : 0) | (r == 0x7F ? FP : 0);
    return r;
}
static inline uint16_t add16(Z80 *z, uint16_t a, uint16_t b) {
    uint32_t r = a + b;
    F = (F & (FS | FZ | FP)) | ((r >> 16) & FC) | (((a ^ b ^ r) >> 8) & FH) | ((r >> 8) & (FY | FX));
    return r;
}
static inline uint16_t adc16(Z80 *z, uint16_t a, uint16_t b) {
    uint32_t r = a + b + (F & FC);
    F = ((r >> 8) & (FS | FY | FX)) | ((r & 0xFFFF) ? 0 : FZ) | ((r >> 16) & FC) |
        (((a ^ b ^ r) >> 8) & FH) | ((((a ^ ~b) & (a ^ r)) & 0x8000) ? FP : 0);
    return r;
}
static inline uint16_t sbc16(Z80 *z, uint16_t a, uint16_t b) {
    uint32_t r = a - b - (F & FC);
    F = ((r >> 8) & (FS | FY | FX)) | ((r & 0xFFFF) ? 0 : FZ) | ((r >> 16) & FC) | FN |
        (((a ^ b ^ r) >> 8) & FH) | ((((a ^ b) & (a ^ r)) & 0x8000) ? FP : 0);
    return r;
}
static uint8_t rot(Z80 *z, int op, uint8_t v) {
    uint8_t r, c;
    switch (op) {
    case 0: c = v >> 7; r = (v << 1) | c; break;
    case 1: c = v & 1; r = (v >> 1) | (c << 7); break;
    case 2: c = v >> 7; r = (v << 1) | (F & FC); break;
    case 3: c = v & 1; r = (v >> 1) | ((F & FC) << 7); break;
    case 4: c = v >> 7; r = v << 1; break;
    case 5: c = v & 1; r = (v >> 1) | (v & 0x80); break;
    case 6: c = v >> 7; r = (v << 1) | 1; break;
    default: c = v & 1; r = v >> 1; break;
    }
    F = szp[r] | c;
    return r;
}

/* lectura/escritura de r8 con indice 0..7 (6 = (HL) o (IX+d) con addr dada) */
static inline uint8_t getr(Z80 *z, int r, uint16_t addr) {
    switch (r) {
    case 0: return z->b; case 1: return z->c; case 2: return z->d; case 3: return z->e;
    case 4: return z->h; case 5: return z->l; case 6: return RB(addr); default: return A;
    }
}
static inline void setr(Z80 *z, int r, uint16_t addr, uint8_t v) {
    switch (r) {
    case 0: z->b = v; break; case 1: z->c = v; break; case 2: z->d = v; break; case 3: z->e = v; break;
    case 4: z->h = v; break; case 5: z->l = v; break; case 6: WB(addr, v); break; default: A = v;
    }
}
#define HL ((uint16_t)((z->h << 8) | z->l))
#define BC ((uint16_t)((z->b << 8) | z->c))
#define DE ((uint16_t)((z->d << 8) | z->e))
#define SETHL(v) do { uint16_t _v = (v); z->h = _v >> 8; z->l = _v; } while (0)
#define SETBC(v) do { uint16_t _v = (v); z->b = _v >> 8; z->c = _v; } while (0)
#define SETDE(v) do { uint16_t _v = (v); z->d = _v >> 8; z->e = _v; } while (0)

static inline uint16_t getrp(Z80 *z, int p) {
    switch (p) { case 0: return BC; case 1: return DE; case 2: return HL; default: return z->sp; }
}
static inline void setrp(Z80 *z, int p, uint16_t v) {
    switch (p) { case 0: SETBC(v); break; case 1: SETDE(v); break; case 2: SETHL(v); break; default: z->sp = v; }
}
static inline int cond(Z80 *z, int c) {
    switch (c) {
    case 0: return !(F & FZ); case 1: return F & FZ; case 2: return !(F & FC); case 3: return F & FC;
    case 4: return !(F & FP); case 5: return F & FP; case 6: return !(F & FS); default: return F & FS;
    }
}

void z80_reset(Z80 *z) {
    if (!inited) init_tables();
    z->pc = 0; z->sp = 0xFFFF; z->a = 0xFF; z->f = 0xFF;
    z->iff1 = z->iff2 = 0; z->im = 0; z->halted = 0; z->ei_delay = 0;
    z->ix = z->iy = 0xFFFF; z->i = 0; z->r = 0;
}

static int exec_cb(Z80 *z) {
    uint8_t op = FETCH(z);
    int x = op >> 6, y = (op >> 3) & 7, r = op & 7;
    uint8_t v = getr(z, r, HL);
    if (x == 0) { setr(z, r, HL, rot(z, y, v)); return r == 6 ? 15 : 8; }
    if (x == 1) {
        uint8_t t = v & (1 << y);
        F = (F & FC) | FH | (t ? 0 : (FZ | FP)) | (t & FS) | (v & (FY | FX));
        return r == 6 ? 12 : 8;
    }
    if (x == 2) setr(z, r, HL, v & ~(1 << y));
    else setr(z, r, HL, v | (1 << y));
    return r == 6 ? 15 : 8;
}

static int exec_ed(Z80 *z) {
    uint8_t op = FETCH(z);
    int x = op >> 6, y = (op >> 3) & 7, zz = op & 7, p = y >> 1, q = y & 1;
    if (x == 1) {
        switch (zz) {
        case 0: { uint8_t v = z->in(z->ctx, z->c); if (y != 6) setr(z, y, 0, v); F = (F & FC) | szp[v]; return 12; }
        case 1: z->out(z->ctx, z->c, y == 6 ? 0 : getr(z, y, 0)); return 12;
        case 2: if (q == 0) SETHL(sbc16(z, HL, getrp(z, p))); else SETHL(adc16(z, HL, getrp(z, p))); return 15;
        case 3: { uint16_t nn = FETCHW(z); if (q == 0) WW(z, nn, getrp(z, p)); else setrp(z, p, RW(z, nn)); return 20; }
        case 4: { uint8_t t = A; A = 0; sub8(z, t, 0); return 8; }
        case 5: z->pc = POP(z); z->iff1 = z->iff2; return 14;
        case 6: z->im = (y & 3) == 0 ? 0 : ((y & 3) == 2 ? 1 : 2); if ((y&3)==1) z->im=0; if ((y&3)==3) z->im=2; return 8;
        case 7:
            switch (y) {
            case 0: z->i = A; return 9;
            case 1: z->r = A; return 9;
            case 2: A = z->i; F = (F & FC) | sz[A] | (z->iff2 ? FP : 0); return 9;
            case 3: A = z->r; F = (F & FC) | sz[A] | (z->iff2 ? FP : 0); return 9;
            case 4: { uint8_t m = RB(HL); WB(HL, (A << 4) | (m >> 4)); A = (A & 0xF0) | (m & 0x0F); F = (F & FC) | szp[A]; return 18; }
            case 5: { uint8_t m = RB(HL); WB(HL, (m << 4) | (A & 0x0F)); A = (A & 0xF0) | (m >> 4); F = (F & FC) | szp[A]; return 18; }
            default: return 8;
            }
        }
    }
    if (x == 2 && y >= 4 && zz <= 3) {
        int inc = (y & 1) ? -1 : 1;
        int rep = y >= 6;
        switch (zz) {
        case 0: { /* LDI/LDD */
            uint8_t v = RB(HL); WB(DE, v);
            SETHL(HL + inc); SETDE(DE + inc); SETBC(BC - 1);
            F = (F & (FS | FZ | FC)) | (BC ? FP : 0);
            if (rep && BC) { z->pc -= 2; return 21; }
            return 16;
        }
        case 1: { /* CPI/CPD */
            uint8_t v = RB(HL); int r = A - v;
            SETHL(HL + inc); SETBC(BC - 1);
            F = (F & FC) | (sz[r & 0xFF] & ~(FY|FX)) | FN | ((A ^ v ^ r) & FH) | (BC ? FP : 0);
            if (rep && BC && r != 0) { z->pc -= 2; return 21; }
            return 16;
        }
        case 2: { /* INI/IND */
            uint8_t v = z->in(z->ctx, z->c); WB(HL, v);
            SETHL(HL + inc); z->b--;
            F = (z->b ? 0 : FZ) | FN;
            if (rep && z->b) { z->pc -= 2; return 21; }
            return 16;
        }
        case 3: { /* OUTI/OUTD */
            uint8_t v = RB(HL); z->b--; z->out(z->ctx, z->c, v);
            SETHL(HL + inc);
            F = (z->b ? 0 : FZ) | FN;
            if (rep && z->b) { z->pc -= 2; return 21; }
            return 16;
        }
        }
    }
    return 8; /* NOP de ED */
}

/* DD/FD: idx apunta a ix o iy */
static int exec_idx(Z80 *z, uint16_t *idx) {
    uint8_t op = FETCH(z);
    switch (op) {
    case 0x09: case 0x19: case 0x29: case 0x39: {
        int p = (op >> 4) & 3;
        uint16_t v = p == 2 ? *idx : getrp(z, p);
        *idx = add16(z, *idx, v); return 15;
    }
    case 0x21: *idx = FETCHW(z); return 14;
    case 0x22: WW(z, FETCHW(z), *idx); return 20;
    case 0x2A: *idx = RW(z, FETCHW(z)); return 20;
    case 0x23: (*idx)++; return 10;
    case 0x2B: (*idx)--; return 10;
    case 0x34: { int8_t d = FETCH(z); uint16_t a = *idx + d; WB(a, inc8(z, RB(a))); return 23; }
    case 0x35: { int8_t d = FETCH(z); uint16_t a = *idx + d; WB(a, dec8(z, RB(a))); return 23; }
    case 0x36: { int8_t d = FETCH(z); uint8_t n = FETCH(z); WB(*idx + d, n); return 19; }
    case 0xE1: *idx = POP(z); return 14;
    case 0xE5: PUSH(z, *idx); return 15;
    case 0xE3: { uint16_t t = RW(z, z->sp); WW(z, z->sp, *idx); *idx = t; return 23; }
    case 0xE9: z->pc = *idx; return 8;
    case 0xF9: z->sp = *idx; return 10;
    case 0xCB: {
        int8_t d = FETCH(z); uint8_t op2 = FETCH(z);
        uint16_t a = *idx + d;
        int x = op2 >> 6, y = (op2 >> 3) & 7, r = op2 & 7;
        uint8_t v = RB(a), res;
        if (x == 0) res = rot(z, y, v);
        else if (x == 1) {
            uint8_t t = v & (1 << y);
            F = (F & FC) | FH | (t ? 0 : (FZ | FP)) | (t & FS) | ((a >> 8) & (FY | FX));
            return 20;
        } else if (x == 2) res = v & ~(1 << y);
        else res = v | (1 << y);
        WB(a, res);
        if (r != 6) setr(z, r, 0, res);
        return 23;
    }
    }
    /* instrucciones con (HL) -> (IX+d) */
    int x = op >> 6, y = (op >> 3) & 7, r = op & 7;
    if (x == 1 && op != 0x76 && (y == 6 || r == 6)) {
        int8_t d = FETCH(z); uint16_t a = *idx + d;
        if (y == 6) WB(a, getr(z, r, 0));
        else setr(z, y, 0, RB(a));
        return 19;
    }
    if (x == 2 && r == 6) {
        int8_t d = FETCH(z); alu(z, y, RB(*idx + d)); return 19;
    }
    /* IXH/IXL no documentados: no soportados; ejecutar como sin prefijo */
    z->pc--;
    return 4 + z80_step(z);
}

int z80_step(Z80 *z) {
    if (z->halted) return 4;
    uint8_t op = FETCH(z);
    z->r = (z->r & 0x80) | ((z->r + 1) & 0x7F);
    int cyc = cyc_main[op];
    int x = op >> 6, y = (op >> 3) & 7, zz = op & 7, p = y >> 1, q = y & 1;
    switch (x) {
    case 0:
        switch (zz) {
        case 0:
            switch (y) {
            case 0: break;
            case 1: { uint8_t t; t = A; A = z->a_; z->a_ = t; t = F; F = z->f_; z->f_ = t; break; }
            case 2: { int8_t d = FETCH(z); z->b--; if (z->b) { z->pc += d; cyc = 13; } break; }
            case 3: { int8_t d = FETCH(z); z->pc += d; break; }
            default: { int8_t d = FETCH(z); if (cond(z, y - 4)) { z->pc += d; cyc = 12; } break; }
            }
            break;
        case 1:
            if (q == 0) setrp(z, p, FETCHW(z));
            else SETHL(add16(z, HL, getrp(z, p)));
            break;
        case 2:
            switch (y) {
            case 0: WB(BC, A); break;
            case 1: A = RB(BC); break;
            case 2: WB(DE, A); break;
            case 3: A = RB(DE); break;
            case 4: WW(z, FETCHW(z), HL); break;
            case 5: SETHL(RW(z, FETCHW(z))); break;
            case 6: WB(FETCHW(z), A); break;
            case 7: A = RB(FETCHW(z)); break;
            }
            break;
        case 3:
            if (q == 0) setrp(z, p, getrp(z, p) + 1); else setrp(z, p, getrp(z, p) - 1);
            break;
        case 4: setr(z, y, HL, inc8(z, getr(z, y, HL))); break;
        case 5: setr(z, y, HL, dec8(z, getr(z, y, HL))); break;
        case 6: { uint8_t n = FETCH(z); setr(z, y, HL, n); break; }
        case 7:
            switch (y) {
            case 0: { uint8_t c = A >> 7; A = (A << 1) | c; F = (F & (FS | FZ | FP)) | (A & (FY | FX)) | c; break; }
            case 1: { uint8_t c = A & 1; A = (A >> 1) | (c << 7); F = (F & (FS | FZ | FP)) | (A & (FY | FX)) | c; break; }
            case 2: { uint8_t c = A >> 7; A = (A << 1) | (F & FC); F = (F & (FS | FZ | FP)) | (A & (FY | FX)) | c; break; }
            case 3: { uint8_t c = A & 1; A = (A >> 1) | ((F & FC) << 7); F = (F & (FS | FZ | FP)) | (A & (FY | FX)) | c; break; }
            case 4: { /* DAA */
                uint8_t c = 0, a = A, cor = 0;
                if ((F & FH) || (a & 0x0F) > 9) cor |= 0x06;
                if ((F & FC) || a > 0x99) { cor |= 0x60; c = FC; }
                if (F & FN) { F = (F & FN); uint8_t r = a - cor; F |= ((a ^ r) & FH); A = r; }
                else { uint8_t r = a + cor; F = ((a ^ r) & FH); A = r; }
                F = (F & (FH | FN)) | szp[A] | c;
                break;
            }
            case 5: A = ~A; F = (F & (FS | FZ | FP | FC)) | FH | FN | (A & (FY | FX)); break;
            case 6: F = (F & (FS | FZ | FP)) | FC | (A & (FY | FX)); break;
            case 7: F = ((F & (FS | FZ | FP | FC)) | ((F & FC) ? FH : 0) | (A & (FY | FX))) ^ FC; break;
            }
            break;
        }
        break;
    case 1:
        if (op == 0x76) { z->halted = 1; break; }
        setr(z, y, HL, getr(z, zz, HL));
        break;
    case 2:
        alu(z, y, getr(z, zz, HL));
        break;
    case 3:
        switch (zz) {
        case 0: if (cond(z, y)) { z->pc = POP(z); cyc = 11; } break;
        case 1:
            if (q == 0) {
                uint16_t v = POP(z);
                if (p == 3) { A = v >> 8; F = v; } else setrp(z, p, v);
            } else {
                switch (p) {
                case 0: z->pc = POP(z); break;
                case 1: { uint16_t t; t = BC; SETBC(z->bc_); z->bc_ = t; t = DE; SETDE(z->de_); z->de_ = t; t = HL; SETHL(z->hl_); z->hl_ = t; break; }
                case 2: z->pc = HL; break;
                case 3: z->sp = HL; break;
                }
            }
            break;
        case 2: { uint16_t nn = FETCHW(z); if (cond(z, y)) z->pc = nn; break; }
        case 3:
            switch (y) {
            case 0: z->pc = FETCHW(z); break;
            case 1: cyc = exec_cb(z); break;
            case 2: { uint8_t n = FETCH(z); z->out(z->ctx, n, A); break; }
            case 3: { uint8_t n = FETCH(z); A = z->in(z->ctx, n); break; }
            case 4: { uint16_t t = RW(z, z->sp); WW(z, z->sp, HL); SETHL(t); break; }
            case 5: { uint16_t t = DE; SETDE(HL); SETHL(t); break; }
            case 6: z->iff1 = z->iff2 = 0; break;
            case 7: z->iff1 = z->iff2 = 1; z->ei_delay = 1; break;
            }
            break;
        case 4: { uint16_t nn = FETCHW(z); if (cond(z, y)) { PUSH(z, z->pc); z->pc = nn; cyc = 17; } break; }
        case 5:
            if (q == 0) {
                uint16_t v = p == 3 ? (uint16_t)((A << 8) | F) : getrp(z, p);
                PUSH(z, v);
            } else {
                switch (p) {
                case 0: { uint16_t nn = FETCHW(z); PUSH(z, z->pc); z->pc = nn; break; }
                case 1: cyc = exec_idx(z, &z->ix); break;
                case 2: cyc = exec_ed(z); break;
                case 3: cyc = exec_idx(z, &z->iy); break;
                }
            }
            break;
        case 6: alu(z, y, FETCH(z)); break;
        case 7: PUSH(z, z->pc); z->pc = y * 8; break;
        }
        break;
    }
    return cyc;
}

int z80_irq(Z80 *z) {
    if (!z->iff1 || z->ei_delay) return 0;
    if (z->halted) { z->halted = 0; }
    z->iff1 = z->iff2 = 0;
    PUSH(z, z->pc);
    z->pc = 0x38; /* IM 1 (SMS) */
    return 13;
}

int z80_nmi(Z80 *z) {
    if (z->halted) z->halted = 0;
    z->iff2 = z->iff1; z->iff1 = 0;
    PUSH(z, z->pc);
    z->pc = 0x66;
    return 11;
}
