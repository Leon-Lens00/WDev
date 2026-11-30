#!/usr/bin/env python3
"""Sólo prueba, v26b-prueba (27/11/2026): sobre el j de v26b.py aplicado a v26a-prueba.

Sigue entrando directamente en el escenario 4, que ahora es la base militar de la derecha (no-muertos), y luego el
campo de Yetix (5, pingüinos) y el epílogo. Registro en CustomMapData/lat/v26b-1.txt (antes v26a-1.txt).
Uso: prueba_v26b.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v26a-1.txt")', 'call PreloadGenEnd("lat\\\\v26b-1.txt")')
cambia('call Reg("inicio v26a-prueba")', 'call Reg("inicio v26b-prueba")')
cambia('    // v26a-prueba: directo a la zona militar (campo), luego la base de Yetix.\n',
       '    // v26b-prueba: directo a la base militar, luego el campo de Yetix.\n')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26b-prueba: registro lat\\v26b-1.txt; directo a la base militar')
