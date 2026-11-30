#!/usr/bin/env python3
"""Sólo prueba, v25g-prueba (26/11/2026): sobre el j de v25g.py aplicado a v25f-prueba.

Nuevos: los Cop_Log "rush ..." de v25g también van al registro (manos, cartas elegidas, mejoras del héroe, arma
nueva, pantallas informativas).
Registro en CustomMapData/lat/v25g-1.txt (antes v25f-1.txt); conserva todos los de v25f.
Uso: prueba_v25g.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25f-1.txt")', 'call PreloadGenEnd("lat\\\\v25g-1.txt")')
cambia('call Reg("inicio v25f-prueba")', 'call Reg("inicio v25g-prueba")')
patron = r'(\n[ \t]*set Cop_Log = "rush [^\n]*\n([ \t]*)call ExecuteFunc\("Cop_Anotar"\)\n)'
n = len(re.findall(patron, src))
assert n == 6, n
src = re.sub(patron, r'\1\2call Reg(Cop_Log)\n', src)
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25g-prueba: registro lat\\v25g-1.txt')
