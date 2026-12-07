#!/usr/bin/env python3
"""make_music.py - compila la musica (MML) y los efectos de sonido de HONG KONG 98 para el PSG SN76489.

Formato de canal (bytes):
  00-7F nota (indice en tabla de periodos, 0 = DO3) + duracion (frames)
  80 dd silencio
  81 vv instrumento: vv = (decaimiento<<4) | volumen   (volumen 0 = maximo, 15 = mudo)
  82    marca de bucle
  83    saltar a la marca de bucle
  84    fin (canal mudo)
Canal de percusion: notas 0 bombo, 1 caja, 2 charles, 3 platillo.

MML: cdefgab (+ sostenido, - bemol), longitud opcional (4 = negra) y puntillo, r silencio,
     o4 octava, > < subir/bajar octava, l8 longitud por defecto, @vXY instrumento, [ ... ]n repeticion,
     L marca de bucle.  Para percusion: k s h x.
"""
import os, re

OUT = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
CLK = 3579545.0
NOTE_BASE_MIDI = 48  # C3
NNOTES = 52
periods = []
for i in range(NNOTES):
    f = 440.0 * 2 ** ((NOTE_BASE_MIDI + i - 69) / 12.0)
    n = int(round(CLK / (32 * f)))
    periods.append(min(n, 1023))

SEMI = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


def expand(mml):
    # repeticiones [ ... ]n
    while '[' in mml:
        mml = re.sub(r'\[([^\[\]]*)\](\d*)', lambda m: m.group(1) * int(m.group(2) or 2), mml)
    return mml


def compile_mml(mml, whole, drums=False):
    """whole = frames por redonda."""
    mml = expand(mml.replace('\n', ' '))
    out = bytearray()
    octave, deflen = 4, 8
    acc = 0.0
    i = 0
    def length(i):
        m = re.match(r'(\d+)?(\.?)', mml[i:])
        ln = int(m.group(1)) if m.group(1) else deflen
        fr = whole / ln
        if m.group(2):
            fr *= 1.5
        return fr, i + m.end()
    def emit_dur(fr):
        nonlocal acc
        acc += fr
        d = int(round(acc))
        acc -= d
        return max(1, min(255, d))
    while i < len(mml):
        ch = mml[i]
        if ch.isspace() or ch == '|':
            i += 1; continue
        if ch == 'o':
            m = re.match(r'o(\d)', mml[i:]); octave = int(m.group(1)); i += m.end(); continue
        if ch == 'l':
            m = re.match(r'l(\d+)', mml[i:]); deflen = int(m.group(1)); i += m.end(); continue
        if ch == '>':
            octave += 1; i += 1; continue
        if ch == '<':
            octave -= 1; i += 1; continue
        if ch == 'L':
            out.append(0x82); i += 1; continue
        if ch == '@':
            m = re.match(r'@v([0-9a-fA-F])([0-9a-fA-F])', mml[i:])
            out += bytes([0x81, (int(m.group(1), 16) << 4) | int(m.group(2), 16)]); i += m.end(); continue
        if ch == 'r':
            fr, i = length(i + 1)
            out += bytes([0x80, emit_dur(fr)]); continue
        if drums and ch in 'kshx':
            fr, i2 = length(i + 1)
            out += bytes(['kshx'.index(ch), emit_dur(fr)]); i = i2; continue
        if ch in SEMI:
            n = SEMI[ch]; i += 1
            while i < len(mml) and mml[i] in '+-#':
                n += 1 if mml[i] in '+#' else -1; i += 1
            fr, i = length(i)
            idx = (octave - 3) * 12 + n
            if not 0 <= idx < NNOTES:
                raise ValueError("nota fuera de rango: %s o%d" % (ch, octave))
            out += bytes([idx, emit_dur(fr)]); continue
        raise ValueError("MML desconocido: %r en %r" % (ch, mml[i:i + 20]))
    return out


SONGS = {}

# ------------------------------------------------------------------ FASE 1: calle de los mil anuncios
W1 = 88  # frames por redonda (negra = 22)
SONGS['stage1'] = dict(whole=W1, ch=[
    # melodia
    """@v24 o5 r1 r1 L
    e8 a8 >c8 <b8 a4 e4 | f8 a8 >c8 <a8 f4 c4 | g8 >c8 e8 d8 c4 <g4 | b8 >d8 <b8 g8 d2 |
    e8 a8 >c8 e8 d8 c8 <b8 a8 | a8 f8 a8 >c8 f4 e8 d8 | e8 c8 <g8 >c8 e8 g8 e8 c8 | d4. <b8 g2 |
    @v34 f4 a4 >d4 c8 <a8 | >c4 <a4 e4 a8 >c8 | <b4 g+4 e4 g+8 b8 | >e2 d4 <b4 |
    a8 >c8 f8 c8 <a8 >c8 f8 a8 | g8 d8 <b8 >d8 g8 b8 a8 g8 | a2 e4 c4 | <a2 r2 |""",
    # bajo
    """@v12 o3 [a8 a8 >a8 <a8]4 L
    [a8 a8 >a8 <a8]2 [f8 f8 >f8 <f8]2 [c8 c8 >c8 <c8]2 [g8 g8 >g8 <g8]2
    [a8 a8 >a8 <a8]2 [f8 f8 >f8 <f8]2 [c8 c8 >c8 <c8]2 [g8 g8 >g8 <g8]2
    [d8 d8 >d8 <d8]2 [a8 a8 >a8 <a8]2 [e8 e8 >e8 <e8]2 [e8 e8 >e8 <e8]2
    [f8 f8 >f8 <f8]2 [g8 g8 >g8 <g8]2 [a8 a8 >a8 <a8]2 [a8 a8 >a8 <a8]2""",
    # armonia (arpegios suaves)
    """@v27 o4 r1 r1 L
    [a16 >c16 e16 c16 <]4 [f16 a16 >c16 <a16]4 [g16 >c16 e16 c16 <]4 [g16 b16 >d16 <b16]4
    [a16 >c16 e16 c16 <]4 [f16 a16 >c16 <a16]4 [g16 >c16 e16 c16 <]4 [g16 b16 >d16 <b16]4
    [f16 a16 >d16 <a16]4 [a16 >c16 e16 c16 <]4 [g+16 b16 >e16 <b16]4 [g+16 b16 >e16 <b16]4
    [f16 a16 >c16 <a16]4 [g16 b16 >d16 <b16]4 [a16 >c16 e16 c16 <]4 [a16 >c16 e16 c16 <]4""",
    # percusion
    """[k8 h8 s8 h8 k8 k8 s8 h8]2 L [k8 h8 s8 h8 k8 k8 s8 h8]15 k8 h8 s8 s16 s16 x4 s8 s8""",
])

# ------------------------------------------------------------------ FASE 2: metro
SONGS['stage2'] = dict(whole=96, ch=[
    """@v24 o5 r1 L d8 f8 a8 >d8 c8 <a8 f8 a8 | g8 a+8 >d8 <a+8 g4 d4 | a8 >c8 e8 c8 <a8 e8 c+8 e8 | d2 r4 a8 g8 |
    f8 a8 >d8 f8 e8 d8 c8 <a8 | a+8 g8 a+8 >d8 g4 f8 e8 | e8 c+8 <a8 >c+8 e8 a8 g8 e8 | d2. r4""",
    """@v12 o3 [d8 d8 >d8 <d8]2 L [d8 d8 >d8 <d8]2 [g8 g8 >g8 <g8]2 [a8 a8 >a8 <a8]2 [d8 d8 >d8 <d8]2
    [d8 d8 >d8 <d8]2 [g8 g8 >g8 <g8]2 [a8 a8 >a8 <a8]2 [d8 d8 >d8 <d8]2""",
    """@v28 o4 r1 L [d16 f16 a16 f16]4 [g16 a+16 >d16 <a+16]4 [a16 >c+16 e16 c+16 <]4 [d16 f16 a16 f16]4
    [d16 f16 a16 f16]4 [g16 a+16 >d16 <a+16]4 [a16 >c+16 e16 c+16 <]4 [d16 f16 a16 f16]4""",
    ""])
# ------------------------------------------------------------------ FASE 3: centro comercial
SONGS['stage3'] = dict(whole=80, ch=[
    """@v23 o5 r1 L c8 e8 g8 e8 a8 g8 e8 c8 | d8 f8 a8 f8 g4 e4 | c8 e8 g8 >c8 <b8 g8 a8 b8 | >c2 <g2 |
    a8 >c8 <a8 f8 g8 b8 g8 e8 | f8 a8 f8 d8 e4 c4 | d8 e8 f8 g8 a8 b8 >c8 d8 | c2. r4""",
    """@v12 o3 [c8 g8]4 L [c8 g8]4 [f8 >c8 <]4 [c8 g8]4 [g8 >d8 <]4 [f8 >c8 <]4 [d8 a8]4 [g8 >d8 <]4 [c8 g8]4""",
    """@v29 o4 r1 L [e16 g16 >c16 <g16]4 [f16 a16 >c16 <a16]4 [e16 g16 >c16 <g16]4 [d16 g16 b16 g16]4
    [f16 a16 >c16 <a16]4 [d16 f16 a16 f16]4 [d16 g16 b16 g16]4 [e16 g16 >c16 <g16]4""",
    ""])
# ------------------------------------------------------------------ FASE 4: television nacional
SONGS['stage4'] = dict(whole=88, ch=[
    """@v24 o5 r1 L e4 g4 b4 a8 g8 | f+4 a4 >d4 c8 <b8 | e4 g4 b4 >e4 | d+2 <b2 |
    >c4 <a4 e4 a8 b8 | >c4 d4 e4 d8 c8 | <b4 g4 e4 f+4 | e2. r4""",
    """@v12 o3 [e8 e8 b8 e8]2 L [e8 e8 b8 e8]2 [d8 d8 a8 d8]2 [e8 e8 b8 e8]2 [b8 b8 >f+8 <b8]2
    [a8 a8 >e8 <a8]2 [c8 c8 g8 c8]2 [g8 g8 >d8 <g8]2 [e8 e8 b8 e8]2""",
    """@v29 o4 r1 L [e16 g16 b16 g16]4 [d16 f+16 a16 f+16]4 [e16 g16 b16 g16]4 [d+16 f+16 b16 f+16]4
    [c16 e16 a16 e16]4 [c16 e16 g16 e16]4 [d16 g16 b16 g16]4 [e16 g16 b16 g16]4""",
    ""])
# ------------------------------------------------------------------ FASE 5: transmisor final
SONGS['stage5'] = dict(whole=64, ch=[
    """@v23 o5 r1 L a8 a8 >c8 <a8 >e8 <a8 >d8 c8 | <b8 b8 >d8 <b8 >f8 <b8 >e8 d8 | c8 c8 e8 c8 a8 c8 g8 e8 | f4 e4 d4 <b4 |
    a8 a8 >c8 <a8 >e8 <a8 >d8 c8 | <b8 b8 >d8 <b8 >g8 <b8 >f8 e8 | >c4 <b4 a4 g+4 | a2 r2""",
    """@v12 o3 [a8 >a8 <]4 L [a8 >a8 <]4 [g8 >g8 <]4 [f8 >f8 <]4 [e8 >e8 <]4 [a8 >a8 <]4 [g8 >g8 <]4
    [f8 >f8 <]2 [e8 >e8 <]2 [a8 >a8 <]4""",
    """@v29 o4 r1 L [a16 >c16 e16 c16 <]4 [g16 b16 >d16 <b16]4 [f16 a16 >c16 <a16]4 [e16 g+16 b16 g+16]4
    [a16 >c16 e16 c16 <]4 [g16 b16 >d16 <b16]4 [f16 a16 e16 g+16]4 [a16 >c16 e16 c16 <]4""",
    ""])

# ------------------------------------------------------------------ FINAL: marcha original de homenaje
CH_C, CH_F, CH_G = "[c8 g8]2", "[f8 >c8 <]2", "[g8 >d8 <]2"
AR_C, AR_F, AR_G = "[c16 e16 g16 e16]2", "[c16 f16 a16 f16]2", "[d16 g16 b16 g16]2"
ENDCH = "CFCGFCGGCFFFCGFC"
SONGS['ending'] = dict(whole=64, ch=[
    """@v23 o5 L c8 c8 e8 g8 | a4 g4 | e8 g8 a8 >c8 | <g2 | a8 g8 e8 d8 | c8 d8 e4 | d8 e8 g8 e8 | d2 |
    c8 c8 e8 g8 | a4 >c4 | d8 c8 <a8 g8 | a2 | g8 a8 >c8 d8 | e4 d4 | c8 <a8 g8 e8 | c2""",
    "@v12 o3 L " + " ".join({'C': CH_C, 'F': CH_F, 'G': CH_G}[c] for c in ENDCH),
    "@v28 o4 L " + " ".join({'C': AR_C, 'F': AR_F, 'G': AR_G}[c] for c in ENDCH),
    ""])

# ------------------------------------------------------------------ JEFE
W2 = 64
SONGS['boss'] = dict(whole=W2, ch=[
    """@v23 o5 L [e8 r8 e8 g8 r8 e8 a8 g8]2 [b8 r8 b8 >d8 r8 <b8 >e8 d8 <]2
    >e4 d4 c4 <b4 | a4 g4 f+4 d+4 | e8 g8 b8 >e8 d8 <b8 g8 e8 | d+2 <b2 >""",
    """@v11 o3 L [e8 e8 e8 e8 g8 e8 a8 b8]4 [c8 c8 c8 c8 d8 d8 d8 d8]2 [e8 e8 e8 e8 b8 b8 b8 b8]2""",
    """@v28 o4 L [e16 b16 g16 b16]16 [c16 g16 e16 g16]8 [e16 b16 g16 b16]4 [b16 >d+16 f+16 d+16 <]4""",
    """L [k8 h8 s8 h8]2 [k8 k8 s8 h8]2 [k16 k16 h8 s8 h8]4 [k8 h8 s8 x8]4 [k8 h8 s8 h8]4""",
])

# ------------------------------------------------------------------ TITULO
W3 = 112
SONGS['title'] = dict(whole=W3, ch=[
    """@v35 o5 L a2 >c4 <b4 | a4. e8 e2 | f2 a4 g4 | e1 | d2 f4 e4 | d4. c8 <b2 | >c4 <b4 a4 g+4 | a1 |""",
    """@v13 o3 L a1 a1 f1 e1 d1 g1 e1 a1""",
    """@v39 o4 L [a8 >c8 e8 c8 <]4 [f8 a8 >c8 <a8]2 [e8 g+8 b8 g+8]2 [d8 f8 a8 f8]2 [g8 b8 >d8 <b8]2 [e8 g+8 b8 g+8]2 [a8 >c8 e8 c8 <]2""",
    """L r1 r1 r1 r1 [k4 h4 s4 h4]4""",
])

# ------------------------------------------------------------------ JINGLES (sin bucle)
SONGS['relay'] = dict(whole=64, ch=[
    "@v13 o5 c16 e16 g16 >c16 e8 r8 \x84",
    "@v15 o4 c8 g8 >c8 r8 \x84",
    "\x84", "\x84"])
SONGS['clear'] = dict(whole=96, ch=[
    "@v13 o5 c8 c8 c8 e4 g8 >c4. <b8 a8 g8 a8 b8 >c2 \x84",
    "@v14 o4 e8 e8 e8 g4 b8 >e4. d8 c8 <b8 >c8 d8 e2 \x84",
    "@v12 o3 c4 c4 g4 g4 a4 f4 g4 c4 \x84",
    "k4 s4 k4 s4 k8 k8 s8 s8 x2 \x84"])
SONGS['gameover'] = dict(whole=120, ch=[
    "@v24 o5 e4 d4 c4 <b4 a2. r4 \x84",
    "@v14 o4 c4 <b4 a4 g+4 a2. r4 \x84",
    "@v13 o3 a2 e2 a2. r4 \x84",
    "x2 r2 r1 \x84"])


def compile_song(name, s):
    chans = []
    for ci, mml in enumerate(s['ch']):
        end = mml.endswith('\x84')
        mml = mml.replace('\x84', '')
        if ci == 3:
            chans.append(bytearray([0x84]))   # sin percusion de ruido
            continue
        data = compile_mml(mml, s['whole'], drums=(ci == 3)) if mml.strip() else bytearray()
        if end:
            data.append(0x84)
        elif 'L' in mml:
            data.append(0x83)
        else:
            data = bytearray([0x82]) + data + bytearray([0x83])
        chans.append(data)
    return chans


# ------------------------------------------------------------------ EFECTOS
# Cada paso: duracion, volumen, periodo (o control de ruido), delta de periodo por frame (con signo)
SFX = {
    'shoot':   (2, [(7, 3, 120, 14)]),
    'jump':    (2, [(8, 4, 420, -22)]),
    'hit':     (2, [(3, 3, 180, 30), (3, 5, 260, 30)]),
    'explode': (3, [(5, 6, 6, 0), (6, 10, 6, 0)]),
    'hurt':    (2, [(4, 2, 300, 30), (4, 2, 200, 30), (8, 4, 350, 25)]),
    'relay':   (2, [(4, 3, 254, 0), (4, 3, 190, 0), (4, 3, 127, 0), (10, 3, 95, 0)]),
    'ch1':     (2, [(5, 3, 213, 0), (10, 4, 160, 0)]),
    'ch2':     (2, [(5, 3, 160, 0), (5, 3, 127, 0), (10, 4, 107, 0)]),
    'ch3':     (2, [(4, 3, 300, -30), (4, 3, 260, -30), (10, 4, 140, 4)]),
    'deny':    (2, [(6, 3, 700, 0), (8, 3, 760, 0)]),
    'ping':    (2, [(3, 4, 60, 4)]),
    'pickup':  (2, [(3, 3, 180, -10), (3, 3, 120, -10), (6, 3, 90, 0)]),
    'bosshit': (2, [(3, 2, 500, -60), (5, 4, 400, 20)]),
    'cheat':   (2, [(4, 3, 180, 0), (4, 3, 120, 0), (4, 3, 90, 0), (12, 3, 60, 0)]),
    'alarm':   (2, [(6, 3, 300, 0), (6, 3, 220, 0), (6, 3, 300, 0), (6, 3, 220, 0)]),
    'stomp':   (2, [(4, 2, 900, 40), (8, 4, 1000, 0)]),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'music.inc'), 'w') as f:
        f.write("; generado por make_music.py - no editar\n")
        f.write("note_periods:\n")
        for i in range(0, NNOTES, 8):
            f.write("    dw %s\n" % ','.join(str(p) for p in periods[i:i + 8]))
        for i, name in enumerate(SONGS):
            f.write("MUS_%s EQU %d\n" % (name.upper(), i))
        f.write("music_table:\n")
        for name in SONGS:
            f.write("    dw mus_%s_0,mus_%s_1,mus_%s_2,mus_%s_3\n" % ((name,) * 4))
        total = 0
        for name, s in SONGS.items():
            for ci, data in enumerate(compile_song(name, s)):
                total += len(data)
                f.write("mus_%s_%d:\n" % (name, ci))
                for j in range(0, len(data), 24):
                    f.write("    db %s\n" % ','.join(str(b) for b in data[j:j + 24]))
        for i, name in enumerate(SFX):
            f.write("SFX_%s EQU %d\n" % (name.upper(), i + 1))
        f.write("sfx_table:\n")
        for name in SFX:
            f.write("    dw sfx_%s\n" % name)
        for name, (ch, steps) in SFX.items():
            f.write("sfx_%s:\n    db %d\n" % (name, ch))
            for (dur, vol, per, delta) in steps:
                f.write("    db %d,%d\n    dw %d\n    db %d\n" % (dur, vol, per, delta & 0xFF))
            f.write("    db 0\n")
    print("musica: %d bytes" % total)
