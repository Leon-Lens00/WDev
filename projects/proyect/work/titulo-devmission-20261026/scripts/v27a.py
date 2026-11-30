#!/usr/bin/env python3
"""v27a (28/11/2026), sobre v26z: el disparador de AbilitySilence sólo existe mientras oculta botones.

AbilitySilence (leandrotp) oculta Mover/Patrullar/Mantener de las unidades de control, dos veces por jugador al
empezar (Silence_HideMove). Su disparador, creado en AbilitySilence_Prepare, escuchaba las órdenes sin objetivo de todas
las unidades del mapa durante toda la partida, aunque sólo actúa con la orden 852479 del ocultado. Medición v26z: los
datos de evento de orden 'uoed' seguían creciendo +223/min.
Cambio: Prepare sólo crea el dummy; SetUnitAbilitySilenced crea un disparador para el dueño de la unidad, hace el
ocultado (la orden llega dentro de la misma llamada: la biblioteca ya depende de eso con AbilitySilence_Id/Flag) y lo
destruye al terminar. Leon (28/11): "eso solo se ejecuta una vez al inicio y no tiene por que seguir en el resto".
Uso: v27a.py ENTRADA_V26Z.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''function AbilitySilence_Prepare takes nothing returns nothing
    local trigger t
    if AbilitySilence_Dummy == null then
        set t = CreateTrigger()
        call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
        call TriggerAddCondition(t, Condition(function AbilitySilence_OnSilence))
        set AbilitySilence_Dummy = CreateUnit(Player(15), 'uloc', 0., 0., 0.)''', '''// v27a: sólo el dummy; el disparador lo crea y destruye cada SetUnitAbilitySilenced.
function AbilitySilence_Prepare takes nothing returns nothing
    if AbilitySilence_Dummy == null then
        set AbilitySilence_Dummy = CreateUnit(Player(15), 'uloc', 0., 0., 0.)''')
cambia('''        call UnitAddAbility(AbilitySilence_Dummy, 'AS00')
        set t = null
    endif
endfunction''', '''        call UnitAddAbility(AbilitySilence_Dummy, 'AS00')
    endif
endfunction''')
cambia('''function SetUnitAbilitySilenced takes unit u, integer i, boolean silence returns nothing
    local boolean inventory = UnitAddAbility(u, 'AInv')
    local boolean hidden = IsUnitHidden(u)
    call AbilitySilence_Prepare()
''', '''function SetUnitAbilitySilenced takes unit u, integer i, boolean silence returns nothing
    local boolean inventory = UnitAddAbility(u, 'AInv')
    local boolean hidden = IsUnitHidden(u)
    // v27a: escucha sólo al dueño de u y sólo durante esta llamada.
    local trigger t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, GetOwningPlayer(u), EVENT_PLAYER_UNIT_ISSUED_ORDER, null)
    call TriggerAddCondition(t, Condition(function AbilitySilence_OnSilence))
    call AbilitySilence_Prepare()
''')
cambia('''    if inventory then
        call UnitRemoveAbility(u, 'AInv')
    endif
endfunction

// Hides Move, Patrol and Hold''', '''    if inventory then
        call UnitRemoveAbility(u, 'AInv')
    endif
    call DestroyTrigger(t)
    set t = null
endfunction

// Hides Move, Patrol and Hold''')
assert src.count('function AbilitySilence_OnSilence takes') == 1 and 'TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)' not in src

var = ''
mm = re.search(r'call Reg\("inicio v26z-([a-z-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v26z-%s")' % var, 'call Reg("inicio v27a-%s")' % var)
for a, b in (('call PreloadGenEnd("lat\\\\v26z-1.txt")', 'call PreloadGenEnd("lat\\\\v27a-1.txt")'),
             ('"lat\\\\v26z-lan-j"', '"lat\\\\v27a-lan-j"'),
             ('"lat\\\\v26z-registro-j"', '"lat\\\\v27a-registro-j"')):
    assert src.count(a) <= 1, a
    src = src.replace(a, b)
assert 'v26z' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v26z'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27a: AbilitySilence sin disparador permanente', var and '(registro %s)' % var)
