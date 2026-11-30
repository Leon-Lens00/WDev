#!/usr/bin/env python3
"""Sólo prueba, v24w-prueba (26/11/2026): sobre el j de v24w.py aplicado a v24v-prueba.

Registro en CustomMapData/lat/v24w-1.txt (antes v24v-1.txt); conserva "fase", "mitad" y "luzJefe" de v24v y añade
"piezaLuz" al crear la pieza de la luz del jefe.
Uso: prueba_v24w.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24v-1.txt")', 'call PreloadGenEnd("lat\\\\v24w-1.txt")')
cambia('call Reg("inicio v24v-prueba")', 'call Reg("inicio v24w-prueba")')
cambia('''                call SetUnitFlyHeight(Luz_JefeU, 0., 0.)
''', '''                call SetUnitFlyHeight(Luz_JefeU, 0., 0.)
                call Reg("piezaLuz tipo=" + I2S(GetUnitTypeId(Luz_JefeU)) + " jefe=" + I2S(GetUnitTypeId(DevJefe)))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24w-prueba: registro lat\\v24w-1.txt')
