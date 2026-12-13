#!/usr/bin/env python3
r"""v33s (07/12/2026), sobre v33r: la selección se veía negra. El mapa arranca con el filtro negro de Title_Black (main)
y Sel_Abrir no lo quitaba; ahora lo quita al abrir (con la hora a las 12 y la visión del escenario, como en v33r).
Al cerrar vuelve a poner el negro antes de Inicio_Entrar, como entraba v32z.
Uso: v33s.py ENTRADA_V33R.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Sel_Abrir' in src and 'v33s:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call SuspendTimeOfDay(true)
    set rc = Rect(''', '''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call SuspendTimeOfDay(true)
    // v33s: fuera el negro con el que arranca el mapa (Title_Black en main).
    call DisplayCineFilter(false)
    set rc = Rect(''')
cambia('''    call SuspendTimeOfDay(false)
    call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)''', '''    call SuspendTimeOfDay(false)
    // v33s: a la partida desde negro, como entraba v32z.
    call Title_Black(255, 255, 0)
    call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33s: selección sin negro')
