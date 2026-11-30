#!/usr/bin/env python3
"""Sólo prueba, v24z-prueba (26/11/2026): sobre el j de v24z.py aplicado a v24y-prueba.

Registro en CustomMapData/lat/v24z-1.txt (antes v24y-1.txt); conserva "fase", "mitad", "luzJefe" y "piezaLuz";
añade "llamada" con las unidades de cada llamada del jefe.
Uso: prueba_v24z.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24y-1.txt")', 'call PreloadGenEnd("lat\\\\v24z-1.txt")')
cambia('call Reg("inicio v24y-prueba")', 'call Reg("inicio v24z-prueba")')
cambia('''    call DevWave_Sorteo(DevWave_NTipos , R2I(20.25 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))
''', '''    call DevWave_Sorteo(DevWave_NTipos , R2I(20.25 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5))
    call Reg("llamada n=" + I2S(DevJefe_Llamadas) + " unidades=" + I2S(R2I(20.25 * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5)) + " tipos=" + I2S(DevWave_NTipos) + " nuevo=" + I2S(DevWave_Sort[DevWave_NTipos - 1]))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24z-prueba: registro lat\\v24z-1.txt')
