#!/usr/bin/env python3
"""v26v (28/11/2026), sobre v26u: el j sólo cambia el nombre de los registros (v26u -> v26v) en prueba, lan y
jugadores-registro; las demás variantes quedan iguales. Lo nuevo de v26v son las texturas (texturas_v26v.py).
Uso: v26v.py ENTRADA_V26U.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes()
for a, b in ((b'call Reg("inicio v26u-prueba")', b'call Reg("inicio v26v-prueba")'),
             (b'call PreloadGenEnd("lat\\\\v26u-1.txt")', b'call PreloadGenEnd("lat\\\\v26v-1.txt")'),
             (b'call Reg("inicio v26u-lan")', b'call Reg("inicio v26v-lan")'),
             (b'"lat\\\\v26u-lan-j"', b'"lat\\\\v26v-lan-j"'),
             (b'call Reg("inicio v26u-jugadores-registro")', b'call Reg("inicio v26v-jugadores-registro")'),
             (b'"lat\\\\v26u-registro-j"', b'"lat\\\\v26v-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
Path(sys.argv[2]).write_bytes(src)
