#!/usr/bin/env python3
"""v25z (27/11/2026), sobre v25y: el j no cambia; sólo la etiqueta del registro en la variante -prueba.

El cambio de v25z son los cuatro doodads del juego sin luz (doodads_v25z.cjs), importados con su misma ruta.
Uso: v25z.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes()
if b'lat\\\\v25y-1.txt' in src:
    for a, b in ((b'call PreloadGenEnd("lat\\\\v25y-1.txt")', b'call PreloadGenEnd("lat\\\\v25z-1.txt")'),
                 (b'call Reg("inicio v25y-prueba")', b'call Reg("inicio v25z-prueba")')):
        assert src.count(a) == 1, a
        src = src.replace(a, b)
Path(sys.argv[2]).write_bytes(src)
print('v25z')
