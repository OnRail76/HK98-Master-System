#!/usr/bin/env python3
"""make_assets.py - genera los recursos de HONG KONG 98 (Master System).

Salida en build/gen/:
  pal.inc          paletas comunes (sprites, texto, final)
  font_game.bin    fuente + iconos HUD (tile FONT_BASE)
  fontmap.inc      traduccion latin-1 -> tile
  sprites.bin      tiles de sprites estaticos
  wong.bin         fotogramas de Wong (banco comun)
  level1..5.bin    un banco de 16 KB por fase (disposicion fija, ver levelkit.py)
  defs.inc         constantes generadas
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from smsgfx import sms_color, encode_tile, grid, split_tiles, mirror, preview, tile_key, color_rgb
from art_sprites import *
from art_font import G as FONT, FONT_ORDER, ICONS
import levelkit
from levelkit import FONT_BASE, LV_BLK, LV_COLADDR, LV_HDR, LV_SPAWNS, LV_MAP, LV_TILES
from levels import LEVELS, canvas, rect, frame, disc, ptext

OUT = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
os.makedirs(OUT, exist_ok=True)
defs = []


def D(name, val):
    defs.append("%s EQU %d" % (name, val))


def pal(*cols):
    return [sms_color(*c) for c in cols]


K = (0, 0, 0)
PAL_SPR = pal(K, K, (3, 2, 1), (1, 0, 0), (0, 1, 2), (1, 2, 3), (3, 2, 0), (3, 3, 3),
              (3, 0, 2), (1, 3, 3), (3, 3, 0), (3, 0, 0), (2, 2, 2), (1, 1, 1), (3, 1, 0), (2, 1, 3))
PAL_TEXT = pal(K, K, (1, 0, 1), (0, 1, 2), (1, 1, 2), (3, 3, 1), (1, 1, 2), (0, 0, 1),
               (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (0, 0, 1), (1, 1, 2), (1, 1, 1), (2, 2, 2))
# final: apartamento de Wong
PAL_END = pal(K, K, (1, 0, 1), (2, 1, 1), (3, 2, 1), (3, 3, 1), (1, 1, 2), (0, 0, 1),
              (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (1, 0, 0), (2, 1, 0), (1, 1, 1), (2, 2, 2))


def pal_db(name, p):
    return "%s:\n    db %s\n" % (name, ','.join('$%02X' % c for c in p))


with open(os.path.join(OUT, 'pal.inc'), 'w') as f:
    f.write(pal_db('pal_spr', PAL_SPR))
    f.write(pal_db('pal_text', PAL_TEXT))
    f.write(pal_db('pal_end', PAL_END))

# =================================================================== FUENTE
font_tiles, font_index = [], {}
for ch in FONT_ORDER:
    font_index[ch] = FONT_BASE + len(font_tiles)
    font_tiles.append([[10 if c == '#' else 1 for c in row] for row in FONT[ch]])
icon_index = {}
for name in ['FACE', 'CELL_ON', 'CELL_OFF', 'RELAY_OFF', 'RELAY_ON', 'INF', 'X']:
    g = ICONS[name]
    m = {'#': 10, 'a': 11, '.': 1, 'r': 11}
    if name == 'FACE':
        m = {'#': 4, 'a': 11, '.': 1}
    icon_index[name] = FONT_BASE + len(font_tiles)
    font_tiles.append([[m[c] for c in row] for row in g])
ch_index = {}
for ch in ['C', 'H', '1', '2', '3']:
    ch_index[ch] = FONT_BASE + len(font_tiles)
    font_tiles.append([[9 if c == '#' else 1 for c in row] for row in FONT[ch]])
assert FONT_BASE + len(font_tiles) <= 256, len(font_tiles)
with open(os.path.join(OUT, 'font_game.bin'), 'wb') as f:
    for t in font_tiles:
        f.write(encode_tile(t))
D('FONT_BASE', FONT_BASE)
D('FONT_COUNT', len(font_tiles))
for k, v in icon_index.items():
    D('T_' + k, v)
for k, v in ch_index.items():
    D('T_CH_' + k, v)
fmap = [font_index[' ']] * 256
for ch, idx in font_index.items():
    if ord(ch) < 256:
        fmap[ord(ch)] = idx
for lc in 'abcdefghijklmnopqrstuvwxyz':
    fmap[ord(lc)] = font_index[lc.upper()]
for a, b in [('á', 'Á'), ('é', 'É'), ('í', 'Í'), ('ó', 'Ó'), ('ú', 'Ú'), ('ñ', 'Ñ'), ('ü', 'Ü')]:
    fmap[ord(a)] = font_index[b]
for code, name in {1: 'FACE', 2: 'CELL_ON', 3: 'CELL_OFF', 4: 'RELAY_OFF', 5: 'RELAY_ON', 6: 'INF', 7: 'X'}.items():
    fmap[code] = icon_index[name]
with open(os.path.join(OUT, 'fontmap.inc'), 'w') as f:
    f.write("font_map:\n")
    for i in range(0, 256, 16):
        f.write("    db %s\n" % ','.join(str(x) for x in fmap[i:i + 16]))

# =================================================================== NIVELES
for n, mk in enumerate(LEVELS, 1):
    L = mk()
    L.export(os.path.join(OUT, 'level%d.bin' % n))
    if '--preview' in sys.argv:
        for ch in range(3):
            L.preview(os.path.join(OUT, 'pv_l%d_ch%d.png' % (n, ch + 1)), ch)
for name, val in [('LV_BLK_TILE', LV_BLK), ('LV_BLK_CLS', LV_BLK + 0x100), ('LV_BLK_ALT', LV_BLK + 0x200),
                  ('LV_BLK_AUX', LV_BLK + 0x300), ('LV_COLADDR', LV_COLADDR), ('LV_HDR', LV_HDR),
                  ('LV_SPAWNS', LV_SPAWNS), ('LV_MAP', LV_MAP), ('LV_TILES', LV_TILES)]:
    D(name, val)
D('LV_W', levelkit.W)
D('ARENA_COL', levelkit.ARENA)
for n, v in [('C_EMPTY', 0), ('C_SOLID', 1), ('C_ONEWAY', 2), ('C_CH2', 3), ('C_CH3', 4), ('C_HAZ', 5),
             ('C_RELAY', 6), ('C_GATE', 7), ('C_HAZSOLID', 8)]:
    D(n, v)

# =================================================================== SPRITES
spr_tiles, spr_index = [], {}
WONG_SLOTS = 6
for _ in range(WONG_SLOTS):
    spr_tiles.append([[0] * 8 for _ in range(8)])


def chk(lines, w, h, name):
    assert len(lines) == h, (name, len(lines))
    for l in lines:
        assert len(l) == w, (name, l, len(l))


def add_sprite(name, lines, w, h):
    chk(lines, w, h, name)
    spr_index[name] = len(spr_tiles)
    for t in split_tiles(grid(lines, SPR_CMAP), w // 8, h // 8, order='rows'):
        spr_tiles.append(t)


for i, fr in enumerate(TV_FRAMES):
    add_sprite('TV%d' % i, fr, 16, 16)
for name, art in [('MASCOT0', MASCOT1), ('MASCOT1', MASCOT2), ('GHOST0', GHOST1), ('GHOST1', GHOST2),
                  ('EXPL0', EXPL1), ('EXPL1', EXPL2), ('PUFF0', PUFF1), ('PUFF1', PUFF2),
                  ('CLAW', CLAW), ('CLAWHOT', CLAW_HOT), ('INSP0', INSPECTOR1), ('INSP1', INSPECTOR2),
                  ('INSP2', INSPECTOR3), ('ROBOT0', ROBOT1), ('ROBOT1', ROBOT2), ('PRES0', PRESENTER1),
                  ('PRES1', PRESENTER2), ('ANT0', ANTENNA1), ('ANT1', ANTENNA2), ('WHEEL0', WHEEL1),
                  ('WHEEL1', WHEEL2)]:
    add_sprite(name, art, 16, 16)
add_sprite('HEADLINE', HEADLINE, 16, 8)
for name, art in [('BOLTH', BOLT_H), ('BOLTV', BOLT_V), ('COUPON', COUPON), ('BATTERY', BATTERY),
                  ('CHAIN', CHAIN), ('SPARK', SPARK), ('ORB', ORB), ('COIN', COIN), ('ARROW', ARROW)]:
    add_sprite(name, art, 8, 8)
assert len(spr_tiles) <= 192, len(spr_tiles)
with open(os.path.join(OUT, 'sprites.bin'), 'wb') as f:
    for t in spr_tiles[WONG_SLOTS:]:
        f.write(encode_tile(t))
D('SPR_STATIC_FIRST', WONG_SLOTS)
D('SPR_STATIC_COUNT', len(spr_tiles) - WONG_SLOTS)
for k, v in spr_index.items():
    D('S_' + k, v)
print("tiles de sprite: %d (max 192)" % len(spr_tiles))

wong_bin = bytearray()
for i, (name, lines) in enumerate(WONG_FRAMES):
    chk(lines, 16, 24, name)
    for t in split_tiles(grid(lines, SPR_CMAP), 2, 3, order='rows'):
        wong_bin += encode_tile(t)
    D('WF_' + name, i)
for i, (name, lines) in enumerate(WONG_FRAMES):
    for t in split_tiles(mirror(grid(lines, SPR_CMAP)), 2, 3, order='rows'):
        wong_bin += encode_tile(t)
D('WONG_NFRAMES', len(WONG_FRAMES))
open(os.path.join(OUT, 'wong.bin'), 'wb').write(wong_bin)

if '--preview' in sys.argv:
    frames = [grid(l, SPR_CMAP) for _, l in WONG_FRAMES]
    en = [grid(x, SPR_CMAP) for x in (INSPECTOR1, INSPECTOR2, INSPECTOR3, ROBOT1, ROBOT2, PRESENTER1, PRESENTER2,
                                       ANTENNA1, ANTENNA2, WHEEL1, WHEEL2)]
    small = [grid(x, SPR_CMAP) for x in (HEADLINE, ORB, COIN, ARROW)]
    preview([frames, en, small], PAL_SPR, 4, os.path.join(OUT, 'preview_sprites.png'))

with open(os.path.join(OUT, 'defs.inc'), 'w') as f:
    f.write("; generado por make_assets.py - no editar\n")
    f.write('\n'.join(defs) + '\n')
