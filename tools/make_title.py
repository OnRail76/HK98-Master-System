#!/usr/bin/env python3
"""make_title.py - pantalla de titulo de HONG KONG 98 dibujada para Master System.

Logotipo propio (no usa la caratula): "HONG KONG" con degradado amarillo-rojo, contorno
y sombra; un "98" enorme de neon (color 7, que el juego anima ciclando la paleta);
subtitulo y skyline nocturno. 256x144 (filas 0-17); la fuente del titulo va al final
de la VRAM (colores 15 sobre 0).
Salida: build/gen/title_tiles.bin, title_map.bin, title_font.bin, title.inc, preview_title.png
"""
import os, sys, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from smsgfx import encode_tile, tile_key, sms_color, color_rgb
from art_font import G as FONT, FONT_ORDER

OUT = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
ROWS = 18
FONT_N = len(FONT_ORDER)
TFONT = 448 - FONT_N


def pal(*cols):
    return [sms_color(*c) for c in cols]


PALETTE = pal((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 0, 2), (2, 0, 2), (1, 0, 1), (3, 3, 1), (3, 0, 2),
              (3, 0, 0), (3, 1, 0), (3, 2, 0), (3, 3, 1), (3, 3, 3), (1, 0, 1), (1, 3, 3), (3, 3, 3))
# 5 (edificios) un poco distinto del 2 para que no se mezclen
PALETTE[5] = sms_color(0, 0, 1)
PALETTE[13] = sms_color(1, 0, 1)


def glyph_mask(txt, sx, sy):
    w, h = len(txt) * 8 * sx, 8 * sy
    m = [[0] * w for _ in range(h)]
    for i, ch in enumerate(txt):
        g = FONT[ch]
        for yy in range(8):
            for xx in range(8):
                if g[yy][xx] == '#':
                    for a in range(sy):
                        for b in range(sx):
                            m[yy * sy + a][(i * 8 + xx) * sx + b] = 1
    return m


def stamp_logo(px, mask, x0, y0, color_fn, outline=0, shadow=13, sh=3):
    h, w = len(mask), len(mask[0])
    # sombra
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                px[x0 + x + sh, y0 + y + sh] = shadow
    # contorno
    for y in range(-1, h + 1):
        for x in range(-1, w + 1):
            if 0 <= y < h and 0 <= x < w and mask[y][x]:
                continue
            near = any(0 <= y + dy < h and 0 <= x + dx < w and mask[y + dy][x + dx]
                       for dy in (-1, 0, 1) for dx in (-1, 0, 1))
            if near:
                px[x0 + x, y0 + y] = outline
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                px[x0 + x, y0 + y] = color_fn(x, y)


def build():
    im = Image.new('P', (256, ROWS * 8), 1)
    d = ImageDraw.Draw(im)
    px = im.load()
    # cielo por bandas
    for y0, y1, c in [(0, 47, 1), (48, 71, 2), (72, 95, 3), (96, 111, 4)]:
        d.rectangle([0, y0, 255, y1], fill=c)
    r = random.Random(98)
    for _ in range(40):
        x, y = r.randrange(256), r.randrange(0, 60)
        px[x, y] = 12 if r.random() < 0.3 else 14
    # skyline
    x = 0
    while x < 256:
        w = r.randrange(12, 28)
        h = r.randrange(18, 44)
        d.rectangle([x, 143 - h, x + w - 1, 143], fill=5)
        for wy in range(143 - h + 4, 140, 6):
            for wx in range(x + 3, x + w - 3, 5):
                if r.random() < 0.4:
                    d.rectangle([wx, wy, wx + 1, wy + 2], fill=6)
        if r.random() < 0.35 and h > 26:
            sx = x + w // 2 - 2
            d.rectangle([sx, 143 - h + 6, sx + 4, 143 - h + 22], fill=0)
            d.rectangle([sx + 1, 143 - h + 7, sx + 3, 143 - h + 21], fill=7 if r.random() < 0.5 else 14)
        x += w + r.randrange(0, 4)
    # HONG KONG
    m = glyph_mask("HONG KONG", 3, 4)
    grad = [11, 11, 10, 10, 10, 9, 9, 8]
    stamp_logo(px, m, 128 - len(m[0]) // 2 - 1, 8, lambda x, y: grad[y * 8 // len(m)])
    # 98 de neon
    m = glyph_mask("98", 6, 5)
    stamp_logo(px, m, 128 - len(m[0]) // 2 - 2, 46,
               lambda x, y: 12 if y < 3 else 7, outline=0, shadow=13, sh=3)
    # subtitulo
    sub = "EL AÑO QUE NO EXISTIÓ"
    m = glyph_mask(sub, 1, 1)
    stamp_logo(px, m, 128 - len(m[0]) // 2, 92, lambda x, y: 14, outline=0, shadow=0, sh=1)
    return im


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    im = build()
    p = im.load()
    tiles, idx, mp = [], {}, bytearray()
    for ty in range(ROWS):
        for tx in range(32):
            t = [[p[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
            k = tile_key(t)
            if k not in idx:
                idx[k] = len(tiles)
                tiles.append(t)
            n = idx[k]
            mp += bytes([n & 255, n >> 8])
    print("titulo: %d tiles (max %d)" % (len(tiles), TFONT))
    assert len(tiles) <= TFONT
    open(os.path.join(OUT, 'title_tiles.bin'), 'wb').write(b''.join(encode_tile(t) for t in tiles))
    open(os.path.join(OUT, 'title_map.bin'), 'wb').write(mp)
    with open(os.path.join(OUT, 'title_font.bin'), 'wb') as f:
        for ch in FONT_ORDER:
            f.write(encode_tile([[15 if c == '#' else 0 for c in row] for row in FONT[ch]]))
    with open(os.path.join(OUT, 'title.inc'), 'w') as f:
        f.write("TITLE_NTILES EQU %d\nTITLE_FONT EQU %d\nTITLE_ROWS EQU %d\n" % (len(tiles), TFONT, ROWS))
        f.write("title_pal:\n    db %s\n" % ','.join('$%02X' % c for c in PALETTE))
        # ciclo de neon del 98 (color 7)
        f.write("title_neon:\n    db %s\n" % ','.join('$%02X' % sms_color(*c) for c in [(3, 0, 2), (3, 1, 3), (3, 0, 3), (3, 0, 1)]))
    prev = Image.new('RGB', (256, 192))
    pp = prev.load()
    for y in range(ROWS * 8):
        for x in range(256):
            pp[x, y] = color_rgb(PALETTE[p[x, y]])
    prev.resize((768, 576), Image.NEAREST).save(os.path.join(OUT, 'preview_title.png'))
