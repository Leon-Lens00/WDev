#!/usr/bin/env python3
"""Sólo prueba, v24r-prueba (26/11/2026): sobre el j de v24r.py aplicado a v24q-prueba.

Registro en CustomMapData/lat/v24r-1.txt (antes v24q-1.txt); el resto del registro es el de v24q-prueba
(la subida al pasar de mapa ya anota los tiers de las 7 categorías del jugador 0).
Uso: prueba_v24r.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24q-1.txt")', 'call PreloadGenEnd("lat\\\\v24r-1.txt")')
cambia('call Reg("inicio v24q-prueba")', 'call Reg("inicio v24r-prueba")')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24r-prueba: registro lat\\v24r-1.txt')
