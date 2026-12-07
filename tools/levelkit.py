"""levelkit.py - primitivas comunes para construir los niveles de HONG KONG 98.

Indices de paleta de fondo (iguales en todas las fases, el HUD depende de 1, 4, 9, 10 y 11):
 0 fondo   1 negro   2-4 estructuras   5 luces   6 suelo   7 suelo oscuro
 8 neon A  9 neon B (color del canal en el HUD)  10 blanco  11 oro
 12-13 plataformas CH2 (invisibles fuera de CH2)  14-15 estatica CH3 (se desvanece en CH3)
Clases de colision: ver C_* abajo.
"""
import random, struct
from smsgfx import encode_tile, tile_key, sms_color
from art_font import G as FONT
from reach_check import check as reach_check

C_EMPTY, C_SOLID, C_ONEWAY, C_CH2, C_CH3, C_HAZ, C_RELAY, C_GATE, C_HAZSOLID = range(9)
T = -1
FONT_BASE = 176
W, H, STREET, ARENA = 256, 22, 18, 224
T_TV, T_MASCOT, T_GHOST, T_BATTERY = 1, 2, 3, 4
T_INSPECTOR, T_ROBOT, T_PRESENTER, T_ANTENNA = 7, 8, 9, 10
CH1, CH2, CH3 = 1, 2, 4
DEFAULT_MASK = {T_TV: CH1 | CH2, T_MASCOT: CH2, T_GHOST: CH3, T_BATTERY: 7,
                T_INSPECTOR: CH1, T_ROBOT: CH1 | CH2, T_PRESENTER: CH1 | CH2, T_ANTENNA: 7}

# disposicion del banco de nivel (direcciones logicas en el slot 2)
LV_BLK = 0x8000
LV_COLADDR = 0x8400
LV_HDR = 0x8600
LV_SPAWNS = 0x8800
LV_MAP = 0x8A00
LV_TILES = 0xA000


def solid(c):
    return [[c] * 8 for _ in range(8)]


def overlay(base, ov):
    return [[ov[y][x] if ov[y][x] != T else base[y][x] for x in range(8)] for y in range(8)]


def cut(img, wt, ht):
    return [[[img[ty * 8 + y][tx * 8 + x] for x in range(8)] for y in range(8)] for ty in range(ht) for tx in range(wt)]


OVC = {'w': 10, 'd': 7, 'k': 1, 'l': 4, 'g': 6, 'm': 8, 'c': 9, 'y': 11, 'e': 13, 'f': 12,
       'a': 14, 'b': 15, 'Y': 5, '2': 2, '3': 3, '4': 4, '0': 0}


def ov_from(lines, cmap=OVC):
    return [[(T if ch == '.' else cmap[ch]) for ch in line] for line in lines]


def img_from(lines, cmap=OVC):
    return [[cmap[ch] for ch in line] for line in lines]


def font_mat(ch, fg=10, bg=1):
    return [[fg if c == '#' else bg for c in row] for row in FONT[ch]]


# ---------------------------------------------------------------- tiles genericos
def window(c, lit, light=5):
    t = solid(c)
    for y in range(1, 6):
        for x in range(1, 6):
            t[y][x] = light if lit else 1
    if lit:
        t[1][1] = 10
    return t


def roof(c, top=7):
    t = solid(c)
    t[0] = [top] * 8
    return t


def static_tile(seed, a=14, b=15):
    r = random.Random(seed)
    return [[(b if r.random() < 0.45 else a) for x in range(8)] for y in range(8)]


def glass_tile(variant):
    t = solid(14)
    for i in range(8):
        x = (i + variant * 3) % 8
        t[i][x] = 15
        if x + 1 < 8:
            t[i][x + 1] = 15
    t[0] = [15] * 8
    return t


LEDGE_M = ov_from(["wwwwwwww", "llllllll", ".l...l..", ".l...l..", ".l...l..", ".l...l..", "llllllll", "........"])
LEDGE_L = ov_from(["wwwwwwww", "llllllll", "ll...l..", "ll...l..", "ll...l..", "ll...l..", "llllllll", "........"])
LEDGE_R = ov_from(["wwwwwwww", "llllllll", ".l...lll", ".l...lll", ".l...lll", ".l...lll", "llllllll", "........"])
AWN_M = ov_from(["mmwwmmww", "mmwwmmww", "mmwwmmww", "mmwwmmww", "mmmmmmmm", ".mm..mm.", "........", "........"])
GIRDER_TOP = ov_from(["wwwwwwww", "llllllll", "l.l..l.l", ".l.ll.l.", ".l.ll.l.", "l.l..l.l", "llllllll", "........"])
P2_L = ov_from(["eeeeeeee", "efffffff", "eff.ffef", "effffeee", "efffffef", "efffffff", "eeeeeeee", "........"])
P2_M = ov_from(["eeeeeeee", "ffffffff", "fefff.ff", "eeeffeff", "fefffeff", "ffffffff", "eeeeeeee", "........"])
P2_R = ov_from(["eeeeeeee", "fffffffe", "ff.fffe.", "ffeffffe", "ffffefe.", "fffffffe", "eeeeeeee", "........"])
CRATE_IMG = ov_from([
    "kkkkkkkkkkkkkkkk",
    "kllllllllllllllk",
    "klwwwwwwwwwwwwlk",
    "kldddddddddddwlk",
    "klwwwwwwwwwwwwlk",
    "kldddddddddddwlk",
    "klwwwwwwwwwwwwlk",
    "kldddddddddddwlk",
    "klwwwwwwwwwwwwlk",
    "kllllllllllllllk",
    "kllllllllyylllll",
    "kllllllllllllllk",
    "kkkkkkkkkkkkkkkk",
    ".dd..........dd.",
    ".dd..........dd.",
    ".dd..........dd.",
])
BOX_IMG = ov_from([
    "kkkkkkkkkkkkkkkk",
    "kmmmmmmmmmmmmmmk",
    "kmwwwwwwwwwwwwmk",
    "kmwyyyywwyyyywmk",
    "kmwwwwwwwwwwwwmk",
    "kmmmmmmmmmmmmmmk",
    "k22222222222222k",
    "k2333333333333 2k".replace(' ', ''),
    "k23wwwwwwwwww32k",
    "k23wkkkkkkkkw32k",
    "k23wwwwwwwwww32k",
    "k23333333333332k",
    "k22222222222222k",
    "kkkkkkkkkkkkkkkk",
    ".kk..........kk.",
    ".kk..........kk.",
])
GATE = ov_from(["..mwwm..", "..mwwm..", "..mwcm..", "..mwwm..", "..mcwm..", "..mwwm..", "..mwwm..", "..mmmm.."])
GIRDER = ov_from(["dd....dd", "ddd..ddd", ".dd..dd.", "..dddd..", "..dddd..", ".dd..dd.", "ddd..ddd", "dd....dd"])


def relay_img(on):
    light = 'c' if on else 'k'
    bolt = 'y' if on else 'd'
    lines = [
        "......dddd......",
        "......d" + light * 2 + "d......",
        ".dddddddddddddd.",
        ".dllllllllllldd.",
        ".dlkkkkkkkkkldd.",
        ".dlkkkkyykkkldd.",
        ".dlkkkyykkkkldd.",
        ".dlkkyyyyyykldd.",
        ".dlkkkkkyykkldd.",
        ".dlkkkkyykkkldd.",
        ".dlkkkkykkkkldd.",
        ".dlkkkkkkkkkldd.",
        ".dllllllllllldd.",
        ".dddddddddddddd.",
        "..dd........dd..",
        "..dd........dd..",
    ]
    return ov_from([l.replace('y', bolt) for l in lines])


class Level:
    def __init__(self, num, name, pals, seed):
        self.num = num
        self.name = name
        self.pals = pals
        self.rng = random.Random(seed)
        self.bg = [[solid(0) for _ in range(H)] for _ in range(W)]
        self.fg = [[None] * H for _ in range(W)]
        self.cls = [[C_EMPTY] * H for _ in range(W)]
        self.alt = [[None] * H for _ in range(W)]
        self.aux = [[0] * H for _ in range(W)]
        self.relays = []
        self.spawns = []
        self.hints = []
        self.checkpoints = [2]
        self.nodes = []
        self.core = None          # (col, row, cerrado[4], abierto[4])
        # estilos sobreescribibles
        self.static_tiles = (static_tile(3), static_tile(7))
        self.hazard_tile = None
        self.block_tile = None
        self.block_top = None
        self.floor_rows = None

    # ---------------------------------------------- utilidades
    def sky_stars(self, x0, x1, r0, r1, p=0.05):
        s1 = solid(0); s1[3][2] = 7
        s2 = solid(0); s2[5][6] = 10; s2[2][1] = 7
        for x in range(x0, x1):
            for y in range(r0, r1):
                if self.rng.random() < p and self.fg[x][y] is None and \
                        all(c == 0 for row in self.bg[x][y] for c in row):
                    self.bg[x][y] = s1 if self.rng.random() < 0.7 else s2

    def floor(self, tiles_by_row):
        """tiles_by_row: funcion (x, i) -> tile para las filas STREET..H-1 (todas solidas)."""
        for x in range(W):
            for i, y in enumerate(range(STREET, H)):
                self.bg[x][y] = tiles_by_row(x, i)
                self.cls[x][y] = C_SOLID

    def put_ov(self, x, y, ov, k):
        self.fg[x][y] = ov
        self.cls[x][y] = k

    def ledge(self, x0, x1, row):
        for x in range(x0, x1 + 1):
            self.put_ov(x, row, LEDGE_L if x == x0 else LEDGE_R if x == x1 else LEDGE_M, C_ONEWAY)

    def awning(self, x0, x1, row):
        for x in range(x0, x1 + 1):
            self.put_ov(x, row, AWN_M, C_ONEWAY)

    def girder(self, x0, x1, row):
        for x in range(x0, x1 + 1):
            self.put_ov(x, row, GIRDER_TOP, C_ONEWAY)

    def p2(self, x0, x1, row):
        for x in range(x0, x1 + 1):
            self.put_ov(x, row, P2_L if x == x0 else P2_R if x == x1 else P2_M, C_CH2)

    def crate(self, x, row, img=CRATE_IMG):
        for i, t in enumerate(cut(img, 2, 2)):
            self.put_ov(x + i % 2, row + i // 2, t, C_SOLID)

    def block(self, x0, x1, r0, r1):
        for x in range(x0, x1 + 1):
            for y in range(r0, r1 + 1):
                self.bg[x][y] = self.block_top if y == r0 else self.block_tile
                self.fg[x][y] = None
                self.cls[x][y] = C_SOLID

    def static(self, x, r0, r1):
        for y in range(r0, r1 + 1):
            self.bg[x][y] = self.static_tiles[(x + y) % 2]
            self.fg[x][y] = None
            self.cls[x][y] = C_CH3

    def hazard(self, x0, x1):
        for x in range(x0, x1 + 1):
            self.bg[x][STREET] = self.hazard_tile
            self.cls[x][STREET] = C_HAZSOLID

    def pit(self, x0, x1, deco):
        for x in range(x0, x1 + 1):
            for y in range(STREET, H):
                self.bg[x][y] = deco(x, y - STREET)
                self.cls[x][y] = C_EMPTY

    def relay(self, x, row):
        idx = len(self.relays)
        off = cut(relay_img(False), 2, 2)
        on = cut(relay_img(True), 2, 2)
        for i in range(4):
            tx, ty = x + i % 2, row + i // 2
            self.fg[tx][ty] = off[i]
            self.alt[tx][ty] = overlay(self.bg[tx][ty], on[i])
            self.cls[tx][ty] = C_RELAY
            self.aux[tx][ty] = idx
        self.relays.append((x, row))

    def gate(self, x, r0, r1):
        for y in range(r0, r1 + 1):
            self.fg[x][y] = GATE
            self.alt[x][y] = self.bg[x][y]
            self.cls[x][y] = C_GATE

    def clear_bg(self, x0, x1, r0, r1):
        for x in range(x0, x1 + 1):
            for y in range(r0, r1 + 1):
                self.bg[x][y] = solid(0)
                self.fg[x][y] = None

    def enemy(self, col, typ, row_feet=STREET, dx=0, mask=None):
        y = 16 + row_feet * 8 - 16
        if typ == T_BATTERY:
            y = 16 + row_feet * 8 - 8
        if typ in (T_GHOST, T_PRESENTER):
            y -= 24
        if mask is None:
            mask = DEFAULT_MASK[typ]
        self.spawns.append((col * 8 + dx, y, typ, mask))

    def hint(self, col, txt):
        assert len(txt) <= 30, txt
        self.hints.append((col, txt))

    def paint_image(self, x0, y0, img, wt, ht, cls=None):
        for i, t in enumerate(cut(img, wt, ht)):
            tx, ty = x0 + i % wt, y0 + i // wt
            self.bg[tx][ty] = t
            self.fg[tx][ty] = None
            if cls is not None:
                self.cls[tx][ty] = cls

    def text(self, x0, y0, txt, fg=10, bg=1):
        for i, ch in enumerate(txt):
            self.bg[x0 + i][y0] = font_mat(ch, fg, bg)

    def set_core(self, col, row, closed_img, open_img):
        cc = cut(closed_img, 2, 2)
        co = cut(open_img, 2, 2)
        for i in range(4):
            self.bg[col + i % 2][row + i // 2] = cc[i]
        self.core = (col, row, cc, co)

    def add_node(self, col, row, alive_img, dead_img):
        a = cut(alive_img, 2, 2)
        d = cut(dead_img, 2, 2)
        for i in range(4):
            self.bg[col + i % 2][row + i // 2] = a[i]
        self.nodes.append((col, row, a, d))

    # ---------------------------------------------- exportacion
    def export(self, path):
        tiles, tindex = [], {}

        def addtile(pix):
            k = tile_key(pix)
            if k not in tindex:
                tindex[k] = len(tiles)
                tiles.append([list(r) for r in pix])
            return tindex[k]

        addtile(solid(0))
        probs = reach_check(self.cls, W, H, self.checkpoints[0], STREET, self.relays, ARENA - 5)
        for p in probs:
            print("SOFTLOCK fase %d:" % self.num, p)
        assert not probs, "fase %d: zonas sin retorno" % self.num
        from reach_check import channel_required
        for ch in (2, 3):
            assert channel_required(self.cls, W, H, self.checkpoints[0], STREET, self.relays, ARENA - 5, ch), \
                "fase %d: se puede completar sin usar CH%d" % (self.num, ch)
        blocks, block_list = {}, []
        mapdata = bytearray()
        for x in range(W):
            for y in range(H):
                t = overlay(self.bg[x][y], self.fg[x][y]) if self.fg[x][y] is not None else self.bg[x][y]
                ti = addtile(t)
                ai = addtile(self.alt[x][y]) if self.alt[x][y] is not None else ti
                key = (ti, self.cls[x][y], ai, self.aux[x][y])
                if key not in blocks:
                    blocks[key] = len(block_list)
                    block_list.append(key)
                mapdata.append(blocks[key])
        core_c = [addtile(t) for t in self.core[2]]
        core_o = [addtile(t) for t in self.core[3]]
        nodes = []
        for (c, r, a, d) in self.nodes:
            nodes.append((c, r, [addtile(t) for t in a], [addtile(t) for t in d]))
        print("fase %d: %d tiles (max %d), %d bloques, %d objetos, %d reles" %
              (self.num, len(tiles), FONT_BASE, len(block_list), len(self.spawns), len(self.relays)))
        assert len(tiles) <= FONT_BASE, "fase %d: demasiados tiles" % self.num
        assert len(block_list) <= 256
        assert len(self.spawns) <= 64
        assert len(self.relays) == 3
        bank = bytearray(16384)
        # tablas de bloques
        for i, (ti, k, ai, ax) in enumerate(block_list):
            bank[0x000 + i] = ti
            bank[0x100 + i] = k
            bank[0x200 + i] = ai
            bank[0x300 + i] = ax
        for x in range(W):
            struct.pack_into('<H', bank, 0x400 + x * 2, LV_MAP + x * H)
        hdr = 0x600
        for ch in range(3):
            bank[hdr + ch * 16:hdr + ch * 16 + 16] = bytes(self.pals[ch])
        struct.pack_into('<H', bank, hdr + 48, len(tiles))
        bank[hdr + 52:hdr + 56] = bytes(core_c)
        bank[hdr + 56:hdr + 60] = bytes(core_o)
        bank[hdr + 60] = self.core[0]
        bank[hdr + 61] = self.core[1]
        bank[hdr + 62] = ARENA
        bank[hdr + 63] = len(nodes)
        for i, (x, y) in enumerate(self.relays):
            bank[hdr + 64 + i * 2] = x
            bank[hdr + 65 + i * 2] = y
        cps = sorted(self.checkpoints)[:15] + [255]
        bank[hdr + 72:hdr + 72 + len(cps)] = bytes(cps)
        for i, (c, r, a, d) in enumerate(nodes):
            o = hdr + 88 + i * 10
            bank[o] = c
            bank[o + 1] = r
            bank[o + 2:o + 6] = bytes(a)
            bank[o + 6:o + 10] = bytes(d)
        # pistas
        hints = sorted(self.hints)
        sp = hdr + 176
        for i, (c, txt) in enumerate(hints):
            o = hdr + 128 + i * 3
            bank[o] = c
            struct.pack_into('<H', bank, o + 1, 0x8000 + sp)
            data = txt.encode('latin-1') + b'\0'
            bank[sp:sp + len(data)] = data
            sp += len(data)
        bank[hdr + 128 + len(hints) * 3] = 255
        assert sp <= 0x800, "demasiado texto de pistas"
        # objetos
        o = 0x800
        for (x, y, t, m) in sorted(self.spawns):
            struct.pack_into('<HBBB', bank, o, x, y, t, m)
            o += 5
        struct.pack_into('<H', bank, o, 0xFFFF)
        bank[LV_MAP - 0x8000:LV_MAP - 0x8000 + len(mapdata)] = mapdata
        tb = b''.join(encode_tile(t) for t in tiles)
        bank[LV_TILES - 0x8000:LV_TILES - 0x8000 + len(tb)] = tb
        open(path, 'wb').write(bank)
        self.tiles = tiles
        self.block_list = block_list
        self.mapdata = mapdata
        return len(tiles)

    def preview(self, path, chan=0):
        from PIL import Image
        from smsgfx import color_rgb
        P = self.pals[chan]
        img = Image.new('RGB', (W * 8, H * 8))
        px = img.load()
        for x in range(W):
            for y in range(H):
                t = self.tiles[self.block_list[self.mapdata[x * H + y]][0]]
                for yy in range(8):
                    for xx in range(8):
                        px[x * 8 + xx, y * 8 + yy] = color_rgb(P[t[yy][xx]])
        w2 = W * 4
        out = Image.new('RGB', (w2, H * 16))
        out.paste(img.crop((0, 0, w2, H * 8)), (0, 0))
        out.paste(img.crop((w2, 0, W * 8, H * 8)), (0, H * 8))
        out.save(path)
