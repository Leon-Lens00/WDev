#!/usr/bin/env python3
"""Sólo prueba, v25k-prueba (26/11/2026): sobre el j de v25k.py aplicado a v25j-prueba.

Registro en CustomMapData/lat/v25k-1.txt (antes v25j-1.txt); conserva todos los de v25j.
Uso: prueba_v25k.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25j-1.txt")', 'call PreloadGenEnd("lat\\\\v25k-1.txt")')
cambia('call Reg("inicio v25j-prueba")', 'call Reg("inicio v25k-prueba")')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25k-prueba: registro lat\\v25k-1.txt')
