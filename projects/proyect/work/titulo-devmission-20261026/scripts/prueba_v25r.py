#!/usr/bin/env python3
"""Sólo prueba, v25r-prueba (26/11/2026): sobre el j de v25r.py aplicado a v25q-prueba.

Registro en CustomMapData/lat/v25r-1.txt (antes v25q-1.txt). Mientras VP no tiene escenario (faltan los puntos de
Leon), los tres escenarios jugables traen los demonios (raza 7) para probar sus 10 tandas.
Uso: prueba_v25r.py ENTRADA.j SALIDA.j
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


cambia('call PreloadGenEnd("lat\\\\v25q-1.txt")', 'call PreloadGenEnd("lat\\\\v25r-1.txt")')
cambia('call Reg("inicio v25q-prueba")', 'call Reg("inicio v25r-prueba")')
cambia('''function Raza_DeEsc takes integer e returns integer
    if e == 0 then
        return 5
    elseif e == 1 then
        return 6
    endif
    return 0
endfunction
''', '''function Raza_DeEsc takes integer e returns integer
    // v25r-prueba: demonios en todos los escenarios.
    return 7
endfunction
''')
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v25r-prueba: registro lat\\v25r-1.txt; demonios en todos los escenarios')
