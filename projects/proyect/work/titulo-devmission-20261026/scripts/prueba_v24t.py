#!/usr/bin/env python3
"""Sólo prueba, v24t-prueba (26/11/2026): sobre el j de v24t.py aplicado a v24s-prueba.

Registro en CustomMapData/lat/v24t-1.txt (antes v24s-1.txt). Al salir un jefe liberado por la bolsa del anterior,
línea "jefe tras bolsa" con lo que quedaba por matar y los vivos en el mapa (antes tenía que bajar a sólo jefes).
Uso: prueba_v24t.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24s-1.txt")', 'call PreloadGenEnd("lat\\\\v24t-1.txt")')
cambia('call Reg("inicio v24s-prueba")', 'call Reg("inicio v24t-prueba")')
cambia('''    set DevJefe=GetWaveEventUnit()
    set Jefe_Libre = false''', '''    set DevJefe=GetWaveEventUnit()
    if Jefe_Libre then
        call Reg("jefe tras bolsa pend=" + I2S(Jefe_Pend) + " porMatar=" + I2S(s__Wave_toKillRemaining[Ronda_Wave]) + " enMapa=" + I2S(s__Wave_activeOnMap[Ronda_Wave]))
    endif
    set Jefe_Libre = false''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24t-prueba: registro lat\\v24t-1.txt')
