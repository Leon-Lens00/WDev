#!/usr/bin/env python3
"""Sólo prueba, v24s-prueba (26/11/2026): sobre el j de v24s.py aplicado a v24r-prueba.

Registro en CustomMapData/lat/v24s-1.txt (antes v24r-1.txt); la línea de la subida al pasar de mapa añade cuántas
cartas T1 pasaron a T2 (cartasT1, del último jugador).
Uso: prueba_v24s.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24r-1.txt")', 'call PreloadGenEnd("lat\\\\v24s-1.txt")')
cambia('call Reg("inicio v24r-prueba")', 'call Reg("inicio v24s-prueba")')
cambia('" tiers0=" + I2S', '" cartasT1=" + I2S(Her_CartasT1) + " tiers0=" + I2S')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24s-prueba: registro lat\\v24s-1.txt')
