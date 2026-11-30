#!/usr/bin/env python3
"""Sólo prueba, v26e-prueba (27/11/2026): el j de v26c-prueba con el registro en CustomMapData/lat/v26e-1.txt.
Uso: prueba_v26e.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in (('call PreloadGenEnd("lat\\\\v26c-1.txt")', 'call PreloadGenEnd("lat\\\\v26e-1.txt")'),
                     ('call Reg("inicio v26c-prueba")', 'call Reg("inicio v26e-prueba")')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26e-prueba: registro lat\\v26e-1.txt')
