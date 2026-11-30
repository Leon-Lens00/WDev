#!/usr/bin/env python3
"""Sólo prueba, v26c-prueba (27/11/2026): el j de v26b-prueba con el registro en CustomMapData/lat/v26c-1.txt.
Uso: prueba_v26c.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in (('call PreloadGenEnd("lat\\\\v26b-1.txt")', 'call PreloadGenEnd("lat\\\\v26c-1.txt")'),
                     ('call Reg("inicio v26b-prueba")', 'call Reg("inicio v26c-prueba")')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26c-prueba: registro lat\\v26c-1.txt')
