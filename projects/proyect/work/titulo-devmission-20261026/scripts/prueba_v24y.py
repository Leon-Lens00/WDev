#!/usr/bin/env python3
"""Sólo prueba, v24y-prueba (26/11/2026): sobre el j de v24y.py aplicado a v24x-prueba.

Registro en CustomMapData/lat/v24y-1.txt (antes v24x-1.txt); conserva "fase", "mitad", "luzJefe" y "piezaLuz".
Uso: prueba_v24y.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24x-1.txt")', 'call PreloadGenEnd("lat\\\\v24y-1.txt")')
cambia('call Reg("inicio v24x-prueba")', 'call Reg("inicio v24y-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24y-prueba: registro lat\\v24y-1.txt')
