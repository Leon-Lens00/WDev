#!/usr/bin/env python3
"""Sólo prueba, v26h-prueba (27/11/2026): el j de v26g-prueba con el registro en lat/v26h-1.txt.
Uso: prueba_v26h.py ENTRADA.j SALIDA.j   (ENTRADA = j de v26g-prueba)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
for viejo, nuevo in (('call PreloadGenEnd("lat\\\\v26g-1.txt")', 'call PreloadGenEnd("lat\\\\v26h-1.txt")'),
                     ('call Reg("inicio v26g-prueba")', 'call Reg("inicio v26h-prueba")')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26h-prueba: registro lat\\v26h-1.txt')
