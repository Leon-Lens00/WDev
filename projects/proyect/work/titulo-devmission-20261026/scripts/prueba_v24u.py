#!/usr/bin/env python3
"""Sólo prueba, v24u-prueba (26/11/2026): sobre el j de v24u.py aplicado a v24t-prueba.

Registro en CustomMapData/lat/v24u-1.txt (antes v24t-1.txt). Al empezar la oleada, "fases" con k0 y las unidades
iniciales; con cada jefe, "entrada" con sus tipos, el total de la oleada y lo que queda por matar.
Uso: prueba_v24u.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24t-1.txt")', 'call PreloadGenEnd("lat\\\\v24u-1.txt")')
cambia('call Reg("inicio v24t-prueba")', 'call Reg("inicio v24u-prueba")')
cambia('''        set DevWave_Total = DevWave_Total + DevWave_Entrada(Ronda_Wave, DevWave_NTipos)
''', '''        set DevWave_Total = DevWave_Total + DevWave_Entrada(Ronda_Wave, DevWave_NTipos)
        call Reg("entrada tipos=" + I2S(DevWave_NTipos) + " total=" + I2S(DevWave_Total) + " porMatar=" + I2S(s__Wave_toKillRemaining[Ronda_Wave]))
''')
cambia('''        set DevWave_Total=DevWave_Entrada(w , k0)
''', '''        set DevWave_Total=DevWave_Entrada(w , k0)
        call Reg("fases n=" + I2S(n) + " k0=" + I2S(k0) + " unidades=" + I2S(DevWave_Total))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24u-prueba: registro lat\\v24u-1.txt')
