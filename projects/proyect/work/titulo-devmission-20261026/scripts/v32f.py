#!/usr/bin/env python3
"""v32f (05/12/2026): piezas ocultas sin soporte de movimiento. Sobre v32e.
- Hud_Ver(u, false): la oculta y la saca del reloj de 0,01 al momento; se queda donde estaba.
- Mientras está oculta, HealthBars__Place sólo apunta su destino (sin moverla).
- Hud_Ver(u, true): la pone en su destino en ese mismo paso y vuelve al reloj; después se muestra.
- Las piezas de la interfaz que se ocultaban con ShowUnit directo pasan por Hud_Ver.
Uso: v32f.py ENTRADA.j SALIDA.j NOMBRES.txt (funciones de la interfaz, una por línea)
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()
nombres = set(open(sys.argv[3]).read().split())
def cambia(v, n, veces=1):
    global src
    assert src.count(v) == veces, (src.count(v), v[:140])
    src = src.replace(v, n)

# Hud_Ver viejo fuera; el nuevo va tras HealthBars__Place (para poder llamarlo desde casi toda la interfaz).
cambia('''function Hud_Ver takes unit u, boolean b returns nothing
    if u != null and IsUnitHidden(u) == b then
        call ShowUnit(u, b)
    endif
endfunction
''', '')
# Place: con la pieza oculta, sólo se apunta el destino (no entra en la lista).
cambia('''    elseif UIP_Pos[k] != 0 and px == UIP_Px[k] and py == UIP_Py[k] and range == UIP_R[k] and cam == UIP_Cam[k] and UIP_Ver[k] == UIC_Ver[cam] and UI_T - UIP_St[k] <= 8 then''',
       '''    elseif px == UIP_Px[k] and py == UIP_Py[k] and range == UIP_R[k] and cam == UIP_Cam[k] and UIP_Ver[k] == UIC_Ver[cam] and UI_T - UIP_St[k] <= 8 and ( UIP_Pos[k] != 0 or IsUnitHidden(u) ) then''')
cambia('''        set UIP_Fin[k] = false
        if UIP_Pos[k] == 0 then
            set UI_L[UI_N] = k''', '''        set UIP_Fin[k] = false
        // v32f: oculta, no entra en el reloj; Hud_Ver la mete al mostrarla.
        if UIP_Pos[k] == 0 and not IsUnitHidden(u) then
            set UI_L[UI_N] = k''')
m = re.search(r'^function HealthBars__Place takes.*?^endfunction\r?\n', src, re.M | re.S)
nuevo = '''
// v32f: ocultar = fuera del reloj (se queda donde estaba); mostrar = a su destino en este paso y de vuelta al reloj.
function Hud_Ver takes unit u, boolean b returns nothing
    local integer k
    local integer i
    if u == null or IsUnitHidden(u) != b then
        return
    endif
    set k = LoadInteger(UI_HT, 0, GetHandleId(u))
    if b then
        if k != 0 and UIP_Pos[k] == 0 and UI_T - UIP_St[k] <= 8 and not UI_Off[UI_CamP[UIP_Cam[k]]] then
            set UIP_X0[k] = UIP_X1[k]
            set UIP_Y0[k] = UIP_Y1[k]
            set UIP_Z0[k] = UIP_Z1[k]
            set UIP_T0[k] = UI_T - 10
            set UIP_Per[k] = 1
            set UIP_Fin[k] = false
            set UI_L[UI_N] = k
            set UI_N = UI_N + 1
            set UIP_Pos[k] = UI_N
            if UI_N > UI_Pico then
                set UI_Pico = UI_N
            endif
            call UI_PonerYa(u, UIP_Cam[k], UIP_Px[k], UIP_Py[k], UIP_R[k])
        endif
        call ShowUnit(u, true)
    else
        call ShowUnit(u, false)
        if k != 0 and UIP_Pos[k] != 0 then
            set i = UIP_Pos[k] - 1
            set UI_N = UI_N - 1
            set UI_L[i] = UI_L[UI_N]
            set UIP_Pos[UI_L[i]] = i + 1
            set UIP_Pos[k] = 0
        endif
    endif
endfunction
'''
src = src[:m.end()] + nuevo + src[m.end():]
# Casillas de piezas ocultas que se borraron: barrido cada 10 s.
cambia('''function UI_Tick takes nothing returns nothing
    local integer i = UI_N - 1''', '''// v32f: libera casillas de piezas que se borraron estando ocultas (fuera del reloj).
function UI_Barrer takes nothing returns nothing
    local integer k = 1
    local unit u
    loop
        exitwhen k > UI_Max
        set u = UIP_U[k]
        if UIP_Pos[k] == 0 and u != null and GetUnitTypeId(u) == 0 then
            call RemoveSavedInteger(UI_HT, 0, GetHandleId(u))
            call FlushChildHashtable(Esc_HT, GetHandleId(u))
            set UIP_U[k] = null
            set UIP_Sig[k] = UI_Libre
            set UI_Libre = k
        endif
        set k = k + 1
    endloop
    set u = null
endfunction

function UI_Tick takes nothing returns nothing
    local integer i = UI_N - 1''')
cambia('''    call UI_Desfase(cam, px, py, range)
    if UIP_Pos[k] == 0 or UI_T - UIP_St[k] > 8''', '''    set UIP_U[k] = u
    call UI_Desfase(cam, px, py, range)
    if UIP_Pos[k] == 0 or UI_T - UIP_St[k] > 8''')
cambia('''    call UI_Tick()
''', '''    if ModuloInteger(UI_T, 1000) == 0 then
        call UI_Barrer()
    endif
    call UI_Tick()
''')
pos_hud = src.index('function Hud_Ver takes unit u, boolean b')

# ShowUnit directo -> Hud_Ver en las funciones de la interfaz definidas después.
fuera = {'UI_Tick', 'HealthBars__Place', 'Hud_Ver', 'UI_PonerYa', 'UI_Alternar'}
n_camb = 0
def sub_fun(mo):
    global n_camb
    nom = mo.group(1)
    if nom not in nombres or nom in fuera or mo.start() < pos_hud:
        return mo.group(0)
    cuerpo, k = re.subn(r'call ShowUnit\(', 'call Hud_Ver(', mo.group(0))
    n_camb += k
    return cuerpo
src = re.sub(r'^function (\w+) takes.*?^endfunction', sub_fun, src, flags=re.M | re.S)
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32f ok, ShowUnit -> Hud_Ver:', n_camb)
