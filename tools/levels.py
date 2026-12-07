"""levels.py - definicion de las cinco fases de HONG KONG 98 y sus arenas de jefe."""
from levelkit import *
from smsgfx import sms_color
from art_font import G as FONT


def pal(*cols):
    return [sms_color(*c) for c in cols]


K = (0, 0, 0)


# ---------------------------------------------------------------- dibujo en matrices de pixeles
def canvas(w, h, c=1):
    return [[c] * w for _ in range(h)]


def rect(img, x, y, w, h, c):
    for yy in range(max(0, y), min(len(img), y + h)):
        for xx in range(max(0, x), min(len(img[0]), x + w)):
            img[yy][xx] = c


def frame(img, x, y, w, h, c, t=1):
    rect(img, x, y, w, t, c); rect(img, x, y + h - t, w, t, c)
    rect(img, x, y, t, h, c); rect(img, x + w - t, y, t, h, c)


def disc(img, cx, cy, r, c, ry=None):
    ry = ry or r
    for y in range(len(img)):
        for x in range(len(img[0])):
            if ((x - cx) / r) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                img[y][x] = c


def ring(img, cx, cy, r, c, w=2):
    for y in range(len(img)):
        for x in range(len(img[0])):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if r - w < d <= r:
                img[y][x] = c


def ptext(img, x, y, txt, c):
    for i, ch in enumerate(txt):
        g = FONT[ch]
        for yy in range(8):
            for xx in range(8):
                if g[yy][xx] == '#':
                    if 0 <= y + yy < len(img) and 0 <= x + i * 8 + xx < len(img[0]):
                        img[y + yy][x + i * 8 + xx] = c


def eye_img(iris=8, ring_c=9):
    im = canvas(16, 16, 1)
    disc(im, 7.5, 7.5, 8, ring_c)
    disc(im, 7.5, 7.5, 6.5, 10)
    disc(im, 7.5, 7.5, 3.6, iris, 4.6)
    disc(im, 7.5, 7.5, 1.6, 1)
    im[5][5] = im[5][6] = 10
    return im


def shutter_img(c1=4, c2=10, edge=7):
    im = canvas(16, 16, edge)
    for y in range(1, 15):
        for x in range(1, 15):
            im[y][x] = c1 if y % 3 else c2
    return im


def mouth_img(open_):
    im = canvas(16, 16, 2)
    rect(im, 0, 0, 16, 2, 7)
    if open_:
        rect(im, 1, 3, 14, 11, 1)
        for x in range(1, 15, 3):
            rect(im, x, 3, 2, 3, 10)
            rect(im, x + 1, 11, 2, 3, 10)
        rect(im, 4, 8, 8, 3, 8)
    else:
        rect(im, 1, 7, 14, 2, 1)
        for x in range(2, 14, 3):
            im[6][x] = 10
            im[9][x + 1] = 10
    return im


def sign(L, x0, y0, txt, fg, border, bg=1):
    """Cartel con el texto centrado: 1 tile de margen a cada lado, 16 px de alto."""
    wt = len(txt) + 2
    for dx in list(range(0, 10)) + list(range(-1, -10, -1)):
        xs = x0 + dx
        if all(L.cls[x][y] == C_EMPTY and L.fg[x][y] is None and L.alt[x][y] is None
               for x in range(xs, xs + wt) for y in (y0, y0 + 1)):
            x0 = xs
            break
    else:
        return 0
    w = (len(txt) + 2) * 8
    img = canvas(w, 16, bg)
    frame(img, 0, 0, w, 16, border)
    frame(img, 2, 2, w - 4, 12, bg)
    ptext(img, 8, 4, txt, fg)
    for i, t in enumerate(cut(img, len(txt) + 2, 2)):
        L.bg[x0 + i % (len(txt) + 2)][y0 + i // (len(txt) + 2)] = t
    return len(txt) + 2


# ================================================================ FASE 1: CALLE DE LOS MIL ANUNCIOS
def level1():
    L = Level(1, "CALLE DE LOS MIL ANUNCIOS", [
        pal((0, 0, 1), K, (1, 0, 1), (0, 1, 2), (1, 1, 2), (3, 3, 1), (1, 1, 2), (0, 0, 1),
            (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (0, 0, 1), (1, 1, 2), (1, 1, 1), (2, 2, 2)),
        pal((1, 0, 1), K, (2, 0, 1), (2, 0, 2), (3, 1, 2), (3, 3, 0), (2, 1, 2), (1, 0, 1),
            (3, 3, 0), (3, 0, 0), (3, 3, 3), (3, 2, 0), (3, 0, 3), (3, 3, 0), (1, 1, 1), (2, 2, 2)),
        pal((0, 1, 1), K, (1, 1, 2), (0, 2, 2), (2, 2, 3), (2, 3, 3), (1, 2, 2), (0, 1, 1),
            (1, 3, 3), (2, 1, 3), (3, 3, 3), (3, 2, 0), (0, 1, 1), (0, 2, 2), (0, 1, 1), (1, 2, 2))], 1998)
    rng = L.rng
    fgw = solid(6)
    for y in (3, 7):
        fgw[y] = [7] * 8
    fgw[1][3] = 7; fgw[2][3] = 7; fgw[5][7] = 7; fgw[6][7] = 7
    top = [r[:] for r in fgw]; top[0] = [10] * 8; top[1] = [4] * 8
    L.block_tile, L.block_top = fgw, top
    pud = solid(6); pud[0] = [4] * 8; pud[1] = [4] * 8
    for y in range(4):
        pud[y] = [9] * 8
    for (x, y) in [(1, 0), (4, 1), (6, 0), (2, 2), (5, 3)]:
        pud[y][x] = 10
    pud[4] = [7, 9, 9, 7, 9, 9, 9, 7]
    L.hazard_tile = pud

    def neon_sign(border, glyph, seed):
        r = random.Random(seed)
        img = canvas(16, 32, 1)
        frame(img, 0, 0, 16, 32, border)
        for gi in range(3):
            oy = 2 + gi * 10
            for _ in range(5):
                if r.random() < 0.5:
                    y = oy + r.randrange(0, 8); x0 = 3 + r.randrange(0, 4); x1 = x0 + r.randrange(3, 8)
                    for x in range(x0, min(x1, 13)):
                        img[y][x] = glyph
                else:
                    x = 3 + r.randrange(0, 10); y0 = oy + r.randrange(0, 3); y1 = y0 + r.randrange(3, 8)
                    for y in range(y0, min(y1, oy + 9)):
                        img[y][x] = glyph
        return img

    def bigscreen():
        img = canvas(24, 16, 7)
        rect(img, 2, 2, 20, 12, 9)
        for y in range(2, 14, 2):
            for x in range(2, 22):
                if (x + y) % 5 == 0:
                    img[y][x] = 10
        for x in (7, 8, 15, 16):
            img[6][x] = 1; img[7][x] = 1
        img[5][6] = img[5][7] = 1; img[5][16] = img[5][17] = 1
        rect(img, 8, 10, 8, 1, 1); img[11][8] = img[11][15] = 1
        return img

    no_bldg = [(50, 60), (88, 100), (186, 194), (224, 256)]

    def in_zone(c):
        return any(a <= c < b for a, b in no_bldg)

    c, ci = 0, 0
    while c < W:
        if in_zone(c):
            c += 1; continue
        w = rng.randrange(4, 8)
        if rng.random() < 0.25:
            c += 1; continue
        w = min(w, W - c)
        for z0, z1 in no_bldg:
            if c < z0 < c + w:
                w = z0 - c
        topr = rng.randrange(2, 10)
        col = [3, 2, 4][ci % 3]; ci += 1
        for x in range(c, c + w):
            for y in range(topr, STREET):
                if y == topr:
                    L.bg[x][y] = roof(col)
                elif (x - c) % 2 == 1 and (y - topr) % 2 == 0 and x != c + w - 1:
                    L.bg[x][y] = window(col, rng.random() < 0.6)
                else:
                    L.bg[x][y] = solid(col)
        if w >= 4 and rng.random() < 0.55 and topr < 10:
            sx = c + rng.randrange(0, w - 1); sy = rng.randrange(topr + 1, max(topr + 2, 11))
            d = rng.randrange(4)
            border, glyph = (8, 10) if d < 2 else (9, 8)
            for i, t in enumerate(cut(neon_sign(border, glyph, 100 + d), 2, 4)):
                tx, ty = sx + i % 2, sy + i // 2
                if tx < c + w and ty < STREET:
                    L.bg[tx][ty] = t
        elif w >= 5 and rng.random() < 0.5 and topr < 8:
            for i, t in enumerate(cut(bigscreen(), 3, 2)):
                L.bg[c + 1 + i % 3][topr + 2 + i // 3] = t
        c += w
    L.sky_stars(0, W, 0, STREET)

    def curb(seam):
        t = solid(6); t[0] = [4] * 8; t[1] = [4] * 8
        if seam:
            for y in range(2, 8):
                t[y][7] = 7
        return t

    def sidewalk(seam):
        t = solid(6); t[7] = [7] * 8
        if seam:
            for y in range(7):
                t[y][7] = 7
        return t

    def asphalt(dash):
        t = solid(7)
        if dash:
            for y in (3, 4):
                for x in range(6):
                    t[y][x] = 6
        return t
    L.floor(lambda x, i: [curb(x % 2 == 1), sidewalk(x % 2 == 1), asphalt(x % 4 < 2), asphalt(False)][i])

    L.hint(2, "1: DISPARO   2: SALTO")
    L.crate(14, 16)
    L.ledge(18, 22, 14)
    L.crate(26, 14); L.crate(26, 16)
    for c_ in (22, 31, 44):
        L.enemy(c_, T_TV)
    L.hint(30, "ARRIBA: ACTIVAR RELÉ")
    L.relay(36, 16)
    L.enemy(20, T_BATTERY, 14)
    L.hint(48, "ABAJO+1+2: CAMBIAR CANAL")
    L.clear_bg(50, 59, 0, 17)
    L.p2(51, 54, 15); L.p2(55, 58, 12)
    L.block(60, 71, 8, 17)
    L.relay(66, 6)
    L.enemy(64, T_MASCOT, 8)
    L.hint(57, "LOS ANUNCIOS VIVEN EN CH2")
    L.crate(72, 16); L.ledge(72, 75, 12)
    L.checkpoints.append(73)
    L.enemy(78, T_TV); L.enemy(82, T_MASCOT); L.enemy(86, T_TV)
    L.clear_bg(88, 99, 0, 17)
    L.p2(89, 92, 14); L.p2(94, 97, 11)
    L.enemy(96, T_BATTERY, 11)
    L.enemy(95, T_MASCOT); L.enemy(104, T_TV); L.enemy(108, T_MASCOT)
    L.awning(100, 104, 14)
    L.hazard(118, 120)
    L.ledge(124, 129, 13)
    L.enemy(122, T_TV); L.enemy(128, T_MASCOT, 13)
    L.hazard(133, 136)
    L.checkpoints.append(138)
    L.awning(140, 144, 14)
    L.enemy(142, T_TV)
    L.ledge(148, 150, 13)
    L.hint(144, "LA ESTÁTICA DESAPARECE EN CH3")
    L.block(152, 163, 10, 17)
    for x in range(154, 161):
        for y in range(13, 18):
            L.bg[x][y] = solid(2) if y > 13 else roof(2)
            L.cls[x][y] = C_EMPTY
    L.static(152, 13, 17); L.static(153, 13, 17)
    L.relay(157, 16)
    L.crate(164, 16); L.ledge(164, 167, 13)
    L.enemy(158, T_GHOST, 17)
    L.enemy(148, T_GHOST); L.enemy(166, T_GHOST); L.enemy(170, T_TV); L.enemy(172, T_MASCOT)
    L.checkpoints.append(176)
    L.ledge(180, 186, 13)
    L.hazard(182, 197)
    L.clear_bg(186, 193, 0, 17)
    L.p2(188, 191, 12)
    L.ledge(194, 201, 13)
    L.enemy(184, T_TV, 13); L.enemy(190, T_GHOST, 12); L.enemy(198, T_MASCOT, 13)
    L.enemy(206, T_TV); L.enemy(210, T_MASCOT); L.enemy(212, T_GHOST)
    L.enemy(202, T_BATTERY)
    L.hint(212, "LA PUERTA NECESITA 3 RELÉS")
    L.gate(219, 6, 17); L.gate(220, 6, 17)
    # arena
    L.checkpoints.append(ARENA + 1)
    L.clear_bg(224, 255, 0, 17)
    L.sky_stars(224, 256, 0, STREET, 0.06)
    x = 224
    for w, h, colr in [(4, 13, 2), (3, 14, 3), (5, 12, 2), (4, 14, 4), (4, 13, 2), (3, 12, 3), (5, 14, 2), (4, 13, 4)]:
        for xx in range(x, min(x + w, 256)):
            for y in range(h, STREET):
                if y == h:
                    L.bg[xx][y] = roof(colr)
                elif (xx - x) % 2 == 1 and (y - h) % 2 == 0:
                    L.bg[xx][y] = window(colr, rng.random() < 0.4)
                else:
                    L.bg[xx][y] = solid(colr)
        x += w
    L.ledge(226, 230, 12); L.ledge(249, 253, 12)
    BB_X, BB_Y = 232, 1
    bb = canvas(128, 72, 1)
    frame(bb, 0, 0, 128, 72, 7, 3)
    frame(bb, 3, 3, 122, 66, 4)
    for x in range(6, 124, 8):
        rect(bb, x, 0, 2, 3, 8); rect(bb, x, 69, 2, 3, 8)
    for y in range(6, 68, 8):
        rect(bb, 0, y, 3, 2, 8); rect(bb, 125, y, 3, 2, 8)
    L.paint_image(BB_X, BB_Y, bb, 16, 9, C_EMPTY)
    L.text(BB_X + 4, BB_Y + 2, "¡OFERTA!")
    L.text(BB_X + 3, BB_Y + 7, "COMPRA YA!")
    L.set_core(BB_X + 7, BB_Y + 4, shutter_img(), eye_img())
    for xx in (BB_X + 2, BB_X + 13):
        for y in range(BB_Y + 9, STREET):
            L.fg[xx][y] = GIRDER
    return L


# ================================================================ FASE 2: METRO DE LOS DESAPARECIDOS
def level2():
    L = Level(2, "METRO DE LOS DESAPARECIDOS", [
        pal((0, 0, 1), K, (0, 1, 2), (2, 3, 2), (1, 2, 2), (3, 3, 2), (1, 1, 2), (0, 1, 1),
            (3, 0, 0), (1, 3, 3), (3, 3, 3), (3, 2, 0), (0, 0, 1), (1, 1, 2), (1, 1, 1), (2, 2, 2)),
        pal((1, 0, 1), K, (2, 0, 2), (3, 2, 3), (3, 1, 2), (3, 3, 0), (2, 1, 2), (1, 0, 1),
            (3, 3, 0), (3, 0, 0), (3, 3, 3), (3, 2, 0), (3, 0, 3), (3, 3, 0), (1, 1, 1), (2, 2, 2)),
        pal((0, 1, 1), K, (1, 1, 2), (2, 3, 3), (1, 2, 3), (2, 3, 3), (1, 2, 2), (0, 1, 1),
            (1, 3, 3), (2, 1, 3), (3, 3, 3), (3, 2, 0), (0, 1, 1), (0, 2, 2), (0, 1, 1), (1, 2, 2))], 2)
    rng = L.rng
    # azulejos de anden
    def wall_tile(v):
        t = solid(3)
        t[7] = [4] * 8
        for y in range(8):
            t[y][7] = 4
        if v:
            t[3][3] = 10
        return t
    band = solid(2); band[0] = [10] * 8; band[7] = [1] * 8
    ceil = solid(1)
    for x in (2, 3, 4, 5):
        ceil[6][x] = 5; ceil[7][x] = 10
    ceil_d = solid(1)
    pillar = solid(2)
    for y in range(8):
        pillar[y][0] = 1; pillar[y][7] = 4
    for x in range(W):
        for y in range(STREET):
            if y < 2:
                L.bg[x][y] = ceil if (x % 4 == 1 and y == 1) else ceil_d
            elif y in (6, 7):
                L.bg[x][y] = band if y == 6 else wall_tile(False)
            else:
                L.bg[x][y] = wall_tile((x * 7 + y * 3) % 11 == 0)
        if x % 16 == 8:
            for y in range(2, STREET):
                L.bg[x][y] = pillar
    # carteles MTR 1998
    # trenes de fondo (decorado)
    car = canvas(8, 8, 4)
    win = canvas(8, 8, 4); rect(win, 1, 1, 6, 5, 9); win[1][1] = 10
    for x0 in (60, 130, 196):
        for x in range(x0, x0 + 10):
            for y in range(9, STREET):
                L.bg[x][y] = win if (y in (10, 11) and x % 2 == 0) else solid(4)
            L.bg[x][9] = roof(4, 10)
    # vagones solidos (se puede subir encima)
    vt = solid(2)
    for y in range(8):
        vt[y][0] = 1
    vt[2] = [4] * 8; vt[3] = [9] * 8; vt[4] = [9] * 8; vt[5] = [4] * 8
    vtop = solid(2); vtop[0] = [10] * 8; vtop[1] = [4] * 8
    L.block_tile, L.block_top = vt, vtop
    # anden: linea amarilla y vias
    def edge():
        t = solid(6); t[0] = [11] * 8; t[1] = [11] * 8; t[2] = [7] * 8
        return t
    def plat(i):
        t = solid(6); t[7] = [7] * 8
        return t
    def rails(x, i):
        t = solid(1)
        if i == 2:
            t[2] = [6] * 8; t[5] = [6] * 8
            for y in range(1, 7):
                t[y][x % 8 if False else 3] = 7
        if i == 3:
            t[1] = [7] * 8
        return t
    L.floor(lambda x, i: [edge(), plat(i), rails(x, 2), rails(x, 3)][i])
    haz = edge()
    for x in range(0, 8, 2):
        haz[3][x] = 9; haz[4][x + 1] = 10
    L.hazard_tile = haz

    def pitdeco(x, i):
        t = solid(1)
        if i == 3:
            t[2] = [6] * 8; t[5] = [6] * 8
        return t
    # --- sector A
    L.hint(2, "ESTACIÓN CENTRAL. ¡CUIDADO!")
    L.hint(10, "LA ESTÁTICA SE CRUZA EN CH3")
    L.static(14, 0, 17)
    L.enemy(20, T_TV); L.enemy(24, T_INSPECTOR); L.enemy(28, T_GHOST)
    L.pit(32, 34, pitdeco)
    L.crate(38, 16)
    L.block(40, 52, 12, 17)
    L.relay(46, 10)
    L.crate(53, 16)
    L.enemy(48, T_TV, 12)
    L.enemy(56, T_BATTERY)
    # --- sector B
    L.checkpoints.append(58)
    L.static(66, 0, 17); L.static(67, 0, 17)
    L.enemy(64, T_INSPECTOR); L.enemy(72, T_GHOST); L.enemy(76, T_MASCOT)
    L.static(74, 0, 17)
    L.p2(80, 83, 14)
    L.block(86, 90, 10, 17)
    L.ledge(91, 93, 14)
    L.enemy(88, T_GHOST, 10)
    L.ledge(97, 99, 13)
    L.block(100, 112, 11, 17)
    for x in range(102, 110):
        for y in range(14, 18):
            L.bg[x][y] = solid(4) if y > 14 else roof(4, 1)
            L.cls[x][y] = C_EMPTY
    L.static(100, 14, 17); L.static(101, 14, 17)
    L.relay(105, 16)
    L.enemy(107, T_GHOST, 17)
    L.crate(113, 16); L.ledge(113, 115, 13)
    L.enemy(110, T_INSPECTOR, 11)
    L.hint(117, "INSPECTOR: DISPARA POR DETRÁS")
    # --- sector C
    L.checkpoints.append(118)
    L.enemy(122, T_INSPECTOR); L.enemy(126, T_TV)
    L.pit(130, 135, pitdeco)
    L.p2(130, 135, 17)
    L.hint(127, "EL ANUNCIO HACE DE PUENTE")
    L.enemy(138, T_MASCOT); L.enemy(140, T_GHOST)
    L.pit(145, 147, pitdeco)
    L.hazard(150, 153)
    L.p2(155, 157, 14); L.p2(158, 160, 11)
    L.ledge(161, 166, 8)
    L.relay(163, 6)
    L.enemy(165, T_MASCOT, 8)
    L.enemy(170, T_INSPECTOR); L.enemy(174, T_BATTERY)
    # --- sector D
    L.checkpoints.append(176)
    L.crate(180, 16)
    L.block(182, 190, 12, 17)
    L.crate(191, 16)
    L.enemy(186, T_GHOST, 12); L.enemy(195, T_TV)
    L.static(198, 0, 17)
    L.pit(201, 203, pitdeco)
    L.enemy(206, T_INSPECTOR); L.enemy(210, T_GHOST); L.enemy(214, T_TV)
    L.hint(212, "LA PUERTA NECESITA 3 RELÉS")
    L.gate(219, 6, 17); L.gate(220, 6, 17)
    for x0 in range(20, 210, 40):
        sign(L, x0, 3, "MTR 1998", 11, 10)
    # --- arena: TREN CON BOCA (frontal a la derecha)
    L.checkpoints.append(ARENA + 1)
    L.ledge(226, 230, 13)
    L.ledge(234, 238, 10)
    tr = canvas(80, 96, 0)
    rect(tr, 8, 0, 72, 96, 2)
    rect(tr, 0, 10, 10, 86, 2)
    frame(tr, 0, 10, 80, 86, 1)
    rect(tr, 4, 14, 76, 4, 10)
    rect(tr, 12, 24, 22, 18, 9); frame(tr, 12, 24, 22, 18, 1)
    rect(tr, 46, 24, 22, 18, 9); frame(tr, 46, 24, 22, 18, 1)
    rect(tr, 18, 30, 6, 6, 1); rect(tr, 52, 30, 6, 6, 1)       # pupilas
    rect(tr, 14, 22, 18, 2, 1); rect(tr, 48, 22, 18, 2, 1)     # cejas
    rect(tr, 4, 50, 72, 4, 8)
    ptext(tr, 8, 3, "LINEA 98", 11)
    rect(tr, 0, 88, 80, 8, 7)
    for x in range(4, 80, 12):
        rect(tr, x, 90, 6, 4, 6)
    L.paint_image(242, 6, tr, 10, 12, C_SOLID)
    L.set_core(244, 13, mouth_img(False), mouth_img(True))
    for y in range(6, STREET):
        for x in range(242, 256):
            if L.cls[x][y] == C_EMPTY:
                L.cls[x][y] = C_SOLID
    return L


# ================================================================ FASE 3: GRAN CENTRO COMERCIAL
def level3():
    L = Level(3, "GRAN CENTRO COMERCIAL", [
        pal((3, 3, 2), K, (3, 1, 1), (2, 0, 0), (3, 2, 2), (3, 3, 1), (0, 2, 2), (0, 1, 1),
            (3, 0, 1), (0, 3, 3), (3, 3, 3), (3, 2, 0), (3, 3, 2), (2, 2, 1), (1, 3, 3), (2, 3, 3)),
        pal((3, 2, 3), K, (3, 0, 2), (2, 0, 1), (3, 1, 3), (3, 3, 0), (2, 1, 2), (1, 0, 1),
            (3, 3, 0), (3, 0, 0), (3, 3, 3), (3, 2, 0), (3, 0, 3), (3, 3, 0), (1, 3, 3), (2, 3, 3)),
        pal((1, 2, 2), K, (1, 1, 2), (1, 0, 2), (2, 2, 3), (2, 3, 3), (0, 2, 2), (0, 1, 1),
            (1, 3, 3), (2, 1, 3), (3, 3, 3), (3, 2, 0), (1, 2, 2), (2, 3, 3), (1, 2, 2), (2, 3, 3))], 3)
    rng = L.rng
    # escaparates (decorado)
    def shopfront(lit):
        img = canvas(24, 40, 0)
        frame(img, 0, 0, 24, 40, 8, 2)
        rect(img, 4, 4, 16, 14, 5 if lit else 4)
        rect(img, 4, 20, 16, 2, 11)
        rect(img, 4, 24, 16, 16, 2)
        rect(img, 10, 26, 4, 14, 1)
        return img
    stripe = solid(0); stripe[6] = [11] * 8; stripe[7] = [11] * 8
    for x in range(W):
        for y in range(STREET):
            if y < 2:
                L.bg[x][y] = solid(3) if y == 0 else roof(3, 8)
            elif y == 7:
                L.bg[x][y] = stripe
    for x0 in range(2, 220, 6):
        for i, t in enumerate(cut(shopfront(rng.random() < 0.7), 3, 5)):
            L.bg[x0 + i % 3][2 + i // 3] = t
    # suelo turquesa
    def tile_f(i):
        t = solid(6)
        if i == 0:
            t[0] = [10] * 8
        t[7] = [7] * 8
        for y in range(8):
            t[y][7] = 7
        return t
    L.floor(lambda x, i: tile_f(i))
    # bloques: mostradores
    ct = solid(4)
    ct[3] = [8] * 8
    for y in range(8):
        ct[y][7] = 2
    ctop = solid(4); ctop[0] = [10] * 8; ctop[1] = [11] * 8
    L.block_tile, L.block_top = ct, ctop
    L.static_tiles = (glass_tile(0), glass_tile(1))
    haz = tile_f(0)
    for x in range(0, 8, 3):
        haz[2][x] = 8; haz[3][x] = 11
    L.hazard_tile = haz
    esc_img = ov_from(["wwwwwwww", "dddddddd", "lllllldd", "llllllld", "lllllldd", "lllllldd", "lllllldd", "dddddddd"])

    def stairs(x0, r_from, n, up=True):
        """escalera mecanica: escalones de 1 fila por columna"""
        for i in range(n):
            x = x0 + i if up else x0 - i
            r = r_from - i
            for y in range(r, STREET):
                L.bg[x][y] = L.block_top if y == r else L.block_tile
                L.fg[x][y] = esc_img if y == r else None
                L.cls[x][y] = C_SOLID
    # --- sector A
    L.hint(2, "LAS VITRINAS SE CRUZAN EN CH3")
    L.enemy(14, T_ROBOT); L.enemy(20, T_TV)
    L.static(24, 0, 17)
    L.enemy(28, T_MASCOT)
    stairs(32, 17, 5)
    L.block(37, 46, 13, 17)
    L.relay(41, 11)
    L.crate(47, 16, BOX_IMG)
    L.enemy(44, T_ROBOT, 13)
    L.enemy(52, T_GHOST); L.enemy(55, T_BATTERY)
    # --- sector B: canal rapido
    L.checkpoints.append(58)
    L.hint(58, "CAMBIA RÁPIDO: CH2 Y CH3")
    L.pit(62, 66, lambda x, i: solid(1))
    L.p2(62, 66, 17)
    L.static(70, 0, 17)
    L.pit(73, 77, lambda x, i: solid(1))
    L.p2(73, 77, 17)
    L.static(80, 0, 17)
    L.enemy(68, T_MASCOT); L.enemy(78, T_GHOST); L.enemy(84, T_ROBOT)
    L.ledge(88, 92, 13)
    L.block(94, 106, 10, 17)
    for x in range(96, 104):
        for y in range(13, 18):
            L.bg[x][y] = solid(0)
            L.cls[x][y] = C_EMPTY
    L.static(94, 13, 17); L.static(95, 13, 17)
    L.relay(100, 16)
    L.enemy(102, T_ROBOT, 17)
    L.crate(107, 16, BOX_IMG); L.ledge(107, 110, 13)
    # --- sector C
    L.checkpoints.append(112)
    L.enemy(116, T_TV); L.enemy(120, T_MASCOT); L.enemy(124, T_ROBOT)
    L.hazard(126, 129)
    stairs(132, 17, 6)
    L.block(138, 150, 12, 17)
    L.p2(140, 143, 8)
    L.ledge(145, 149, 5)
    L.relay(146, 3)
    L.enemy(147, T_MASCOT, 5)
    L.crate(151, 16, BOX_IMG); L.ledge(151, 153, 13)
    L.enemy(156, T_GHOST); L.enemy(160, T_ROBOT); L.enemy(164, T_BATTERY)
    L.static(168, 0, 17)
    # --- sector D
    L.checkpoints.append(172)
    L.pit(176, 180, lambda x, i: solid(1))
    L.p2(176, 180, 17)
    L.enemy(184, T_TV); L.enemy(188, T_MASCOT); L.enemy(192, T_ROBOT)
    L.static(196, 0, 17)
    L.awning(200, 204, 14)
    L.enemy(206, T_GHOST); L.enemy(210, T_ROBOT)
    L.hint(212, "LA PUERTA NECESITA 3 RELÉS")
    L.gate(219, 6, 17); L.gate(220, 6, 17)
    for x0 in range(6, 214, 30):
        sign(L, x0, 8, "REBAJAS!", 10, 11, 3)
    # --- arena: CAJA REGISTRADORA
    L.checkpoints.append(ARENA + 1)
    for x in range(224, 256):
        for y in range(2, STREET):
            L.bg[x][y] = solid(0)
            L.fg[x][y] = None
    L.ledge(226, 230, 12); L.ledge(249, 253, 12)
    reg = canvas(112, 96, 0)
    rect(reg, 8, 30, 96, 66, 3)
    frame(reg, 8, 30, 96, 66, 1, 2)
    rect(reg, 20, 0, 72, 30, 2)
    frame(reg, 20, 0, 72, 30, 1, 2)
    rect(reg, 26, 6, 60, 16, 1)
    ptext(reg, 28, 8, "*1998*", 5)
    for i in range(4):
        for j in range(3):
            rect(reg, 16 + i * 10, 38 + j * 10, 8, 7, 10)
            rect(reg, 17 + i * 10, 39 + j * 10, 6, 5, 4)
    rect(reg, 60, 38, 36, 28, 1)
    ptext(reg, 62, 48, "SALE", 11)
    rect(reg, 8, 72, 96, 4, 11)
    L.paint_image(233, 6, reg, 14, 12, C_EMPTY)
    for x in range(234, 246):
        for y in range(10, STREET):
            L.cls[x][y] = C_SOLID
    L.set_core(239, 15, shutter_img(4, 11, 1), mouth_img(True))
    return L


# ================================================================ FASE 4: TELEVISION NACIONAL
def level4():
    L = Level(4, "TELEVISIÓN NACIONAL", [
        pal((0, 0, 0), K, (1, 0, 1), (1, 0, 2), (2, 1, 3), (3, 3, 3), (1, 1, 1), (0, 0, 1),
            (3, 0, 2), (2, 2, 3), (3, 3, 3), (3, 2, 0), (0, 0, 0), (1, 1, 1), (1, 1, 2), (2, 2, 3)),
        pal((1, 0, 1), K, (2, 0, 1), (2, 0, 2), (3, 1, 3), (3, 3, 0), (2, 1, 2), (1, 0, 1),
            (3, 3, 0), (3, 0, 0), (3, 3, 3), (3, 2, 0), (3, 0, 3), (3, 3, 0), (1, 1, 2), (2, 2, 3)),
        pal((0, 1, 1), K, (1, 1, 2), (0, 2, 2), (2, 2, 3), (2, 3, 3), (1, 2, 2), (0, 1, 1),
            (1, 3, 3), (2, 1, 3), (3, 3, 3), (3, 2, 0), (0, 1, 1), (0, 2, 2), (0, 1, 1), (1, 2, 2))], 4)
    rng = L.rng

    # pared del plato: paneles violeta con juntas
    panel = solid(2)
    for y in range(8):
        panel[y][7] = 3
    panel_l = [r[:] for r in panel]
    panel_l[3][3] = 3
    for x in range(W):
        for y in range(3, STREET):
            L.bg[x][y] = panel_l if (x * 3 + y) % 9 == 0 else panel
    # puente de focos (fila 2) con focos colgados (fila 3); la fila 0-1 queda libre
    truss = img_from(["kkkkkkkk", "llllllll", "l.l..l.l".replace('.', 'k'), ".l.ll.l.".replace('.', 'k'),
                      "l.l..l.l".replace('.', 'k'), "llllllll", "kkkkkkkk", "kkkkkkkk"])
    lamp = img_from(["kkkllkkk", "kkkllkkk", "kk4444kk", "k444444k", "kYYYYYYk", "kkYYYYkk", "kkkkkkkk", "kkkkkkkk"])
    for x in range(W):
        L.bg[x][1] = truss
        L.bg[x][2] = lamp if x % 6 == 3 else solid(1)
        L.bg[x][0] = solid(0)

    def monitor(kind):
        img = canvas(24, 16, 4)
        rect(img, 2, 2, 20, 12, 1)
        if kind == 0:                       # carta de colores
            for i, c in enumerate([10, 11, 9, 5, 8, 3, 4]):
                rect(img, 3 + i * 3 - (1 if i == 6 else 0), 3, 3, 10, c)
        elif kind == 1:                     # presentador
            rect(img, 3, 3, 18, 10, 9)
            disc(img, 11.5, 8, 4.5, 2, 4.5)
            rect(img, 9, 6, 1, 1, 10); rect(img, 14, 6, 1, 1, 10)
            rect(img, 10, 10, 4, 1, 8)
        else:                               # rotulo TV
            ptext(img, 4, 4, "TV", 10)
        return img

    def camera():
        return img_from([
            "................", "................", "...kkkkkkkk.....", "..k66666666kkk..",
            "..k6kk66666k99k.", "..k6kk66666k99k.", "..k66666666kkk..", "...kkkkkkkk.....",
            ".......kk.......", ".......44.......", ".......44.......", "......4444......",
            ".....44..44.....", "....44....44....", "...44......44...", "..44........44..",
        ], dict(OVC, **{'.': 2, '6': 6, '9': 9}))
    # muros de video: 3 monitores en fila cada 32 columnas
    for x0 in range(3, 214, 32):
        for j in range(3):
            for i, t in enumerate(cut(monitor((x0 // 32 + j) % 3), 3, 2)):
                L.bg[x0 + j * 3 + i % 3][5 + i // 3] = t
    # camaras sobre tripode (decorado)
    for x0 in range(12, 214, 32):
        for i, t in enumerate(cut(camera(), 2, 2)):
            L.bg[x0 + i % 2][14 + i // 2] = t
    # suelo de plato
    def stage(i):
        t = solid(6 if i == 0 else 7)
        if i == 0:
            t[0] = [10] * 8; t[1] = [4] * 8
        if i == 1:
            for x in range(0, 8, 4):
                t[3][x] = 3
        return t
    L.floor(lambda x, i: stage(min(i, 1)))
    desk = solid(3)
    for x in range(1, 8, 2):
        desk[3][x] = 9; desk[5][x] = 8
    dtop = solid(3); dtop[0] = [10] * 8; dtop[1] = [4] * 8
    L.block_tile, L.block_top = desk, dtop
    haz = stage(0)
    rect(haz, 0, 2, 8, 5, 8)
    haz[3] = [10, 8, 10, 8, 10, 8, 10, 8]
    L.hazard_tile = haz
    # --- sector A
    L.hint(2, "LAS NOTICIAS FALSAS QUEMAN")
    L.enemy(14, T_PRESENTER); L.enemy(18, T_TV)
    L.hazard(20, 23)
    L.crate(26, 16)
    L.enemy(30, T_ANTENNA)
    L.hint(28, "LA ANTENA CAMBIA TU CANAL")
    L.block(34, 44, 12, 17)
    L.crate(32, 16)
    L.relay(39, 10)
    L.enemy(42, T_PRESENTER, 12)
    L.crate(45, 16)
    # --- sector B: combinacion CH2 + CH3
    L.checkpoints.append(48)
    L.pit(52, 57, lambda x, i: solid(0))
    L.p2(52, 57, 17)
    L.static(60, 0, 17)
    L.enemy(64, T_ANTENNA); L.enemy(66, T_GHOST); L.enemy(70, T_MASCOT)
    L.pit(72, 76, lambda x, i: solid(0))
    L.p2(72, 76, 17)
    L.static(79, 0, 17)
    L.hint(50, "ANUNCIO, ESTÁTICA, ANUNCIO")
    L.ledge(84, 87, 13)
    L.block(89, 101, 10, 17)
    for x in range(91, 99):
        for y in range(13, 18):
            L.bg[x][y] = solid(2)
            L.cls[x][y] = C_EMPTY
    L.static(89, 13, 17); L.static(90, 13, 17)
    L.relay(95, 16)
    L.enemy(96, T_PRESENTER, 17)
    L.crate(102, 16); L.ledge(102, 105, 13)
    L.hazard(108, 113)
    L.ledge(108, 113, 13)
    # --- sector C
    L.checkpoints.append(116)
    L.enemy(120, T_PRESENTER); L.enemy(124, T_ANTENNA); L.enemy(128, T_ROBOT)
    L.p2(132, 135, 14); L.p2(137, 140, 11); L.p2(142, 145, 8)
    L.ledge(147, 152, 6)
    L.relay(149, 4)
    L.enemy(150, T_MASCOT, 6)
    L.hazard(140, 156)
    L.ledge(146, 156, 13)
    L.crate(134, 16)
    L.enemy(160, T_TV); L.enemy(164, T_GHOST); L.enemy(168, T_BATTERY)
    # --- sector D
    L.checkpoints.append(172)
    L.static(176, 0, 17)
    L.pit(179, 183, lambda x, i: solid(0))
    L.p2(179, 183, 17)
    L.static(186, 0, 17)
    L.enemy(190, T_ANTENNA); L.enemy(194, T_PRESENTER); L.enemy(200, T_ROBOT); L.enemy(206, T_GHOST)
    L.hazard(202, 205)
    L.hint(212, "LA PUERTA NECESITA 3 RELÉS")
    L.gate(219, 6, 17); L.gate(220, 6, 17)
    for x0 in range(19, 214, 32):
        sign(L, x0, 4, "ON AIR", 8, 8, 1)
    # --- arena: PRESENTADOR ETERNO (monitor gigante arriba)
    L.checkpoints.append(ARENA + 1)
    for x in range(224, 256):
        for y in range(3, STREET):
            L.fg[x][y] = None
    L.ledge(226, 230, 13); L.ledge(249, 253, 13); L.ledge(236, 243, 10)
    mon = canvas(128, 64, 0)
    rect(mon, 0, 0, 128, 64, 4)
    rect(mon, 4, 4, 120, 56, 1)
    for x in range(8, 124, 8):
        mon[1][x] = 8; mon[62][x] = 8
    disc(mon, 64, 34, 30, 2, 26)              # cara
    rect(mon, 36, 6, 56, 10, 1)               # pelo
    rect(mon, 40, 10, 48, 6, 3)
    rect(mon, 42, 24, 14, 3, 1); rect(mon, 72, 24, 14, 3, 1)   # cejas
    disc(mon, 49, 31, 5, 10); disc(mon, 79, 31, 5, 10)
    disc(mon, 49, 31, 2, 1); disc(mon, 79, 31, 2, 1)
    rect(mon, 58, 34, 12, 6, 3)
    rect(mon, 44, 56, 40, 4, 10)
    L.paint_image(232, 1, mon, 16, 8, C_EMPTY)
    L.set_core(239, 6, mouth_img(False), mouth_img(True))
    return L


# ================================================================ FASE 5: TRANSMISOR FINAL
def level5():
    L = Level(5, "TRANSMISOR FINAL", [
        pal((0, 0, 1), K, (1, 1, 2), (0, 1, 2), (2, 2, 3), (3, 3, 2), (1, 1, 2), (0, 0, 1),
            (3, 0, 2), (1, 3, 3), (3, 3, 3), (3, 2, 0), (0, 0, 1), (1, 1, 2), (1, 1, 1), (2, 2, 2)),
        pal((1, 0, 1), K, (2, 0, 2), (2, 0, 1), (3, 1, 2), (3, 3, 0), (2, 1, 2), (1, 0, 1),
            (3, 3, 0), (3, 0, 0), (3, 3, 3), (3, 2, 0), (3, 0, 3), (3, 3, 0), (1, 1, 1), (2, 2, 2)),
        pal((0, 1, 1), K, (1, 1, 2), (0, 2, 2), (2, 2, 3), (2, 3, 3), (1, 2, 2), (0, 1, 1),
            (1, 3, 3), (2, 1, 3), (3, 3, 3), (3, 2, 0), (0, 1, 1), (0, 2, 2), (0, 1, 1), (1, 2, 2))], 5)
    rng = L.rng
    # cielo de tormenta con lluvia y estructura de la torre
    rain = solid(0); rain[1][6] = 4; rain[2][5] = 4; rain[5][2] = 4; rain[6][1] = 4
    lattice = ov_from(["dd....dd", ".dd..dd.", "..dddd..", "...dd...", "..dddd..", ".dd..dd.", "dd....dd", "dddddddd"])
    lat = overlay(solid(0), lattice)
    for x in range(W):
        for y in range(STREET):
            L.bg[x][y] = rain if (x * 5 + y * 3) % 7 == 0 else solid(0)
    for x0 in range(10, 220, 24):
        for x in (x0, x0 + 1):
            for y in range(1, STREET):
                L.bg[x][y] = lat
    # suelo: pasarela metalica
    def walk(i):
        t = solid(6 if i == 0 else 1)
        if i == 0:
            t[0] = [10] * 8; t[1] = [4] * 8
            for x in range(0, 8, 4):
                t[5][x] = 7
        else:
            t[i % 8] = [7] * 8
        return t
    L.floor(lambda x, i: walk(i))
    bt = overlay(solid(2), lattice)
    btop = solid(2); btop[0] = [10] * 8; btop[1] = [4] * 8
    L.block_tile, L.block_top = bt, btop
    haz = walk(0)
    for x in range(8):
        haz[2 + (x % 3)][x] = 9
    haz[3][3] = 10
    L.hazard_tile = haz
    pitd = lambda x, i: rain if (x + i) % 3 == 0 else solid(0)
    # --- sector A: los canales colapsan
    L.hint(2, "LOS TRES CANALES COLAPSAN")
    L.enemy(12, T_ANTENNA); L.enemy(16, T_TV); L.enemy(20, T_GHOST)
    L.girder(22, 26, 14)
    L.pit(24, 26, pitd)
    L.static(30, 0, 17)
    L.p2(33, 36, 14)
    L.block(38, 48, 10, 17)
    L.girder(34, 37, 11)
    L.relay(43, 8)
    L.enemy(45, T_PRESENTER, 10)
    L.crate(49, 16); L.ledge(49, 52, 13)
    # --- sector B
    L.checkpoints.append(54)
    L.pit(58, 63, pitd)
    L.p2(58, 63, 17)
    L.static(66, 0, 17)
    L.pit(69, 71, pitd)
    L.enemy(64, T_ANTENNA); L.enemy(74, T_INSPECTOR); L.enemy(78, T_MASCOT); L.enemy(82, T_ROBOT)
    L.hazard(84, 88)
    L.girder(84, 88, 14)
    L.ledge(92, 95, 13)
    L.block(97, 109, 10, 17)
    for x in range(99, 107):
        for y in range(13, 18):
            L.bg[x][y] = solid(0)
            L.cls[x][y] = C_EMPTY
    L.static(97, 13, 17); L.static(98, 13, 17)
    L.relay(103, 16)
    L.enemy(104, T_GHOST, 17)
    L.crate(110, 16); L.ledge(110, 113, 13)
    # --- sector C: subida
    L.checkpoints.append(116)
    L.girder(120, 124, 14); L.girder(126, 130, 10); L.p2(132, 135, 7)
    L.girder(137, 142, 4)
    L.relay(139, 2)
    L.enemy(141, T_ANTENNA, 4)
    L.hazard(122, 145)
    L.ledge(132, 145, 14)
    L.enemy(128, T_PRESENTER, 10); L.enemy(150, T_TV); L.enemy(154, T_GHOST); L.enemy(158, T_BATTERY)
    L.pit(162, 164, pitd)
    L.static(168, 0, 17)
    # --- sector D
    L.checkpoints.append(172)
    L.enemy(176, T_ROBOT); L.enemy(180, T_INSPECTOR); L.enemy(186, T_ANTENNA); L.enemy(192, T_PRESENTER)
    L.pit(196, 200, pitd)
    L.p2(196, 200, 17)
    L.static(204, 0, 17)
    L.enemy(208, T_MASCOT); L.enemy(212, T_GHOST)
    L.hint(212, "LA PUERTA NECESITA 3 RELÉS")
    L.gate(219, 6, 17); L.gate(220, 6, 17)
    # --- arena: CARTA DE AJUSTE
    L.checkpoints.append(ARENA + 1)
    for x in range(224, 256):
        for y in range(0, STREET):
            L.bg[x][y] = solid(0)
            L.fg[x][y] = None
    L.ledge(226, 230, 13); L.ledge(249, 253, 13)
    card = canvas(144, 96, 1)
    cols = [10, 5, 9, 3, 8, 11, 2, 4]
    for i, c in enumerate(cols):
        rect(card, i * 18, 0, 18, 64, c)
    for i in range(16):
        rect(card, i * 9, 64, 9, 12, 10 if i % 2 else 1)
    rect(card, 0, 76, 144, 20, 7)
    ring(card, 72, 44, 40, 10, 3)
    ring(card, 72, 44, 30, 1, 2)
    rect(card, 30, 43, 84, 2, 10)
    rect(card, 71, 6, 2, 76, 10)
    L.paint_image(231, 1, card, 18, 12, C_EMPTY)
    L.set_core(239, 5, shutter_img(1, 4, 10), eye_img(8, 9))
    node = canvas(16, 16, 1)
    disc(node, 7.5, 7.5, 7.5, 8); disc(node, 7.5, 7.5, 4, 10); disc(node, 7.5, 7.5, 2, 9)
    dead = canvas(16, 16, 1)
    ring(dead, 7.5, 7.5, 7.5, 7, 1)
    for (c, r) in [(233, 2), (245, 2), (233, 9), (245, 9)]:
        L.add_node(c, r, node, dead)
    return L


LEVELS = [level1, level2, level3, level4, level5]
