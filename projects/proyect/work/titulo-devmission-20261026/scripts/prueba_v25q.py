#!/usr/bin/env python3
"""Sólo prueba, v25q-prueba (26/11/2026): sobre el j de v25q.py aplicado a v25p-prueba.

Registro en CustomMapData/lat/v25q-1.txt (antes v25p-1.txt); conserva los de v25p y añade cada descarga de rayos de Cairne y cada pisotón del tótem del Tauren.
Uso: prueba_v25q.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25p-1.txt")', 'call PreloadGenEnd("lat\\\\v25q-1.txt")')
cambia('call Reg("inicio v25p-prueba")', 'call Reg("inicio v25q-prueba")')
cambia('''            call Cop_Rayos(i, 3 + (IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 73])) - 1) / 2)''', '''            call Cop_Rayos(i, 3 + (IMinBJ(7, IMaxBJ(1, Tec_Niv[Cop_P[i] * 200 + 73])) - 1) / 2)
            call Reg("rayos j" + I2S(Cop_P[i]) + " tier " + I2S(Tec_Niv[Cop_P[i] * 200 + 73]) + " fac " + R2S(Cop_Fac) + " golpes " + I2S(Cop_Golpes[i]) + " total " + I2S(R2I(Cop_Total[i])))''')
cambia('''            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 120.))''', '''            call Cop_Sumar(i, Cop_Area(Cop_P[i], null, 0., Cop_X[i], Cop_Y[i], 300., 120.))
            call Reg("pisoton j" + I2S(Cop_P[i]) + " tier " + I2S(Tec_Niv[Cop_P[i] * 200 + 67]) + " k " + I2S(Cop_K[i]) + " fac " + R2S(Cop_Fac) + " golpes " + I2S(Cop_Golpes[i]) + " total " + I2S(R2I(Cop_Total[i])))''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25q-prueba: registro lat\\v25q-1.txt')
