#!/usr/bin/env python3
"""playtest.py - ejecuta escenarios guionizados en el emulador de pruebas y monta capturas.

Uso: playtest.py nombre "f0-f1:BOTONES;..." frames shots [--poke f:addr:val ...] [--cheat] [--cp COL]
"""
import subprocess, sys, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
EMU = os.path.join(ROOT, 'emu', 'smsemu')
ROM = os.path.join(ROOT, 'build', 'hk98.sms')


def run(name, script, frames, shots, pokes=(), cheat=False, cp=None, extra=(), cols=2, scale=2, start=True):
    out = os.path.join(ROOT, 'build', 'pt_' + name)
    os.makedirs(out, exist_ok=True)
    lines = []
    if start:
        if cheat:
            lines += ["200 201 D", "206 207 D", "214 215 1"]
        else:
            lines += ["214 215 1"]
        lines += ["320 321 1"]
    for part in script.split(';'):
        part = part.strip()
        if not part:
            continue
        rng, btn = part.split(':')
        a, b = rng.split('-')
        lines.append("%s %s %s" % (a, b, btn))
    inp = os.path.join(out, 'input.txt')
    open(inp, 'w').write('\n'.join(lines) + '\n')
    cmd = [EMU, ROM, '--frames', str(frames), '--input', inp, '--outdir', out,
           '--shot', ','.join(str(s) for s in shots)]
    if cp is not None:
        cmd += ['--poke', '300:C199:%x' % cp]
    for p in pokes:
        cmd += ['--poke', p]
    cmd += list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.stderr.strip():
        print(r.stderr.strip()[:2000])
    ims = [Image.open(os.path.join(out, 'f%05d.ppm' % s)) for s in shots]
    rows = (len(ims) + cols - 1) // cols
    W, H = 256 * scale, 192 * scale
    grid = Image.new('RGB', (W * cols, H * rows))
    for i, im in enumerate(ims):
        grid.paste(im.resize((W, H), Image.NEAREST), ((i % cols) * W, (i // cols) * H))
    path = os.path.join(out, 'grid.png')
    grid.save(path)
    return path


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('script')
    ap.add_argument('frames', type=int)
    ap.add_argument('shots')
    ap.add_argument('--poke', action='append', default=[])
    ap.add_argument('--cheat', action='store_true')
    ap.add_argument('--cp', type=int)
    ap.add_argument('--cols', type=int, default=2)
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--extra', action='append', default=[])
    a = ap.parse_args()
    extra = []
    for e in a.extra:
        extra += e.split()
    print(run(a.name, a.script, a.frames, [int(x) for x in a.shots.split(',')], a.poke, a.cheat, a.cp, extra, a.cols, a.scale))
