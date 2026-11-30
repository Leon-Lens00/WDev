#!/usr/bin/env python3
"""Sólo prueba, v25m-prueba (26/11/2026): sobre el j de v25m.py aplicado a v25l-prueba.

Registro en CustomMapData/lat/v25m-1.txt (antes v25l-1.txt); conserva todos los de v25l y añade el Refuerzo de
mejoras (comienzo, mejoras dadas, fin) y la munición/cajas al morir el jefe.
Uso: prueba_v25m.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('call PreloadGenEnd("lat\\\\v25l-1.txt")', 'call PreloadGenEnd("lat\\\\v25m-1.txt")')
cambia('call Reg("inicio v25l-prueba")', 'call Reg("inicio v25m-prueba")')
cambia('''        // v25m: cajas verdes otra vez.
        call Recarga_Ronda()
''', '''        // v25m: cajas verdes otra vez.
        call Recarga_Ronda()
        call Reg("jefe muere: municion llena y cajas verdes zonas=" + I2S(Esc_RecN[Esc_Elegido]))
''')
cambia('''    set Premio_Ver[p] = Premio_Ver[p] + 1
    set Premio_On[p] = true
endfunction

// v25m: ESC''', '''    set Premio_Ver[p] = Premio_Ver[p] + 1
    set Premio_On[p] = true
    call Reg("refuerzo j" + I2S(p) + ": " + I2S(Premio_X[p * 4]) + " " + I2S(Premio_X[p * 4 + 1]) + " " + I2S(Premio_X[p * 4 + 2]) + " " + I2S(Premio_X[p * 4 + 3]) + " quedan " + I2S(Ref_Resta) + " s")
endfunction

// v25m: ESC''')
cambia('''    if Ref_Resta <= 0 then
        call Ref_Cortar()''', '''    if Ref_Resta <= 0 then
        call Reg("refuerzo fin golem sube=" + Reg_B(not Ronda_Descanso))
        call Ref_Cortar()''')
cambia('''    call Ref_Textos()
    call DevTienda_Bajar()''', '''    call Ref_Textos()
    call Reg("refuerzo empieza golem estado=" + I2S(DevTienda_Estado) + " x=" + I2S(R2I(GetUnitX(Shop_Golem))) + " y=" + I2S(R2I(GetUnitY(Shop_Golem))))
    call DevTienda_Bajar()''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25m-prueba: registro lat\\v25m-1.txt')
