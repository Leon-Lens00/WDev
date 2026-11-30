#!/usr/bin/env python3
"""Sólo prueba, v25n-prueba (26/11/2026): sobre el j de v25n.py aplicado a v25m-prueba.

Registro en CustomMapData/lat/v25n-1.txt (antes v25m-1.txt); conserva todos los de v25m y añade el castigo sin luz
(entra/sale con la vida), el segundo tema de la oleada y los cuadros de cada pantalla de mejoras.
Uso: prueba_v25n.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25m-1.txt")', 'call PreloadGenEnd("lat\\\\v25n-1.txt")')
cambia('call Reg("inicio v25m-prueba")', 'call Reg("inicio v25n-prueba")')
cambia('''            // v25n: cambio de castigo.
''', '''            call Reg("castigo luz j" + I2S(p) + " " + Reg_B(cast) + " vida " + I2S(R2I(GetWidgetLife(Game_Hero[p]))))
''')
cambia('''        set Rush_TemaB = true
        call Ronda_TemaParar()
        call Ronda_TemaEmpezar()
''', '''        set Rush_TemaB = true
        call Ronda_TemaParar()
        call Ronda_TemaEmpezar()
        call Reg("tema 2 de la oleada " + I2S(Ola_N) + " en la tanda " + I2S(m))
''')
cambia('''    set Title_CX = ox
endfunction

function Info_Titulo''', '''    set Title_CX = ox
    call Reg("info j" + I2S(p) + " pantalla " + I2S(Info_Paso[p]) + " cuadros " + I2S(n) + " columnas " + I2S(cols))
endfunction

function Info_Titulo''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25n-prueba: registro lat\\v25n-1.txt')
