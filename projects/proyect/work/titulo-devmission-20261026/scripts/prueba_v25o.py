#!/usr/bin/env python3
"""Sólo prueba, v25o-prueba (26/11/2026): sobre el j de v25o.py aplicado a v25n-prueba.

Registro en CustomMapData/lat/v25o-1.txt (antes v25n-1.txt); conserva los de v25n y añade la salida cuando todos cogieron sus mejoras.
Uso: prueba_v25o.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25n-1.txt")', 'call PreloadGenEnd("lat\\\\v25o-1.txt")')
cambia('call Reg("inicio v25n-prueba")', 'call Reg("inicio v25o-prueba")')
cambia('''    if Ref_Todos() then
        call Ref_Cortar()''', '''    call Reg("refuerzo ESC j" + I2S(p) + " todos " + Reg_B(Ref_Todos()) + " quedan " + I2S(Ref_Resta) + " s")
    if Ref_Todos() then
        call Ref_Cortar()''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25o-prueba: registro lat\\v25o-1.txt')
