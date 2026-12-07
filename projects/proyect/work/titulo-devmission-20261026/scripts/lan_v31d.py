#!/usr/bin/env python3
"""v31d-lan: la salida de lan_v30h…v31c con el registro renombrado (CustomMapData/lat/v31d-lan-j<id>.txt) y una traza
de sincronía cada segundo desde que se monta el diálogo de llegada (últimos 600 s en -registro):
  t | jugadores n posiciones vida | piezas (neutral extra) n posiciones | resto n posiciones vida | asa azar
Comparando los archivos de los clientes, la primera línea distinta dice qué se desincroniza y cuándo.
Consume un GetRandomInt por segundo (igual en todos los clientes).
Uso: lan_v31d.py V31D_CON_LAN_V31C.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
assert 'v31d:' in src and 'v31d-lan' not in src and src.count('v31c-lan') == 3
src = src.replace('v31c-lan', 'v31d-lan')


def una(viejo, nuevo):
    global src
    assert src.count(viejo) == 1, viejo[:80]
    src = src.replace(viejo, nuevo)


una('string Ent_Log= ""\n', '''string Ent_Log= ""
// v31d-lan: traza de sincronía.
string array SyncT_L
integer SyncT_N= 0
integer array SyncT_K
integer array SyncT_P
integer array SyncT_V
''')

una('function Lan_Reg takes nothing returns nothing\n', '''// v31d-lan: suma por clase de dueño (0 jugadores, 1 piezas de neutral extra, 2 resto).
function SyncT_Uno takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer o = GetPlayerId(GetOwningPlayer(u))
    local integer k = 2
    if o < 8 then
        set k = 0
    elseif o == bj_PLAYER_NEUTRAL_EXTRA then
        set k = 1
    endif
    set SyncT_K[k] = SyncT_K[k] + 1
    set SyncT_P[k] = ModuloInteger(SyncT_P[k] + ModuloInteger(R2I(GetUnitX(u)) + 3 * R2I(GetUnitY(u)) + 7 * R2I(GetUnitFlyHeight(u)), 1000000) + 2000000, 1000000)
    set SyncT_V[k] = ModuloInteger(SyncT_V[k] + R2I(GetWidgetLife(u)) + 5 * R2I(GetUnitState(u, UNIT_STATE_MANA)), 1000000)
    set u = null
endfunction

function SyncT_Tic takes nothing returns nothing
    local group g = CreateGroup()
    local location l = Location(0., 0.)
    local integer h = GetHandleId(l)
    local integer k = 0
    call RemoveLocation(l)
    loop
        exitwhen k > 2
        set SyncT_K[k] = 0
        set SyncT_P[k] = 0
        set SyncT_V[k] = 0
        set k = k + 1
    endloop
    call GroupEnumUnitsInRect(g, GetWorldBounds(), null)
    call ForGroup(g, function SyncT_Uno)
    call DestroyGroup(g)
    set SyncT_L[ModuloInteger(SyncT_N, 600)] = "sync " + I2S(SyncT_N) + " | " + I2S(SyncT_K[0]) + " " + I2S(SyncT_P[0]) + " " + I2S(SyncT_V[0]) + " | " + I2S(SyncT_K[1]) + " " + I2S(SyncT_P[1]) + " | " + I2S(SyncT_K[2]) + " " + I2S(SyncT_P[2]) + " " + I2S(SyncT_V[2]) + " | " + I2S(h) + " " + I2S(GetRandomInt(0, 9999))
    set SyncT_N = SyncT_N + 1
    set g = null
    set l = null
endfunction

function Lan_Reg takes nothing returns nothing
''')

una('    call Preload("entrada" + Ent_Log)\n', '''    call Preload("entrada" + Ent_Log)
    set i = IMaxBJ(0, SyncT_N - 600)
    loop
        exitwhen i >= SyncT_N
        call Preload(SyncT_L[ModuloInteger(i, 600)])
        set i = i + 1
    endloop
''')

una('    set Ent_Log = Ent_Log + " montar"\n', '''    set Ent_Log = Ent_Log + " montar"
    // v31d-lan: traza de sincronía cada segundo.
    call TimerStart(CreateTimer(), 1., true, function SyncT_Tic)
''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31d-lan listo')
