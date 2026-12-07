#!/usr/bin/env python3
"""
z80asm.py - Ensamblador Z80 de dos pasadas para el proyecto HONG KONG 98 (Master System).

Sintaxis Zilog estandar (compatible en lo basico con pasmo / sjasmplus):
  etiqueta:            etiqueta global
  .local:              etiqueta local (ambito: ultima etiqueta global)
  NOMBRE EQU expr      constante   (tambien  NOMBRE = expr)
  ORG addr             fija PC (y posicion en el fichero salvo SEEK)
  SEEK pos             fija la posicion de escritura en el fichero ROM
  DB / DEFB / BYTE     bytes y cadenas "texto"
  DW / DEFW / WORD     palabras de 16 bits
  DS n[,relleno]       reserva
  ALIGN n              alinea PC (y fichero) a multiplo de n
  INCBIN "fichero"     incluye binario
  INCLUDE "fichero"    incluye fuente
  RSSET / RB / RW      (no) -> usar EQU
Expresiones: + - * / % & | ^ ~ << >>, parentesis, $ (PC actual),
  numeros $FF 0xFF 0FFh %0101 0b0101 'c', LOW(x) HIGH(x).

Uso: z80asm.py entrada.asm salida.bin [--size N] [--sym fichero.sym]
"""
import sys, os, re

class AsmError(Exception):
    pass

R8 = {'b': 0, 'c': 1, 'd': 2, 'e': 3, 'h': 4, 'l': 5, '(hl)': 6, 'a': 7}
RP = {'bc': 0, 'de': 1, 'hl': 2, 'sp': 3}
RP2 = {'bc': 0, 'de': 1, 'hl': 2, 'af': 3}
CC = {'nz': 0, 'z': 1, 'nc': 2, 'c': 3, 'po': 4, 'pe': 5, 'p': 6, 'm': 7}
ALU = {'add': 0, 'adc': 1, 'sub': 2, 'sbc': 3, 'and': 4, 'xor': 5, 'or': 6, 'cp': 7}
ROT = {'rlc': 0, 'rrc': 1, 'rl': 2, 'rr': 3, 'sla': 4, 'sra': 5, 'sll': 6, 'srl': 7}
SIMPLE = {
    'nop': [0x00], 'halt': [0x76], 'di': [0xF3], 'ei': [0xFB], 'exx': [0xD9],
    'rlca': [0x07], 'rrca': [0x0F], 'rla': [0x17], 'rra': [0x1F], 'daa': [0x27],
    'cpl': [0x2F], 'scf': [0x37], 'ccf': [0x3F], 'neg': [0xED, 0x44],
    'reti': [0xED, 0x4D], 'retn': [0xED, 0x45], 'rld': [0xED, 0x6F], 'rrd': [0xED, 0x67],
    'ldi': [0xED, 0xA0], 'ldir': [0xED, 0xB0], 'ldd': [0xED, 0xA8], 'lddr': [0xED, 0xB8],
    'cpi': [0xED, 0xA1], 'cpir': [0xED, 0xB1], 'cpd': [0xED, 0xA9], 'cpdr': [0xED, 0xB9],
    'ini': [0xED, 0xA2], 'inir': [0xED, 0xB2], 'ind': [0xED, 0xAA], 'indr': [0xED, 0xBA],
    'outi': [0xED, 0xA3], 'otir': [0xED, 0xB3], 'outd': [0xED, 0xAB], 'otdr': [0xED, 0xBB],
}

TOKEN_RE = re.compile(r"""
    (?P<ws>\s+)|
    (?P<num>\$[0-9a-fA-F]+|0x[0-9a-fA-F]+|%[01]+|0b[01]+|[0-9][0-9a-fA-F]*[hH]|[0-9]+)|
    (?P<chr>'(?:\\.|[^'])')|
    (?P<id>[A-Za-z_.@][A-Za-z0-9_.@]*)|
    (?P<op><<|>>|<=|>=|==|!=|[-+*/%&|^~()<>]|\$)
""", re.X)


def split_operands(s):
    """Separa operandos por comas de primer nivel, respetando cadenas y parentesis."""
    out, cur, depth, q = [], '', 0, None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in '"':
            q = ch; cur += ch; continue
        if ch == "'" and not cur.lower().endswith('af'):
            # caracter 'x'
            q = ch; cur += ch; continue
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def strip_comment(line):
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
            continue
        if ch == '"':
            q = ch
        elif ch == "'":
            # af' no es cadena
            if i >= 2 and line[i-2:i].lower() == 'af':
                continue
            q = ch
        elif ch == ';':
            return line[:i]
    return line


class Assembler:
    def __init__(self):
        self.symbols = {}
        self.pass_no = 1
        self.out = {}
        self.pc = 0
        self.fpos = 0
        self.global_label = ''
        self.errors = []
        self.max_fpos = 0
        self.undefined_ok = True

    # ---------------------------------------------------------- expresiones
    def full_name(self, name):
        if name.startswith('.') or name.startswith('@'):
            return self.global_label + name
        return name

    def eval(self, expr):
        expr = expr.strip()
        toks = []
        pos = 0
        while pos < len(expr):
            m = TOKEN_RE.match(expr, pos)
            if not m:
                raise AsmError("expresion invalida: %r" % expr)
            pos = m.end()
            k = m.lastgroup
            v = m.group(k)
            if k == 'ws':
                continue
            if k == 'num':
                if v.startswith('$'):
                    n = int(v[1:], 16)
                elif v.lower().startswith('0x'):
                    n = int(v[2:], 16)
                elif v.startswith('%'):
                    n = int(v[1:], 2)
                elif v.lower().startswith('0b') and all(c in '01' for c in v[2:]):
                    n = int(v[2:], 2)
                elif v[-1] in 'hH':
                    n = int(v[:-1], 16)
                else:
                    n = int(v)
                toks.append(str(n))
            elif k == 'chr':
                c = v[1:-1]
                if c.startswith('\\'):
                    c = {'n': '\n', '0': '\0', '\\': '\\', "'": "'"}.get(c[1], c[1])
                toks.append(str(ord(c)))
            elif k == 'op':
                if v == '$':
                    toks.append(str(self.pc))
                elif v == '/':
                    toks.append('//')
                else:
                    toks.append(v)
            elif k == 'id':
                lv = v.lower()
                if lv in ('low', 'lo'):
                    toks.append('_lo')
                elif lv in ('high', 'hi'):
                    toks.append('_hi')
                else:
                    name = self.full_name(v)
                    if name in self.symbols:
                        toks.append(str(self.symbols[name]))
                    elif self.pass_no == 1:
                        toks.append('0')
                        self.unresolved = True
                    else:
                        raise AsmError("simbolo no definido: %s" % name)
        try:
            return int(eval(' '.join(toks), {'__builtins__': {}},
                            {'_lo': lambda x: x & 0xFF, '_hi': lambda x: (x >> 8) & 0xFF}))
        except AsmError:
            raise
        except Exception as e:
            raise AsmError("error evaluando %r: %s" % (expr, e))

    # ---------------------------------------------------------- salida
    def emit(self, bs):
        for b in bs:
            if self.pass_no == 2:
                if self.fpos in self.out and self.out[self.fpos] != (b & 0xFF):
                    pass
                self.out[self.fpos] = b & 0xFF
            self.fpos += 1
            self.pc += 1
        self.max_fpos = max(self.max_fpos, self.fpos)

    def byte(self, v):
        if self.pass_no == 2 and not (-128 <= v <= 255):
            raise AsmError("valor de byte fuera de rango: %d" % v)
        return v & 0xFF

    def word(self, v):
        if self.pass_no == 2 and not (-32768 <= v <= 65535):
            raise AsmError("valor de palabra fuera de rango: %d" % v)
        return [v & 0xFF, (v >> 8) & 0xFF]

    # ---------------------------------------------------------- operandos
    def classify(self, op):
        """Devuelve (tipo, valor). tipos: r8, rp, ind_rp, ind_ix, ind_nn, imm, cc, special"""
        o = op.strip()
        lo = o.lower().replace(' ', '')
        if lo in R8:
            return ('r8', lo)
        if lo in ('ix', 'iy'):
            return ('ixr', lo)
        if lo in ('bc', 'de', 'hl', 'sp', 'af'):
            return ('rp', lo)
        if lo in ("af'",):
            return ('afp', lo)
        if lo in ('i', 'r'):
            return ('ir', lo)
        if lo in ('(bc)', '(de)', '(sp)', '(c)'):
            return ('ind', lo)
        m = re.match(r'^\((ix|iy)\s*([+-].*)?\)$', o, re.I)
        if m and self._balanced_outer(o):
            reg = m.group(1).lower()
            d = 0
            if m.group(2):
                d = self.eval(m.group(2))
            if self.pass_no == 2 and not (-128 <= d <= 127):
                raise AsmError("desplazamiento fuera de rango: %d" % d)
            return ('ind_ix', (reg, d))
        if o.startswith('(') and o.endswith(')') and self._balanced_outer(o):
            return ('ind_nn', self.eval(o[1:-1]))
        return ('imm', o)

    @staticmethod
    def _balanced_outer(o):
        depth = 0
        for i, ch in enumerate(o):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i != len(o) - 1:
                    return False
        return True

    # ---------------------------------------------------------- instrucciones
    def r8_with_ix(self, op):
        """Para operandos r8 / (hl) / (ix+d): devuelve (prefijo, codigo, desplazamiento|None)."""
        t, v = self.classify(op)
        if t == 'r8':
            return (None, R8[v], None)
        if t == 'ind_ix':
            return (0xDD if v[0] == 'ix' else 0xFD, 6, v[1])
        raise AsmError("operando de 8 bits invalido: %s" % op)

    def is_r8ish(self, op):
        t, v = self.classify(op)
        return t in ('r8', 'ind_ix')

    def assemble_ins(self, mn, ops):
        mn = mn.lower()
        n = len(ops)
        if mn in SIMPLE and n == 0:
            return SIMPLE[mn]
        if mn == 'ld':
            return self.ins_ld(ops)
        if mn in ('push', 'pop'):
            base = 0xC5 if mn == 'push' else 0xC1
            t, v = self.classify(ops[0])
            if t == 'ixr':
                return [0xDD if v == 'ix' else 0xFD, base + 0x20]
            if t == 'rp' and v in RP2:
                return [base + (RP2[v] << 4)]
            raise AsmError("push/pop invalido")
        if mn == 'ex':
            a, b = [x.lower().replace(' ', '') for x in ops]
            if a == 'de' and b == 'hl':
                return [0xEB]
            if a == 'af' and b == "af'":
                return [0x08]
            if a == '(sp)' and b == 'hl':
                return [0xE3]
            if a == '(sp)' and b in ('ix', 'iy'):
                return [0xDD if b == 'ix' else 0xFD, 0xE3]
            raise AsmError("ex invalido")
        if mn in ALU:
            if n == 2:
                t0, v0 = self.classify(ops[0])
                if mn in ('add', 'adc', 'sbc') and t0 == 'rp' and v0 == 'hl':
                    t1, v1 = self.classify(ops[1])
                    if t1 != 'rp' or v1 not in RP:
                        raise AsmError("operando 16 bits invalido")
                    if mn == 'add':
                        return [0x09 + (RP[v1] << 4)]
                    if mn == 'adc':
                        return [0xED, 0x4A + (RP[v1] << 4)]
                    return [0xED, 0x42 + (RP[v1] << 4)]
                if mn == 'add' and t0 == 'ixr':
                    t1, v1 = self.classify(ops[1])
                    pre = 0xDD if v0 == 'ix' else 0xFD
                    if t1 == 'ixr' and v1 == v0:
                        return [pre, 0x29]
                    if t1 == 'rp' and v1 in ('bc', 'de', 'sp'):
                        return [pre, 0x09 + (RP[v1] << 4)]
                    raise AsmError("add ix invalido")
                if t0 == 'r8' and v0 == 'a':
                    ops = ops[1:]
                else:
                    raise AsmError("alu invalido")
            op = ops[0]
            if self.is_r8ish(op):
                pre, r, d = self.r8_with_ix(op)
                code = [0x80 + (ALU[mn] << 3) + r]
                if pre:
                    return [pre] + code + [self.byte(d)]
                return code
            return [0xC6 + (ALU[mn] << 3), self.byte(self.eval(op))]
        if mn in ('inc', 'dec'):
            t, v = self.classify(ops[0])
            if t == 'rp' and v in RP:
                return [(0x03 if mn == 'inc' else 0x0B) + (RP[v] << 4)]
            if t == 'ixr':
                return [0xDD if v == 'ix' else 0xFD, 0x23 if mn == 'inc' else 0x2B]
            pre, r, d = self.r8_with_ix(ops[0])
            code = [(0x04 if mn == 'inc' else 0x05) + (r << 3)]
            if pre:
                return [pre] + code + [self.byte(d)]
            return code
        if mn in ROT and n == 1:
            pre, r, d = self.r8_with_ix(ops[0])
            if pre:
                return [pre, 0xCB, self.byte(d), (ROT[mn] << 3) + r]
            return [0xCB, (ROT[mn] << 3) + r]
        if mn in ('bit', 'set', 'res'):
            b = self.eval(ops[0])
            if not 0 <= b <= 7:
                raise AsmError("bit fuera de rango")
            base = {'bit': 0x40, 'res': 0x80, 'set': 0xC0}[mn]
            pre, r, d = self.r8_with_ix(ops[1])
            if pre:
                return [pre, 0xCB, self.byte(d), base + (b << 3) + r]
            return [0xCB, base + (b << 3) + r]
        if mn == 'jp':
            if n == 1:
                lo = ops[0].lower().replace(' ', '')
                if lo == '(hl)':
                    return [0xE9]
                if lo == '(ix)':
                    return [0xDD, 0xE9]
                if lo == '(iy)':
                    return [0xFD, 0xE9]
                return [0xC3] + self.word(self.eval(ops[0]))
            cc = ops[0].lower()
            return [0xC2 + (CC[cc] << 3)] + self.word(self.eval(ops[1]))
        if mn == 'jr' and self.cur_key in self.long_jr:
            if n == 1:
                return [0xC3] + self.word(self.eval(ops[0]))
            return [0xC2 + (CC[ops[0].lower()] << 3)] + self.word(self.eval(ops[1]))
        if mn == 'jr' or mn == 'djnz':
            if mn == 'djnz':
                opc, tgt = 0x10, ops[0]
            elif n == 1:
                opc, tgt = 0x18, ops[0]
            else:
                cc = ops[0].lower()
                if cc not in ('nz', 'z', 'nc', 'c'):
                    raise AsmError("condicion jr invalida")
                opc, tgt = 0x20 + (CC[cc] << 3), ops[1]
            t = self.eval(tgt)
            d = t - (self.pc + 2)
            if self.pass_no == 2 and not (-128 <= d <= 127):
                if mn == 'jr':
                    self.new_long.add(self.cur_key)
                raise AsmError("salto relativo fuera de rango (%d)" % d)
            return [opc, d & 0xFF]
        if mn == 'call':
            if n == 1:
                return [0xCD] + self.word(self.eval(ops[0]))
            return [0xC4 + (CC[ops[0].lower()] << 3)] + self.word(self.eval(ops[1]))
        if mn == 'ret':
            if n == 0:
                return [0xC9]
            return [0xC0 + (CC[ops[0].lower()] << 3)]
        if mn == 'rst':
            v = self.eval(ops[0])
            if v not in (0, 8, 0x10, 0x18, 0x20, 0x28, 0x30, 0x38):
                raise AsmError("rst invalido")
            return [0xC7 + v]
        if mn == 'im':
            v = self.eval(ops[0])
            return [0xED, {0: 0x46, 1: 0x56, 2: 0x5E}[v]]
        if mn == 'in':
            t0, v0 = self.classify(ops[0])
            t1, v1 = self.classify(ops[1])
            if t1 == 'ind' and v1 == '(c)':
                return [0xED, 0x40 + (R8[v0] << 3)]
            if t0 == 'r8' and v0 == 'a' and t1 == 'ind_nn':
                return [0xDB, self.byte(v1)]
            raise AsmError("in invalido")
        if mn == 'out':
            t0, v0 = self.classify(ops[0])
            t1, v1 = self.classify(ops[1])
            if t0 == 'ind' and v0 == '(c)':
                return [0xED, 0x41 + (R8[v1] << 3)]
            if t0 == 'ind_nn' and t1 == 'r8' and v1 == 'a':
                return [0xD3, self.byte(v0)]
            raise AsmError("out invalido")
        raise AsmError("instruccion desconocida: %s %s" % (mn, ','.join(ops)))

    def ins_ld(self, ops):
        if len(ops) != 2:
            raise AsmError("ld necesita 2 operandos")
        d, s = ops
        td, vd = self.classify(d)
        ts, vs = self.classify(s)
        # 8 bits
        if td in ('r8', 'ind_ix') and ts in ('r8', 'ind_ix'):
            if td == 'ind_ix' and ts == 'ind_ix':
                raise AsmError("ld (ix),(ix) invalido")
            pd, rd, dd = self.r8_with_ix(d)
            ps, rs, ds = self.r8_with_ix(s)
            if rd == 6 and rs == 6:
                raise AsmError("ld (hl),(hl) invalido")
            pre = pd or ps
            dis = dd if dd is not None else ds
            code = [0x40 + (rd << 3) + rs]
            if pre:
                return [pre] + code + [self.byte(dis)]
            return code
        if td in ('r8', 'ind_ix') and ts == 'imm':
            pd, rd, dd = self.r8_with_ix(d)
            v = self.byte(self.eval(vs))
            if pd:
                return [pd, 0x36, self.byte(dd), v]
            return [0x06 + (rd << 3), v]
        if td == 'r8' and vd == 'a':
            if ts == 'ind' and vs in ('(bc)', '(de)'):
                return [0x0A if vs == '(bc)' else 0x1A]
            if ts == 'ind_nn':
                return [0x3A] + self.word(vs)
            if ts == 'ir':
                return [0xED, 0x57 if vs == 'i' else 0x5F]
        if ts == 'r8' and vs == 'a':
            if td == 'ind' and vd in ('(bc)', '(de)'):
                return [0x02 if vd == '(bc)' else 0x12]
            if td == 'ind_nn':
                return [0x32] + self.word(vd)
            if td == 'ir':
                return [0xED, 0x47 if vd == 'i' else 0x4F]
        # 16 bits
        if td == 'rp' and vd in RP:
            if ts == 'imm':
                return [0x01 + (RP[vd] << 4)] + self.word(self.eval(vs))
            if ts == 'ind_nn':
                if vd == 'hl':
                    return [0x2A] + self.word(vs)
                return [0xED, 0x4B + (RP[vd] << 4)] + self.word(vs)
            if vd == 'sp' and ts == 'rp' and vs == 'hl':
                return [0xF9]
            if vd == 'sp' and ts == 'ixr':
                return [0xDD if vs == 'ix' else 0xFD, 0xF9]
        if td == 'ixr':
            pre = 0xDD if vd == 'ix' else 0xFD
            if ts == 'imm':
                return [pre, 0x21] + self.word(self.eval(vs))
            if ts == 'ind_nn':
                return [pre, 0x2A] + self.word(vs)
        if td == 'ind_nn':
            if ts == 'rp' and vs == 'hl':
                return [0x22] + self.word(vd)
            if ts == 'rp' and vs in RP:
                return [0xED, 0x43 + (RP[vs] << 4)] + self.word(vd)
            if ts == 'ixr':
                return [0xDD if vs == 'ix' else 0xFD, 0x22] + self.word(vd)
        raise AsmError("ld invalido: %s,%s" % (d, s))

    # ---------------------------------------------------------- lineas
    def parse_line(self, line, fname, lineno, depth):
        raw = strip_comment(line).rstrip()
        if not raw.strip():
            return
        # etiqueta
        label = None
        m = re.match(r'^\s*([A-Za-z_.@][A-Za-z0-9_.@]*):\s*(.*)$', raw)
        if m:
            label, rest = m.group(1), m.group(2)
        else:
            m = re.match(r'^([A-Za-z_.@][A-Za-z0-9_.@]*)\s+(equ|=)\s*(.*)$', raw, re.I) or \
                re.match(r'^\s*([A-Za-z_.@][A-Za-z0-9_.@]*)\s*(=)\s*(.*)$', raw, re.I)
            if m:
                name = self.full_name(m.group(1))
                self.unresolved = False
                v = self.eval(m.group(3))
                self.symbols[name] = v
                return
            # etiqueta sin dos puntos en columna 0
            m = re.match(r'^([A-Za-z_.@][A-Za-z0-9_.@]*)(\s+.*)?$', raw)
            if m and not raw[0].isspace() and m.group(1).lower() not in SIMPLE and \
                    m.group(1).lower() not in KNOWN_MN:
                label, rest = m.group(1), (m.group(2) or '')
            else:
                rest = raw
        if label:
            if not (label.startswith('.') or label.startswith('@')):
                self.global_label = label
            name = self.full_name(label)
            if self.pass_no == 1 and name in self.symbols and name not in self.equ_names:
                if self.symbols[name] != self.pc:
                    raise AsmError("etiqueta duplicada: %s" % name)
            self.symbols[name] = self.pc
            # "label equ x" tras dos puntos
            m2 = re.match(r'^(equ|=)\s*(.*)$', rest.strip(), re.I)
            if m2:
                self.symbols[name] = self.eval(m2.group(2))
                self.equ_names.add(name)
                return
        rest = rest.strip()
        if not rest:
            return
        parts = rest.split(None, 1)
        mn = parts[0].lower()
        if mn.startswith('.') and mn[1:] in DIRECTIVES:
            mn = mn[1:]
        opstr = parts[1] if len(parts) > 1 else ''
        ops = split_operands(opstr) if opstr else []
        if mn == 'org':
            self.pc = self.eval(ops[0])
            self.fpos = self.pc if not self.seek_mode else self.fpos
            return
        if mn == 'seek':
            self.fpos = self.eval(ops[0])
            self.seek_mode = True
            return
        if mn == 'bankorg':
            # bankorg banco, direccion_logica
            b = self.eval(ops[0]); a = self.eval(ops[1])
            self.fpos = b * 0x4000 + (a & 0x3FFF)
            self.pc = a
            self.seek_mode = True
            return
        if mn in ('db', 'defb', 'byte', 'dm', 'defm'):
            for o in ops:
                if o.startswith('"') and o.endswith('"'):
                    self.emit([ord(c) for c in o[1:-1]])
                else:
                    self.emit([self.byte(self.eval(o))])
            return
        if mn in ('dw', 'defw', 'word'):
            for o in ops:
                self.emit(self.word(self.eval(o)))
            return
        if mn in ('ds', 'defs', 'block'):
            cnt = self.eval(ops[0])
            fill = self.eval(ops[1]) if len(ops) > 1 else 0
            self.emit([fill] * cnt)
            return
        if mn == 'align':
            a = self.eval(ops[0])
            while self.pc % a:
                self.emit([0])
            return
        if mn == 'incbin':
            fn = ops[0].strip('"')
            path = os.path.join(os.path.dirname(fname), fn)
            with open(path, 'rb') as f:
                data = f.read()
            if len(ops) > 1:
                off = self.eval(ops[1])
                ln = self.eval(ops[2]) if len(ops) > 2 else len(data) - off
                data = data[off:off + ln]
            self.emit(list(data))
            return
        if mn == 'include':
            fn = ops[0].strip('"')
            path = os.path.join(os.path.dirname(fname), fn)
            self.assemble_file(path, depth + 1)
            return
        if mn in ('assert',):
            if self.pass_no == 2 and not self.eval(ops[0]):
                raise AsmError("ASSERT fallido: %s" % ops[0])
            return
        if mn in ('end',):
            return
        bs = self.assemble_ins(mn, ops)
        self.emit(bs)

    def assemble_file(self, path, depth=0):
        if depth > 16:
            raise AsmError("include demasiado profundo")
        with open(path, encoding='utf-8') as f:
            lines = f.readlines()
        for i, line in enumerate(lines, 1):
            self.cur_key = (path, i)
            try:
                self.parse_line(line, path, i, depth)
            except AsmError as e:
                msg = "%s:%d: %s\n    %s" % (path, i, e, line.rstrip())
                if self.pass_no == 2:
                    self.errors.append(msg)
                else:
                    if 'no definido' not in str(e):
                        self.errors.append(msg)

    def run(self, path):
        self.long_jr = set()
        for it in range(20):
            self.new_long = set()
            errs = self.run_once(path)
            if self.new_long:
                self.long_jr |= self.new_long
                continue
            if self.long_jr and it == 0:
                pass
            return errs
        return errs

    def run_once(self, path):
        self.equ_names = set()
        self.symbols = {}
        self.out = {}
        for p in (1, 2):
            self.pass_no = p
            self.pc = 0
            self.fpos = 0
            self.seek_mode = False
            self.global_label = ''
            self.errors = []
            self.assemble_file(path)
            if self.errors and p == 1:
                break
        return self.errors


DIRECTIVES = {'org', 'seek', 'db', 'defb', 'byte', 'dw', 'defw', 'word', 'ds', 'defs', 'block',
              'align', 'incbin', 'include', 'equ', 'end', 'assert', 'bankorg', 'dm', 'defm'}
KNOWN_MN = DIRECTIVES | {'ld', 'push', 'pop', 'ex', 'inc', 'dec', 'bit', 'set', 'res', 'jp', 'jr',
                         'djnz', 'call', 'ret', 'rst', 'im', 'in', 'out'} | set(ALU) | set(ROT)


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        sys.exit(1)
    src, dst = args[0], args[1]
    size = None
    symf = None
    if '--size' in args:
        size = int(args[args.index('--size') + 1], 0)
    if '--sym' in args:
        symf = args[args.index('--sym') + 1]
    a = Assembler()
    errs = a.run(src)
    if errs:
        for e in errs[:40]:
            print(e, file=sys.stderr)
        print("%d errores" % len(errs), file=sys.stderr)
        sys.exit(1)
    top = max(a.out.keys()) + 1 if a.out else 0
    if size is None:
        size = top
    if top > size:
        print("ERROR: el binario (%d bytes) excede el tamano %d" % (top, size), file=sys.stderr)
        sys.exit(1)
    buf = bytearray([0xFF] * size)
    for k, v in a.out.items():
        buf[k] = v
    with open(dst, 'wb') as f:
        f.write(buf)
    if symf:
        with open(symf, 'w') as f:
            for k, v in sorted(a.symbols.items(), key=lambda kv: kv[1]):
                f.write("%04X %s\n" % (v & 0xFFFF, k))
    print("OK %s: %d bytes usados (max pos %d), %d simbolos" % (dst, len(a.out), top, len(a.symbols)))


if __name__ == '__main__':
    main()
