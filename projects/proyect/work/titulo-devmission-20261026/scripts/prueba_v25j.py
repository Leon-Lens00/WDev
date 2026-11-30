#!/usr/bin/env python3
"""Sólo prueba, v25j-prueba (26/11/2026): sobre el j de v25j.py aplicado a v25i-prueba.

Registro en CustomMapData/lat/v25j-1.txt (antes v25i-1.txt); conserva todos los de v25i.
Uso: prueba_v25j.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25i-1.txt")', 'call PreloadGenEnd("lat\\\\v25j-1.txt")')
cambia('call Reg("inicio v25i-prueba")', 'call Reg("inicio v25j-prueba")')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25j-prueba: registro lat\\v25j-1.txt')
