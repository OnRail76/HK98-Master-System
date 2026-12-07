#!/usr/bin/env python3
"""check_text.py - comprueba que ningun texto del juego se sale de su espacio.
 - mensajes y pistas del marcador: max 30 caracteres (fila 1, columnas 1-30)
 - nombres de jefe (bn1..bn5): max 18 (la barra de vida empieza en la columna 21)
 - textos de pantallas completas: max 32
"""
import re, sys, glob, os
ROOT = os.path.join(os.path.dirname(__file__), '..')
errs = []
for f in glob.glob(os.path.join(ROOT, 'src', '*.asm')):
    for n, line in enumerate(open(f, encoding='utf-8'), 1):
        m = re.match(r'\s*([A-Za-z_][\w.]*)?:?\s*db\s+(\d+,\d+,)?"([^"]*)"', line)
        if not m:
            continue
        label, pre, txt = m.group(1) or '', m.group(2), m.group(3)
        lim = 32 if pre else 30
        if re.match(r'bn\d', label):
            lim = 18
        if len(txt) > lim:
            errs.append("%s:%d: '%s' tiene %d caracteres (max %d)" % (os.path.basename(f), n, txt, len(txt), lim))
sys.path.insert(0, os.path.dirname(__file__))
import levels
for mk in levels.LEVELS:
    L = mk()
    for c, t in L.hints:
        if len(t) > 30:
            errs.append("pista fase %d: '%s'" % (L.num, t))
for e in errs:
    print("TEXTO:", e)
if errs:
    sys.exit(1)
print("textos: OK")
