#!/usr/bin/env python3
"""diag3-v31m (05/12/2026), sobre v31m-diag2: prueba automática para medir la wave 2.
Leon: "prepara la prueba en automatico, que empieze directo la wave 2, y el jugador sea inmortal y este solo
disparando a los cercanos ilimitadamente".
Cada 0,25 s (Auto_Tick, jugador rojo):
- portada: se registra; modos: Rush; selección: cierra la guía, elige Ivan (celda 2) y bloquea; reloj a 1 s;
- diálogos: los pasa (ConversationAdvance) cada 0,5 s;
- en partida: vida al máximo en cada paso (inmortal sin invulnerable, para que la IA lo siga atacando), dispara
  (carrionswarm del control) al enemigo vivo más cercano a menos de 1100; cargador infinito y sin calentar.
La wave 1 se juega sola; a los 20 s de empezar la wave 2 arranca solo el ciclo de diag2 (5 grupos, 2 vueltas, 150 s).
Uso: auto_diag3_v31m.py ENTRADA_DIAG2.j SALIDA.j
"""
import sys
src = open(sys.argv[1], encoding='latin-1').read()
def cambia(v, n):
    global src
    assert src.count(v) == 1, (src.count(v), v[:100])
    src = src.replace(v, n)
src = src.replace('globals\n', 'globals\n    integer Auto_T = 0\n    integer Auto_W2 = 0\n    group Auto_G = CreateGroup()\n', 1)
cambia('            set Arm_Clip[p * 7 + c]=Arm_Clip[p * 7 + c] - 1\n',
       '            set Arm_Clip[p * 7 + c]=IMaxBJ(Arm_Clip[p * 7 + c], 1)\n')
cambia('            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + Arm_IntJ(p, w)',
       '            set Sob_Calor[p * 7 + c]=Sob_Calor[p * 7 + c] + 0. * Arm_IntJ(p, w)')
auto = '''function Auto_Cercano takes real x, real y returns unit
    local unit u
    local unit m = null
    local real d
    local real md = 1100. * 1100.
    call GroupEnumUnitsInRange(Auto_G, x, y, 1100., null)
    loop
        set u = FirstOfGroup(Auto_G)
        exitwhen u == null
        call GroupRemoveUnit(Auto_G, u)
        if UnitAlive(u) and IsUnitEnemy(u, Player(0)) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < md then
                set md = d
                set m = u
            endif
        endif
    endloop
    return m
endfunction
function Auto_Tick takes nothing returns nothing
    local unit h = Game_Hero[0]
    local unit e
    set Auto_T = Auto_T + 1
    if Title_Active and not Title_Registered[0] then
        set Title_Registered[0] = true
        set Title_Count = 1
        set Title_Left = 1
    endif
    if Mode_Active and Mode_Ready and Mode_Choice[0] != 2 then
        call Mode_OnHit(0, 12)
    endif
    if Hero_Active and Hero_Ready and not Hero_Locked[0] then
        if Guia_On[0] then
            call Guia_Salir(0)
        endif
        call Hero_OnHit(0, 102)
        call Hero_OnHit(0, 140)
        if Hero_Left > 1 then
            set Hero_Left = 1
        endif
    endif
    if Dlg_Espera and ModuloInteger(Auto_T, 2) == 0 then
        call ConversationAdvance()
    endif
    if h != null and UnitAlive(h) then
        call SetWidgetLife(h, GetUnitState(h, UNIT_STATE_MAX_LIFE))
        if Game_Ctrl[0] != null then
            set e = Auto_Cercano(GetUnitX(h), GetUnitY(h))
            if e != null then
                call IssuePointOrder(Game_Ctrl[0], "carrionswarm", GetUnitX(e), GetUnitY(e))
            endif
        endif
    endif
    if Mis_Ola >= 2 and Ronda_Activa and Diag_K == 0 then
        set Auto_W2 = Auto_W2 + 1
        if Auto_W2 == 80 then
            call Diag_Chat2("-ciclo")
        endif
    endif
    set h = null
    set e = null
endfunction
'''
cambia('function main takes nothing returns nothing\n', auto + 'function main takes nothing returns nothing\n')
cambia('    call TimerStart(Diag_T, 100000., false, null)\n',
       '    call TimerStart(Diag_T, 100000., false, null)\n    call TimerStart(CreateTimer(), 0.25, true, function Auto_Tick)\n')
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('diag3: automático hasta la wave 2 y ciclo a los 20 s')
