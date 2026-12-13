#!/usr/bin/env python3
r"""v34d (07/12/2026), sobre v34c (Leon: «ahora sí está bien»): hora 12 en la selección y en el menú (v33x puso las 7
pm). El portal no deja rastro al subir: sus partículas van en el espacio del modelo (SelPortal.mdx de portal_v34d.py) y
durante el vuelo se cambia por 'usG1' (SelPortalQ.mdx, sin las cintas de los rayos, que en WC3 siempre dejan estela);
al aparecer el menú vuelve 'usG0' (Men_Portal).
Uso: v34d.py ENTRADA_V34C.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34c:' in src and 'v34d:' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    // v33x: las 7 pm (antes mediodía).
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
''', '''    // v33x: las 7 pm (antes mediodía). v34d: mediodía otra vez (Leon).
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
''')
cambia('''    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 19.)
''', '''    // v34d: mediodía, como la selección.
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
''')
cambia('''function Men_Mostrar takes nothing returns nothing
''', '''// v34d: cambia el portal por el modelo id (misma posición, altura y escala s), en stand.
function Men_Portal takes integer id, real s returns nothing
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, GetUnitX(Sel_Portal), GetUnitY(Sel_Portal), 270.)
    call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(u, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
    call SetUnitFlyHeight(u, GetUnitFlyHeight(Sel_Portal), 0.)
    call Esc_Pon(u, s, s, s)
    call SetUnitAnimation(u, "stand")
    call RemoveUnit(Sel_Portal)
    set Sel_Portal = u
    set u = null
endfunction

function Men_Mostrar takes nothing returns nothing
''')
cambia('''    set Sel_EZ = Sel_GZ + 1117.
    set Men_Host = Men_Anfitrion()
''', '''    set Sel_EZ = Sel_GZ + 1117.
    // v34d: tras el vuelo, el portal con sus rayos otra vez.
    if GetUnitTypeId(Sel_Portal) == 'usG1' then
        call Men_Portal('usG0', 1.7)
    endif
    set Men_Host = Men_Anfitrion()
''')
cambia('''        if Men_T <= 0 then
            return
        endif
        set f = Men_T / 70.
''', '''        if Men_T <= 0 then
            return
        endif
        // v34d: para el vuelo, el portal sin cintas (sus rayos dejaban estela al subir).
        if Men_T == 1 then
            call Men_Portal('usG1', 1.45)
        endif
        set f = Men_T / 70.
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v34d: hora 12 y portal sin rastro al subir')
