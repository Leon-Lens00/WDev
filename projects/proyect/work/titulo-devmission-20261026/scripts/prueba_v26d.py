#!/usr/bin/env python3
"""Sólo prueba, v26d-prueba (27/11/2026): el j de v26d.py aplicado a v26c-prueba.

Registro en CustomMapData/lat/v26d-1.txt (antes v26c-1.txt). Al empezar la partida escribe, por cada tile original
puesto con SetTerrainType, cuántos vértices se pidieron y cuántos no devolvieron ese tile con GetTerrainType.
Uso: prueba_v26d.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v26c-1.txt")', 'call PreloadGenEnd("lat\\\\v26d-1.txt")')
cambia('call Reg("inicio v26c-prueba")', 'call Reg("inicio v26d-prueba")')
i = src.index('function Reg_B takes boolean b returns string\n')
i = src.index('endfunction\n', i) + len('endfunction\n')
src = src[:i] + '''
// v26d-prueba: resultado de los tiles originales (SetTerrainType seguido de GetTerrainType).
function Til_Registro takes nothing returns nothing
    local integer k = 0
    loop
        exitwhen k >= Til_N
        call Reg("tile " + I2S(k) + " id=" + I2S(Til_Tipo[k]) + " pedidos=" + I2S(Til_Pedidos[k]) + " malos=" + I2S(Til_Malos[k]))
        set k = k + 1
    endloop
endfunction
''' + src[i:]
cambia('''    call Reg("partida esc=''', '''    call Til_Registro()
    call Reg("partida esc=''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v26d-prueba: registro lat\\v26d-1.txt con el resultado de los tiles')
