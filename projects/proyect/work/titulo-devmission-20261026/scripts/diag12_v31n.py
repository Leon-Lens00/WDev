#!/usr/bin/env python3
"""diag12-v31n (05/12/2026), sobre un j automático (diag3 + v31n): censo cada 5 s de unidades vivas (sin piezas de
interfaz ni dummies Aloc), cuántas tienen habilidades Evo/élite, y el total de unidades del mapa. -registro lo escribe.
Opcional tercer argumento "sinmejoras": Evo y mutaciones apagadas (como diag5, pero con misiones).
Uso: diag12_v31n.py ENTRADA.j SALIDA.j [sinmejoras]
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
if len(sys.argv) > 3 and sys.argv[3] == 'sinmejoras':
    for f in ('Evo_Sortear', 'Mut_Activar', 'Rush_Mutaciones'):
        m = re.search(r'^function %s takes [^\n]* returns nothing\r?\n((?:\s*local [^\n]*\n)*)' % f, src, re.M)
        src = src[:m.end()] + '    return\n' + src[m.end():]
cambia('        if Auto_W2 == 80 then\n', '        if Auto_W2 == -1 then\n')
src = src.replace('globals\n', 'globals\n    string array Cs_L\n    integer Cs_N = 0\n    integer Cs_Viv = 0\n    integer Cs_Tot = 0\n    integer Cs_Aloc = 0\n    integer Cs_Hab = 0\n    integer Cs_Eli = 0\n    timer Cs_T = CreateTimer()\n', 1)
fun = '''function Cs_Uno takes nothing returns nothing
    local unit u = GetEnumUnit()
    set Cs_Tot = Cs_Tot + 1
    if GetUnitAbilityLevel(u, 'Aloc') > 0 or GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER then
        set Cs_Aloc = Cs_Aloc + 1
    elseif UnitAlive(u) then
        set Cs_Viv = Cs_Viv + 1
        if GetUnitAbilityLevel(u, 'ANth') > 0 or GetUnitAbilityLevel(u, 'AIbx') > 0 or GetUnitAbilityLevel(u, 'ACce') > 0 or GetUnitAbilityLevel(u, 'AIcs') > 0 then
            set Cs_Hab = Cs_Hab + 1
        endif
        if GetUnitAbilityLevel(u, 'SpM0') > 0 then
            set Cs_Eli = Cs_Eli + 1
        endif
    endif
    set u = null
endfunction
function Cs_Tic takes nothing returns nothing
    local group g = CreateGroup()
    set Cs_Viv = 0
    set Cs_Tot = 0
    set Cs_Aloc = 0
    set Cs_Hab = 0
    set Cs_Eli = 0
    call GroupEnumUnitsInRect(g, GetWorldBounds(), null)
    call ForGroup(g, function Cs_Uno)
    call DestroyGroup(g)
    set g = null
    if Cs_N < 400 then
        set Cs_L[Cs_N] = "censo t " + I2S(R2I(TimerGetElapsed(Diag_T))) + " ola " + I2S(Mis_Ola) + " vivas " + I2S(Cs_Viv) + " habEvo " + I2S(Cs_Hab) + " elites " + I2S(Cs_Eli) + " enum " + I2S(Cs_Tot) + " aloc " + I2S(Cs_Aloc)
        set Cs_N = Cs_N + 1
    endif
endfunction
function Cs_Volcar takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= Cs_N
        call Preload(Cs_L[i])
        set i = i + 1
    endloop
endfunction
'''
cambia('function Lan_Reg takes nothing returns nothing\n', fun + 'function Lan_Reg takes nothing returns nothing\n')
cambia('    call Preload("v31m-diag j" + I2S(me)', '    call ExecuteFunc("Cs_Volcar")\n    call Preload("v31m-diag j" + I2S(me)')
m = re.search(r'\n    call TimerStart\(Diag_T[^\n]*\n', src)
src = src[:m.end()] + '    call TimerStart(Cs_T, 5., true, function Cs_Tic)\n' + src[m.end():]
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag12', sys.argv[3] if len(sys.argv) > 3 else 'todo')
