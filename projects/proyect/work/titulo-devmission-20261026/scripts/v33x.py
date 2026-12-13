#!/usr/bin/env python3
r"""v33x (07/12/2026), sobre v33w (Leon): el Fénix del escenario se veía hundido (su modelo es de volador sobre una
unidad de tierra): en la selección sube a 130 con Amrf. La hora de la selección pasa de 12 a 19 (7 pm).
Uso: v33x.py ENTRADA_V33W.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Sel_RetH' in src and 'v33x:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    call SetUnitAnimation(Sel_Heroe[p], "stand")
    // Leon: la linterna al mínimo.''', '''    call SetUnitAnimation(Sel_Heroe[p], "stand")
    // v33x: el Fénix (modelo de volador) en el aire.
    if k == 3 then
        call UnitAddAbility(Sel_Heroe[p], 'Amrf')
        call UnitRemoveAbility(Sel_Heroe[p], 'Amrf')
        call SetUnitFlyHeight(Sel_Heroe[p], 130., 0.)
    endif
    // Leon: la linterna al mínimo.''')
cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call SuspendTimeOfDay(true)
    // v33s:''', '''    // v33x: las 7 pm (antes mediodía).
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
    call SuspendTimeOfDay(true)
    // v33s:''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33x: Fénix en el aire y 7 pm')
