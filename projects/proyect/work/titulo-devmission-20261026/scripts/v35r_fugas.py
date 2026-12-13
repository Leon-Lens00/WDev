#!/usr/bin/env python3
"""v35r-fugas (11/12/2026), sobre v35r: diagnóstico de fugas (Leon: la memoria sube y en multijugador hubo mucho lag).
Cada 60 s escribe en CustomMapData/fugas/v35r-fugas.txt una línea con el minuto, el escenario, el handle nuevo más alto
(sube si quedan objetos sin liberar), las unidades vivas de los 16 jugadores (incluidas las de Langosta) y los objetos
del mapa, y debajo los 10 tipos de unidad más numerosos. Si un tipo crece minuto a minuto, es lo que se acumula.
Uso: v35r_fugas.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35r:' in src and 'Fug_' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('boolean JefePres_T= false\n', '''boolean JefePres_T= false
hashtable Fug_HT= InitHashtable()
group Fug_G= CreateGroup()
integer Fug_NT= 0
integer array Fug_Id
integer array Fug_C
integer Fug_Items= 0
integer Fug_Min= 0
integer Fug_N= 0
string array Fug_L
''')
r('function main takes nothing returns nothing\n', '''// v35r-fugas: tipos de unidad contados en Fug_Tic.
function Fug_Tipo takes integer id returns nothing
    if not HaveSavedInteger(Fug_HT, 0, id) then
        if Fug_NT >= 600 then
            return
        endif
        set Fug_Id[Fug_NT] = id
        call SaveInteger(Fug_HT, 0, id, Fug_NT)
        set Fug_NT = Fug_NT + 1
    endif
    set Fug_C[LoadInteger(Fug_HT, 0, id)] = Fug_C[LoadInteger(Fug_HT, 0, id)] + 1
endfunction

function Fug_Item takes nothing returns nothing
    set Fug_Items = Fug_Items + 1
endfunction

function Fug_Linea takes string s returns nothing
    if Fug_N < 8000 then
        set Fug_L[Fug_N] = s
        set Fug_N = Fug_N + 1
    endif
endfunction

function Fug_Tic takes nothing returns nothing
    local location l = Location(0., 0.)
    local integer h = GetHandleId(l)
    local integer p = 0
    local integer i = 0
    local integer j = 0
    local integer b
    local integer tot = 0
    local unit u
    call RemoveLocation(l)
    set l = null
    loop
        exitwhen i >= Fug_NT
        set Fug_C[i] = 0
        set i = i + 1
    endloop
    loop
        exitwhen p > 15
        call GroupEnumUnitsOfPlayer(Fug_G, Player(p), null)
        loop
            set u = FirstOfGroup(Fug_G)
            exitwhen u == null
            call GroupRemoveUnit(Fug_G, u)
            call Fug_Tipo(GetUnitTypeId(u))
            set tot = tot + 1
        endloop
        set p = p + 1
    endloop
    set Fug_Items = 0
    call EnumItemsInRect(s__WorldBounds_world, null, function Fug_Item)
    set Fug_Min = Fug_Min + 1
    call Fug_Linea(I2S(Fug_Min) + " min | escenario " + I2S(Esc_Elegido) + " | handle " + I2S(h - 0x100000) + " | unidades " + I2S(tot) + " | objetos " + I2S(Fug_Items) + " | tipos " + I2S(Fug_NT))
    loop
        exitwhen j >= 10
        set b = -1
        set i = 0
        loop
            exitwhen i >= Fug_NT
            if Fug_C[i] > 0 and ( b < 0 or Fug_C[i] > Fug_C[b] ) then
                set b = i
            endif
            set i = i + 1
        endloop
        exitwhen b < 0
        call Fug_Linea("    " + I2S(Fug_C[b]) + "  " + I2S(Fug_Id[b]) + "  " + GetObjectName(Fug_Id[b]))
        set Fug_C[b] = 0
        set j = j + 1
    endloop
    call PreloadGenClear()
    call PreloadGenStart()
    set i = 0
    loop
        exitwhen i >= Fug_N
        call Preload(Fug_L[i])
        set i = i + 1
    endloop
    call PreloadGenEnd("fugas\\\\v35r-fugas.txt")
endfunction

function main takes nothing returns nothing
''')
r('''    set bj_mapInitialPlayableArea = Rect(-29184.0, -32000.0, 31232.0, 28928.0)
endfunction''', '''    set bj_mapInitialPlayableArea = Rect(-29184.0, -32000.0, 31232.0, 28928.0)
    // v35r-fugas: registro de unidades y handles cada 60 s.
    call TimerStart(CreateTimer(), 60., true, function Fug_Tic)
endfunction''')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35r-fugas: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
