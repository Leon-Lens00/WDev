#!/usr/bin/env python3
r"""v33v (07/12/2026), sobre v33u: el marco doble del retrato no se veía a 60 del ojo (seguramente delante del recorte
cercano; las piezas a 110 de v33r sí se veían). Pasa a 110, con material Transparent (seleccion_v33v.py), y el chat
«-selmarco N» lo vuelve a crear a N del ojo para ajustarlo en la prueba.
Uso: v33v.py ENTRADA_V33U.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'usM0' in src and 'Sel_MarcoD' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('    unit Sel_Marco = null\n', '    unit Sel_Marco = null\n    real Sel_MarcoD = 110.\n')
cambia('''    // v33u: marco doble propio ('usM0') a 60, delante del retrato (a 140); su banda opaca tapa el corte de la pared.
    set Sel_Marco = Sel_Modelo('usM0', 60.)
''', '''    // v33v: marco doble propio ('usM0') a 110 (a 60 no se veía), delante del retrato (a 140).
    set Sel_Marco = Sel_Modelo('usM0', Sel_MarcoD)
''')
cambia('''function Sel_Texto takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    if Sel_On then
''', '''function Sel_Texto takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    // v33v: «-selmarco N»: el marco del retrato a N delante del ojo.
    if Sel_On and SubString(s, 0, 10) == "-selmarco " then
        set Sel_MarcoD = RMaxBJ(1., S2R(SubString(s, 10, StringLength(s))))
        call RemoveUnit(Sel_Marco)
        set Sel_Marco = Sel_Modelo('usM0', Sel_MarcoD)
        call DisplayTimedTextToPlayer(GetTriggerPlayer(), 0., 0., 5., "Marco a " + R2S(Sel_MarcoD))
        return
    endif
    if Sel_On then
''')
cambia('            call TriggerRegisterPlayerChatEvent(t, Player(p), "-seltexto ", false)\n',
       '            call TriggerRegisterPlayerChatEvent(t, Player(p), "-seltexto ", false)\n'
       '            call TriggerRegisterPlayerChatEvent(t, Player(p), "-selmarco ", false)\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33v: marco a 110 y -selmarco')
