#!/usr/bin/env python3
"""Sólo prueba, v25b-prueba (26/11/2026): sobre el j de v25b.py aplicado a v25a-prueba.

Registro en CustomMapData/lat/v25b-1.txt (antes v25a-1.txt); conserva "fase", "mitad", "luzJefe", "piezaLuz" y
"llamada"; añade "desdeJefe" con la posición de cada unidad de llamada que sale del jefe.
Uso: prueba_v25b.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25a-1.txt")', 'call PreloadGenEnd("lat\\\\v25b-1.txt")')
cambia('call Reg("inicio v25a-prueba")', 'call Reg("inicio v25b-prueba")')
cambia('''            if DevWave_DesdeJefe then
                set s__Wave_spawnX[this]=GetUnitX(DevJefe)
                set s__Wave_spawnY[this]=GetUnitY(DevJefe)
''', '''            if DevWave_DesdeJefe then
                set s__Wave_spawnX[this]=GetUnitX(DevJefe)
                set s__Wave_spawnY[this]=GetUnitY(DevJefe)
                call Reg("desdeJefe grupo=" + I2S(s__WaveSlot_slotGroupId[s]) + " x=" + I2S(R2I(GetUnitX(DevJefe))) + " y=" + I2S(R2I(GetUnitY(DevJefe))))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25b-prueba: registro lat\\v25b-1.txt')
