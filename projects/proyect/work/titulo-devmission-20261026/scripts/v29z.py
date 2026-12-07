#!/usr/bin/env python3
"""v29z (02/12/2026): sólo cambian texturas de la interfaz (interfaz_v29z.py). El j es el de v29y; en la prueba cambia
el nombre del registro (lat\\v29z-1.txt).
Uso: v29z.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Man_Baja' in src and 'v29z' not in src
if 'call PreloadGenEnd("lat\\\\v29y-1.txt")' in src:
    for a, b in (('call PreloadGenEnd("lat\\\\v29y-1.txt")', 'call PreloadGenEnd("lat\\\\v29z-1.txt")'),
                 ('call Reg("inicio v29y-prueba")', 'call Reg("inicio v29z-prueba")')):
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    print('v29z listo prueba')
else:
    print('v29z listo normal (j igual a v29y)')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
