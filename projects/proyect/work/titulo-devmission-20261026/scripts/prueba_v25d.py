#!/usr/bin/env python3
"""Sólo prueba, v25d-prueba (26/11/2026): sobre el j de v25d.py aplicado a v25c-prueba.

Registro en CustomMapData/lat/v25d-1.txt (antes v25c-1.txt); conserva "fase", "mitad", "luzJefe", "piezaLuz",
"llamada", "desdeJefe" y "tope" (con cupos de los jugadores 0 y 1, para la prueba LAN del reparto). Añade "premio"
(las 4 cartas y su descripción), "panel" (cuándo se ve y se oculta) y "lanza" (distancia de cada refuerzo lanzado).
Uso: prueba_v25d.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25c-1.txt")', 'call PreloadGenEnd("lat\\\\v25d-1.txt")')
cambia('call Reg("inicio v25c-prueba")', 'call Reg("inicio v25d-prueba")')
cambia('''            set Premio_On[p] = true
''', '''            set Premio_On[p] = true
            call Reg("premio jefe=" + I2S(Premio_JefeN) + " j=" + I2S(p) + " x=" + I2S(Premio_X[p * 4]) + "," + I2S(Premio_X[p * 4 + 1]) + "," + I2S(Premio_X[p * 4 + 2]) + "," + I2S(Premio_X[p * 4 + 3]) + " " + Premio_Nom[p * 4] + " / " + Premio_Nom[p * 4 + 1] + " / " + Premio_Nom[p * 4 + 2] + " / " + Premio_Nom[p * 4 + 3] + " lineas=" + I2S(Premio_Ln[p * 4]) + "," + I2S(Premio_Ln[p * 4 + 1]) + "," + I2S(Premio_Ln[p * 4 + 2]) + "," + I2S(Premio_Ln[p * 4 + 3]))
''')
cambia('''        set Premio_Vis[p] = shown
''', '''        set Premio_Vis[p] = shown
        call Reg("panel j=" + I2S(p) + " ve=" + I2S(IntegerTertiaryOp(shown, 1, 0)) + " t=" + R2SW(Premio_T[p], 1, 2) + " punt=" + R2SW(Punt_T, 1, 2))
''')
cambia('''        set Lanz_N=Lanz_N + 1
''', '''        set Lanz_N=Lanz_N + 1
        call Reg("lanza d=" + I2S(R2I(SquareRoot(( x - x0 ) * ( x - x0 ) + ( y - y0 ) * ( y - y0 )))) + " n=" + I2S(Lanz_N))
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25d-prueba: registro lat\\v25d-1.txt')
