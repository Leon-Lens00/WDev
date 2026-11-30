#!/usr/bin/env python3
"""Sólo prueba, v25e-prueba (26/11/2026): sobre el j de v25e.py aplicado a v25d-prueba.

Registro en CustomMapData/lat/v25e-1.txt (antes v25d-1.txt); conserva todos los de v25d ("premio", "panel",
"lanza", "tope" con cupos de los jugadores 0 y 1, etc.).
Uso: prueba_v25e.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25d-1.txt")', 'call PreloadGenEnd("lat\\\\v25e-1.txt")')
cambia('call Reg("inicio v25d-prueba")', 'call Reg("inicio v25e-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25e-prueba: registro lat\\v25e-1.txt')
