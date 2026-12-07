#!/usr/bin/env python3
"""fix_header.py - calcula la suma de control de la cabecera SEGA (rango declarado de 32 KB)."""
import sys
rom = bytearray(open(sys.argv[1], 'rb').read())
assert rom[0x7FF0:0x7FF8] == b'TMR SEGA'
s = sum(rom[0:0x7FF0]) & 0xFFFF
rom[0x7FFA] = s & 0xFF
rom[0x7FFB] = s >> 8
open(sys.argv[1], 'wb').write(rom)
print("checksum %04X" % s)
