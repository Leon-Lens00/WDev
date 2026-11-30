#!/usr/bin/env python3
"""Sólo prueba, v25a-prueba (26/11/2026): sobre el j de v25a.py aplicado a v24z-prueba.

Registro en CustomMapData/lat/v25a-1.txt (antes v24z-1.txt); conserva "fase", "mitad", "luzJefe" y "piezaLuz";
y "llamada" (v24z).
Uso: prueba_v25a.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24z-1.txt")', 'call PreloadGenEnd("lat\\\\v25a-1.txt")')
cambia('call Reg("inicio v24z-prueba")', 'call Reg("inicio v25a-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25a-prueba: registro lat\\v25a-1.txt')
