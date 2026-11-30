#!/usr/bin/env python3
"""Sólo prueba, v25c-prueba (26/11/2026): sobre el j de v25c.py aplicado a v25b-prueba.

Registro en CustomMapData/lat/v25c-1.txt (antes v25b-1.txt); conserva "fase", "mitad", "luzJefe", "piezaLuz" y
"llamada"; conserva "desdeJefe"; añade "tope" por fase con cupos de los jugadores 0 y 1.
Uso: prueba_v25c.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25b-1.txt")', 'call PreloadGenEnd("lat\\\\v25c-1.txt")')
cambia('call Reg("inicio v25b-prueba")', 'call Reg("inicio v25c-prueba")')
cambia('''        set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(3.375 * ( 4 + 2 * m ) + 0.5) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
''', '''        set DevWave_Limite=IMinBJ(R2I(( 8. + 0.5 * R2I(3.375 * ( 4 + 2 * m ) + 0.5) ) * ( 1. + 0.25 * ( DevWave_Jug - 1 ) ) + 0.5), 90)
        call Reg("tope fase=" + I2S(m) + " tope=" + I2S(DevWave_Limite) + " tanda=" + I2S(t) + " rep0=" + I2S(DevWave_RepN[0]) + " rep1=" + I2S(DevWave_RepN[1]) + " cerca=" + I2S(DevWave_Cerca))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25c-prueba: registro lat\\v25c-1.txt')
