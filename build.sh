#!/bin/sh
# Construye HONG KONG 98 para Master System: recursos -> ensamblado -> cabecera
set -e
cd "$(dirname "$0")"
python3 tools/make_assets.py
python3 tools/make_title.py
python3 tools/make_ending.py
python3 tools/make_music.py
python3 tools/check_text.py
python3 tools/z80asm.py src/main.asm build/hk98.sms --size 262144 --sym build/hk98.sym
python3 tools/fix_header.py build/hk98.sms
