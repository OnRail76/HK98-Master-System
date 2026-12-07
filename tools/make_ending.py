#!/usr/bin/env python3
"""make_ending.py - escenas del final de HONG KONG 98.

 1. Amanecer: Hong Kong entra en 1998 (fuegos artificiales, skyline).
 2. Apartamento de Wong: tele apagada (estatica) y tele encendida con 1997.
 3. Primer plano estilo anime: Wong flipando.
Cada escena: 32x18 tiles (filas 0-17 de pantalla), <= 176 tiles unicos (la fuente va
en el tile 176). Indices de paleta: 1 = negro y 10 = blanco (la fuente del juego).
"""
import os, sys, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from smsgfx import encode_tile, tile_key, sms_color, color_rgb
from art_font import G as FONT
from art_sprites import WONG_FRAMES, SPR_CMAP
from smsgfx import grid

OUT = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
ROWS = 18


def pal(*cols):
    return [sms_color(*c) for c in cols]


def text_px(d, x, y, txt, c, sx=1, sy=1):
    for i, ch in enumerate(txt):
        g = FONT[ch]
        for yy in range(8):
            for xx in range(8):
                if g[yy][xx] == '#':
                    d.rectangle([x + (i * 8 + xx) * sx, y + yy * sy, x + (i * 8 + xx) * sx + sx - 1, y + yy * sy + sy - 1], fill=c)


def tnum(i):
    # 0..175 debajo de la fuente; el resto, en la zona de sprites (256+), libre en el final
    return i if i < 176 else 256 + (i - 176)


def export(name, im, palette, maxtiles=368):
    px = im.load()
    tiles, idx, mp = [], {}, bytearray()
    for ty in range(ROWS):
        for tx in range(32):
            t = [[px[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
            k = tile_key(t)
            if k not in idx:
                idx[k] = len(tiles)
                tiles.append(t)
            n = tnum(idx[k])
            mp += bytes([n & 255, n >> 8])
    print("final %s: %d tiles" % (name, len(tiles)))
    assert len(tiles) <= maxtiles, name
    open(os.path.join(OUT, name + '_tiles.bin'), 'wb').write(b''.join(encode_tile(t) for t in tiles))
    open(os.path.join(OUT, name + '_map.bin'), 'wb').write(mp)
    prev = Image.new('RGB', (256, ROWS * 8))
    pp = prev.load()
    for y in range(ROWS * 8):
        for x in range(256):
            pp[x, y] = color_rgb(palette[px[x, y]])
    prev.resize((768, ROWS * 24), Image.NEAREST).save(os.path.join(OUT, 'pv_%s.png' % name))
    return len(tiles), tiles, idx


def lowres(w=128, h=72, c=0):
    return Image.new('P', (w, h), c)


def up2(im):
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


# ------------------------------------------------------------------ 1. amanecer de 1998
PAL_SUN = pal((0, 0, 1), (0, 0, 0), (1, 0, 1), (2, 0, 1), (3, 1, 1), (3, 2, 1), (3, 3, 1), (1, 0, 2),
              (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (2, 0, 2), (0, 1, 2), (3, 1, 0), (2, 3, 0))
FW_COLORS = [8, 9, 11, 15]          # colores que ciclan (fuegos artificiales)


def scene_sunrise():
    im = lowres()
    d = ImageDraw.Draw(im)
    bands = [0, 0, 7, 7, 2, 2, 12, 3, 3, 4, 4, 5, 5, 6]
    for i, c in enumerate(bands):
        d.rectangle([0, i * 5, 127, i * 5 + 4], fill=c)
    d.ellipse([52, 50, 76, 74], fill=6)                    # sol
    d.ellipse([56, 54, 72, 70], fill=10)
    r = random.Random(98)
    x = 0
    while x < 128:
        w = r.randrange(6, 14)
        h = r.randrange(14, 34)
        d.rectangle([x, 72 - h, x + w - 1, 71], fill=1)
        for wy in range(72 - h + 3, 70, 4):
            for wx in range(x + 2, x + w - 2, 3):
                if r.random() < 0.45:
                    d.point((wx, wy), fill=11)
        x += w + r.randrange(0, 2)
    # torre de antena
    d.rectangle([98, 22, 99, 50], fill=1)
    d.point((98, 21), fill=8)
    big = up2(im)
    D = ImageDraw.Draw(big)
    # fuegos artificiales (circulos de puntos; sus colores ciclan con la paleta)
    for (cx, cy, rr, c) in [(40, 30, 18, 8), (210, 26, 20, 9), (128, 18, 14, 11), (86, 50, 12, 15), (176, 54, 12, 8)]:
        import math
        for k in range(16):
            a = k * math.pi / 8
            for s in (0.5, 1.0):
                px_ = int(cx + math.cos(a) * rr * s)
                py_ = int(cy + math.sin(a) * rr * s)
                D.rectangle([px_ - 1, py_ - 1, px_, py_], fill=c)
    # 1998 grande
    text_px(D, 128 - 64 - 2, 66, "1998", 1, 4, 3)
    text_px(D, 128 - 64, 64, "1998", 11, 4, 3)
    return big


# ------------------------------------------------------------------ 2. apartamento
PAL_HOME = pal((0, 0, 0), (0, 0, 0), (1, 0, 1), (2, 1, 1), (3, 2, 1), (3, 3, 1), (1, 1, 2), (0, 0, 1),
               (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (1, 0, 0), (2, 1, 0), (1, 1, 1), (2, 2, 2))


def scene_home(tv_on):
    im = Image.new('P', (256, ROWS * 8), 3)
    d = ImageDraw.Draw(im)
    H = ROWS * 8
    d.rectangle([0, H - 20, 255, H - 1], fill=13)
    for x in range(0, 256, 24):
        d.line([x, H - 20, x, H - 1], fill=12)
    d.rectangle([0, H - 22, 255, H - 21], fill=2)
    # ventana: noche que empieza a clarear
    d.rectangle([16, 16, 87, 79], fill=7)
    d.rectangle([16, 60, 87, 79], fill=2)
    for x0, h in [(20, 30), (34, 22), (46, 36), (60, 26), (72, 32)]:
        d.rectangle([x0, 78 - h, x0 + 10, 78], fill=6)
        for yy in range(78 - h + 3, 76, 6):
            d.rectangle([x0 + 3, yy, x0 + 4, yy + 1], fill=5)
    d.rectangle([16, 16, 87, 79], outline=4, width=3)
    d.rectangle([50, 16, 52, 79], fill=4)
    # sofa
    d.rectangle([100, 66, 179, 75], fill=12)
    d.rectangle([104, 74, 175, 99], fill=12)
    d.rectangle([98, 74, 105, 101], fill=2)
    d.rectangle([174, 74, 181, 101], fill=2)
    d.rectangle([104, 82, 175, 84], fill=2)
    # Wong sentado
    wl = grid(WONG_FRAMES[0][1], SPR_CMAP)
    remap = {1: 1, 2: 4, 3: 12, 4: 6, 5: 9, 6: 11, 7: 10, 13: 14, 12: 15, 11: 8, 14: 11, 10: 5}
    for y in range(20):
        for x in range(16):
            c = wl[y][x]
            if c:
                im.putpixel((132 + x, 58 + y), remap.get(c, c))
    # televisor
    d.rectangle([194, 98, 241, 107], fill=2)
    d.rectangle([198, 50, 239, 97], fill=14)
    d.rectangle([198, 50, 239, 97], outline=1, width=2)
    d.rectangle([202, 54, 235, 85], fill=7)
    if tv_on:
        text_px(d, 203, 60, "1997", 9)
        text_px(d, 203, 72, "ENE.", 10)
    else:
        r = random.Random(7)
        for y in range(54, 86):
            for x in range(202, 236):
                if r.random() < 0.5:
                    im.putpixel((x, y), 15 if r.random() < 0.5 else 10)
    d.rectangle([205, 88, 210, 91], fill=8)
    d.rectangle([215, 88, 220, 91], fill=15)
    d.line([212, 40, 206, 49], fill=15, width=2)
    d.line([226, 40, 230, 49], fill=15, width=2)
    return im


# ------------------------------------------------------------------ 3. Wong anime
PAL_ANIME = pal((0, 0, 1), (0, 0, 0), (0, 1, 2), (2, 3, 3), (3, 2, 2), (3, 1, 1), (1, 0, 0), (2, 0, 0),
                (2, 0, 1), (3, 1, 2), (3, 3, 3), (3, 3, 0), (1, 3, 3), (1, 1, 3), (1, 0, 1), (2, 2, 3))


def scene_anime():
    im = lowres(128, 72, 0)
    d = ImageDraw.Draw(im)
    r = random.Random(1997)
    # lineas de velocidad horizontales
    for y in range(0, 72, 2):
        if r.random() < 0.6:
            x0 = r.randrange(0, 40)
            d.line([x0, y, x0 + r.randrange(8, 30), y], fill=2 if r.random() < 0.6 else 15)
            x1 = r.randrange(88, 128)
            d.line([x1 - r.randrange(8, 30), y, x1, y], fill=2 if r.random() < 0.6 else 15)
    cx = 64
    # pelo: picos
    spikes = [(30, 30), (26, 14), (38, 22), (40, 2), (52, 16), (60, 0), (68, 14), (80, 2), (86, 18), (100, 10), (96, 26), (104, 30)]
    d.polygon([(30, 34)] + spikes + [(100, 34)], fill=6)
    for (sx, sy) in spikes[1::2]:
        d.line([sx, sy + 2, sx + 4, sy + 12], fill=7)
    # cara
    d.ellipse([cx - 28, 18, cx + 28, 90], fill=4)
    d.polygon([(30, 34), (40, 22), (52, 30), (64, 20), (76, 30), (88, 22), (100, 34), (98, 26), (30, 26)], fill=6)
    # lineas de agobio en la frente
    for x in (52, 57, 62, 67, 72):
        d.line([x, 30, x, 38], fill=13)
    # cejas levantadas
    d.line([40, 34, 54, 30], fill=1, width=2)
    d.line([74, 30, 88, 34], fill=1, width=2)
    # ojos enormes con pupilas diminutas
    for ex in (47, 81):
        d.ellipse([ex - 10, 37, ex + 10, 55], fill=1)
        d.ellipse([ex - 9, 38, ex + 9, 54], fill=10)
        d.ellipse([ex - 2, 44, ex + 1, 47], fill=1)
    # boca abierta
    d.polygon([(48, 60), (80, 60), (74, 72), (54, 72)], fill=8)
    d.rectangle([50, 60, 78, 62], fill=10)
    d.ellipse([58, 66, 70, 72], fill=9)
    # gotas de sudor
    for (sx, sy) in [(30, 44), (98, 40), (102, 54)]:
        d.polygon([(sx, sy), (sx - 3, sy + 7), (sx + 3, sy + 7)], fill=12)
        d.ellipse([sx - 3, sy + 4, sx + 3, sy + 10], fill=12)
    big = up2(im)
    return big


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    n1, _, _ = export('end_sun', scene_sunrise(), PAL_SUN)
    # apartamento: dos mapas con el mismo juego de tiles
    off, on = scene_home(False), scene_home(True)
    tiles, idx, maps = [], {}, []
    for im in (off, on):
        p = im.load()
        mp = bytearray()
        for ty in range(ROWS):
            for tx in range(32):
                t = [[p[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
                k = tile_key(t)
                if k not in idx:
                    idx[k] = len(tiles)
                    tiles.append(t)
                n = tnum(idx[k])
                mp += bytes([n & 255, n >> 8])
        maps.append(mp)
    print("final end_home: %d tiles" % len(tiles))
    assert len(tiles) <= 368
    open(os.path.join(OUT, 'end_home_tiles.bin'), 'wb').write(b''.join(encode_tile(t) for t in tiles))
    open(os.path.join(OUT, 'end_home_map0.bin'), 'wb').write(maps[0])
    open(os.path.join(OUT, 'end_home_map1.bin'), 'wb').write(maps[1])
    for nm, im in (('end_home_off', off), ('end_home_on', on)):
        prev = Image.new('RGB', (256, ROWS * 8)); pp = prev.load(); p = im.load()
        for y in range(ROWS * 8):
            for x in range(256):
                pp[x, y] = color_rgb(PAL_HOME[p[x, y]])
        prev.resize((768, ROWS * 24), Image.NEAREST).save(os.path.join(OUT, 'pv_%s.png' % nm))
    n3, _, _ = export('end_anime', scene_anime(), PAL_ANIME)
    with open(os.path.join(OUT, 'ending.inc'), 'w') as f:
        f.write("END_SUN_NT EQU %d\nEND_HOME_NT EQU %d\nEND_ANIME_NT EQU %d\n" % (n1, len(tiles), n3))
        for nm, p in (('pal_sun', PAL_SUN), ('pal_home', PAL_HOME), ('pal_anime', PAL_ANIME)):
            f.write("%s:\n    db %s\n" % (nm, ','.join('$%02X' % c for c in p)))
        f.write("fw_colors:\n    db %s\n" % ','.join('$%02X' % sms_color(*c) for c in [(3, 0, 2), (1, 3, 3), (3, 2, 0), (2, 3, 0), (3, 3, 3), (3, 1, 0)]))
