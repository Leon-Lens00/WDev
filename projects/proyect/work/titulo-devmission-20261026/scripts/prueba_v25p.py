#!/usr/bin/env python3
"""Sólo prueba, v25p-prueba (26/11/2026): sobre el j de v25p.py aplicado a v25o-prueba.

Registro en CustomMapData/lat/v25p-1.txt (antes v25o-1.txt); conserva los de v25o.
Uso: prueba_v25p.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25o-1.txt")', 'call PreloadGenEnd("lat\\\\v25p-1.txt")')
cambia('call Reg("inicio v25o-prueba")', 'call Reg("inicio v25p-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25p-prueba: registro lat\\v25p-1.txt')
