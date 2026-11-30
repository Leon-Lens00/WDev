#!/usr/bin/env python3
"""v27a-auto4 (28/11/2026), sobre v27a-jugadores-registro: prueba de memoria con 4 en LAN.

Leon: "haz que lancen sus habilidades automaticamente a su frente siempre que puedan, yo controlare al mio".
Cada 0,3 s, los jugadores 2 a 8 (Player(1)..Player(7)) con héroe vivo y en partida mandan a su unidad de control una
de las seis órdenes de técnica (blizzard, flamestrike, impale, banish, polymorph, sleep: Channel ATb*/ACb* de Tauren
y Cairne) sobre un punto a 400 delante del héroe; van rotando y, si está en enfriamiento o no la tiene, no hace nada.
Player(0) (rojo, Leon) no se toca. Código común en todos los clientes (sin GetLocalPlayer). Registros como en
v27a-jugadores-registro (lat\\v27a-registro-j<id>.txt).
Uso: auto4_v27a.py ENTRADA_V27A_JUGADORES_REGISTRO.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'call Reg("inicio v27a-jugadores-registro")' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('trigger RapP_T = null\n', 'trigger RapP_T = null\n// auto4: orden de técnica que toca.\ninteger Auto_I = 0\n')
cambia('function Don_Init takes nothing returns nothing\n', '''// auto4: los jugadores 2-8 lanzan sus técnicas a 400 delante del héroe, una orden por vuelta (Leon controla el rojo).
function Auto_Tick takes nothing returns nothing
    local integer p = 1
    local real a
    local string o = "blizzard"
    set Auto_I = ModuloInteger(Auto_I + 1, 6)
    if Auto_I == 1 then
        set o = "flamestrike"
    elseif Auto_I == 2 then
        set o = "impale"
    elseif Auto_I == 3 then
        set o = "banish"
    elseif Auto_I == 4 then
        set o = "polymorph"
    elseif Auto_I == 5 then
        set o = "sleep"
    endif
    loop
        exitwhen p > 7
        if Game_Ctrl[p] != null and Game_Hero[p] != null and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            if UnitAlive(Game_Hero[p]) then
                set a = GetUnitFacing(Game_Hero[p]) * bj_DEGTORAD
                call IssuePointOrder(Game_Ctrl[p], o, GetUnitX(Game_Hero[p]) + 400. * Cos(a), GetUnitY(Game_Hero[p]) + 400. * Sin(a))
            endif
        endif
        set p = p + 1
    endloop
endfunction

function Don_Init takes nothing returns nothing
''')
cambia("    call RegisterSpellEffectEvent('ACb6', function Cop_Marca)\n",
       "    call RegisterSpellEffectEvent('ACb6', function Cop_Marca)\n"
       "    // auto4: técnicas automáticas de los jugadores 2-8.\n"
       "    call TimerStart(CreateTimer(), 0.3, true, function Auto_Tick)\n")
cambia('call Reg("inicio v27a-jugadores-registro")', 'call Reg("inicio v27a-auto4")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27a-auto4: técnicas automáticas en los jugadores 2-8')
