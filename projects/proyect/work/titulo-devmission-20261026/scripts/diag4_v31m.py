#!/usr/bin/env python3
"""diag4-v31m (05/12/2026), sobre v31m-diag3: el ciclo ya no apaga sistemas del script (diag3 no cambió la carga nueva)
sino que oculta por turnos lo que el motor dibuja y anima: 1 = piezas de interfaz y barras (unidades de
CAMERA_DUMMY_PLAYER), 2 = enemigos. 10 s oculto y 5 s visible, 3 vueltas (90 s). Las marcas inicio/fin escriben
cuántas piezas y enemigos hay.
Uso: diag4_v31m.py ENTRADA_DIAG3.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    group Diag_HG = CreateGroup()\n    group Diag_TG = CreateGroup()\n    integer Diag_Pz = 0\n    integer Diag_En = 0\n    integer Diag_Vis = 0\n', 1)
cambia('''function Diag_Marca takes string s returns nothing
    call PreloadGenClear()''', '''function Diag_Contar takes nothing returns nothing
    local unit u
    set Diag_Pz = 0
    set Diag_En = 0
    set Diag_Vis = 0
    call GroupEnumUnitsInRect(Diag_TG, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(Diag_TG)
        exitwhen u == null
        call GroupRemoveUnit(Diag_TG, u)
        if GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER then
            set Diag_Pz = Diag_Pz + 1
            if not IsUnitHidden(u) then
                set Diag_Vis = Diag_Vis + 1
            endif
        elseif UnitAlive(u) and IsUnitEnemy(u, Player(0)) then
            set Diag_En = Diag_En + 1
        endif
    endloop
endfunction
function Diag_Ocultar2 takes integer g returns nothing
    local unit u
    call GroupEnumUnitsInRect(Diag_TG, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(Diag_TG)
        exitwhen u == null
        call GroupRemoveUnit(Diag_TG, u)
        if not IsUnitHidden(u) then
            if (g == 1 and GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER) or (g == 2 and UnitAlive(u) and IsUnitEnemy(u, Player(0))) then
                call ShowUnit(u, false)
                call GroupAddUnit(Diag_HG, u)
            endif
        endif
    endloop
endfunction
function Diag_Mostrar2 takes nothing returns nothing
    local unit u
    loop
        set u = FirstOfGroup(Diag_HG)
        exitwhen u == null
        call GroupRemoveUnit(Diag_HG, u)
        if GetUnitTypeId(u) != 0 then
            call ShowUnit(u, true)
        endif
    endloop
endfunction
function Diag_Marca takes string s returns nothing
    call Diag_Contar()
    set s = s + " piezas " + I2S(Diag_Pz) + " visibles " + I2S(Diag_Vis) + " enemigos " + I2S(Diag_En)
    call PreloadGenClear()''')
cambia('        if Diag_K > 10 then\n', '        if Diag_K > 6 then\n')
cambia('        set Diag_Off = ModuloInteger(Diag_K - 1, 5) + 1\n', '        set Diag_Off = 0\n        call Diag_Ocultar2(ModuloInteger(Diag_K - 1, 2) + 1)\n')
cambia('    elseif Diag_S == 11 then\n        set Diag_Off = 0\n', '    elseif Diag_S == 11 then\n        call Diag_Mostrar2()\n')
src = re.sub(r'    set Diag_Nom\[(\d+)\] = "[^"]*"\n', lambda m: '    set Diag_Nom[%s] = "%s"\n' % (m.group(1), 'piezas y barras' if int(m.group(1)) % 2 else 'enemigos'), src)
cambia('"/10: "', '"/6: "')
cambia('" apagado|r"', '" ocultos|r"')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag4: ciclo de ocultar piezas / enemigos')
