#ifndef Z80_H
#define Z80_H
#include <stdint.h>
typedef struct Z80 {
    uint8_t a, f, b, c, d, e, h, l;
    uint8_t a_, f_;
    uint16_t bc_, de_, hl_;
    uint16_t ix, iy, sp, pc;
    uint8_t i, r, iff1, iff2, im, halted, ei_delay;
    void *ctx;
    uint8_t (*rd)(void *ctx, uint16_t a);
    void (*wr)(void *ctx, uint16_t a, uint8_t v);
    uint8_t (*in)(void *ctx, uint8_t port);
    void (*out)(void *ctx, uint8_t port, uint8_t v);
} Z80;
void z80_reset(Z80 *z);
int z80_step(Z80 *z);
int z80_irq(Z80 *z);
int z80_nmi(Z80 *z);
#endif
