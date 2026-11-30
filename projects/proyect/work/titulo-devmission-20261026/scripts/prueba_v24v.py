#!/usr/bin/env python3
"""Sólo prueba, v24v-prueba (26/11/2026): sobre el j de v24v.py aplicado a v24u-prueba.

Registro en CustomMapData/lat/v24v-1.txt (antes v24u-1.txt): "fase" al entrar cada fase tras la bolsa (tipos,
unidades), "mitad" cuando su jefe queda libre y "luzJefe" con cada paso de luz del jefe (y el menor del jugador).
Uso: prueba_v24v.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v24u-1.txt")', 'call PreloadGenEnd("lat\\\\v24v-1.txt")')
cambia('call Reg("inicio v24u-prueba")', 'call Reg("inicio v24v-prueba")')
cambia('''    set DevWave_Total = DevWave_Total + Fase_Total
endfunction''', '''    set DevWave_Total = DevWave_Total + Fase_Total
    call Reg("fase tipos=" + I2S(m) + " unidades=" + I2S(Fase_Total) + " pend=" + I2S(Jefe_Pend))
endfunction''')
cambia('''            if Fase_Muertos * 2 > Fase_Total then
                set Jefe_Libre=true''', '''            if Fase_Muertos * 2 > Fase_Total then
                if not Jefe_Libre then
                    call Reg("mitad muertos=" + I2S(Fase_Muertos) + " de " + I2S(Fase_Total))
                endif
                set Jefe_Libre=true''')
cambia('''        set Luz_JefeN = n
''', '''        set Luz_JefeN = n
        call Reg("luzJefe n=" + I2S(n) + " jugador=" + I2S(m))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24v-prueba: registro lat\\v24v-1.txt')
