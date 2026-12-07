"""smsgfx.py - utilidades graficas para Master System (tiles 4bpp planares, paletas)."""
from PIL import Image


def sms_color(r, g, b):
    """r,g,b en 0..3 -> byte CRAM."""
    return (r & 3) | ((g & 3) << 2) | ((b & 3) << 4)


def color_rgb(c):
    return ((c & 3) * 85, ((c >> 2) & 3) * 85, ((c >> 4) & 3) * 85)


def encode_tile(pix):
    """pix: 8 filas x 8 indices (0..15) -> 32 bytes formato SMS."""
    out = bytearray()
    for y in range(8):
        planes = [0, 0, 0, 0]
        for x in range(8):
            c = pix[y][x]
            for p in range(4):
                if c & (1 << p):
                    planes[p] |= 0x80 >> x
        out += bytes(planes)
    return bytes(out)


def grid(lines, cmap):
    """Convierte arte ASCII en matriz de indices."""
    return [[cmap[ch] for ch in line] for line in lines]


def split_tiles(g, w_tiles, h_tiles, order='rows'):
    """Corta una matriz en tiles 8x8. order='rows' (fila a fila) o 'cols' (columna a columna)."""
    tiles = []
    coords = [(tx, ty) for ty in range(h_tiles) for tx in range(w_tiles)] if order == 'rows' else \
             [(tx, ty) for tx in range(w_tiles) for ty in range(h_tiles)]
    for tx, ty in coords:
        tiles.append([[g[ty * 8 + y][tx * 8 + x] for x in range(8)] for y in range(8)])
    return tiles


def mirror(g):
    return [list(reversed(r)) for r in g]


def tile_key(t):
    return tuple(tuple(r) for r in t)


def preview(tiles_rows, palette, scale=3, path='preview.png'):
    """tiles_rows: lista de filas, cada fila lista de matrices (cualquier tamano)."""
    pal = [color_rgb(c) for c in palette]
    hgt = sum(max(len(m) for m in row) + 2 for row in tiles_rows)
    wid = max(sum(len(m[0]) + 2 for m in row) for row in tiles_rows)
    img = Image.new('RGB', (wid, hgt), (40, 40, 40))
    y0 = 0
    for row in tiles_rows:
        x0 = 0
        for m in row:
            for y, r in enumerate(m):
                for x, c in enumerate(r):
                    img.putpixel((x0 + x, y0 + y), pal[c] if c else (20, 60, 20))
            x0 += len(m[0]) + 2
        y0 += max(len(m) for m in row) + 2
    img = img.resize((wid * scale, hgt * scale), Image.NEAREST)
    img.save(path)
