#!/usr/bin/env python3
"""v24d (25/11/2026), sobre v24c: vista previa del escenario al hacer clic y sin tablero de estrategia (fase E).

Leon tras v24c: "al dar click a los escenarios no cambia el icono como el nombre a mostrar, solo cambia al elegir con
el boton de elegir, hacer tambien que ya no entre al modo de estrategia y ve directo a la presentacion de boss".

- Vista previa: tres cuadros Esc_Prev (uno por escenario, ya con su icono) en el sitio de Boss_Card. Al hacer clic en
  una celda, cada jugador ve en el centro el icono y el nombre de SU celda (sólo visual: escala de piezas y texto ya
  existentes dentro de lo local, como Hero_ShowGlow). Lock in ya no cambia el centro para todos (sólo su sonido); al
  acabar el tiempo, el centro muestra el escenario ganador para todos (Boss_Display, como antes).
- Sin estrategia: tras salir volando las celdas (Strat_Fly, 1,4 s) se ocultan las piezas de la selección y empieza la
  presentación de Nereus (Pres_Begin) en lugar del tablero.
Uso: v24d.py ENTRADA.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


OCULTA_PREV = '''    set i = 0
    loop
        exitwhen i > 2
        if Esc_Prev[i] != null then
            call Title_Show(Esc_Prev[i], false)
        endif
        set i = i + 1
    endloop
'''

cambia('''string array Esc_Nom
''', '''string array Esc_Nom
// v24d: vista previa de cada escenario en el centro de la pantalla de escenario.
unit array Esc_Prev
''')
cambia('''    set Boss_Card = Title_Pic('uidb', 968, 402, 356, 356, 561, 'DT31')
    call Title_Show(Boss_Card, false)
''', '''    set Boss_Card = Title_Pic('uidb', 968, 402, 356, 356, 561, 'DT31')
    call Title_Show(Boss_Card, false)
    // v24d: un cuadro por escenario, ya con su icono, para la vista previa de cada jugador.
    set i = 0
    loop
        exitwhen i > 2
        set Esc_Prev[i] = Title_Pic('uidb', 968, 402, 356, 356, 561, Boss_Icon[i])
        call Title_Show(Esc_Prev[i], false)
        set i = i + 1
    endloop
''')
cambia('''// A cell: p's candidate (p's glow on it); the pick button confirms it.
''', '''// v24d: cada jugador ve en el centro el escenario de su celda (Boss_Choice), con su nombre; sólo visual: escalas y
// texto de piezas que ya existen en todos los clientes, y cadenas ya creadas en Esc_Datos.
function Esc_Previa takes nothing returns nothing
    local integer q = GetPlayerId(GetLocalPlayer())
    local integer c = -1
    local integer i = 0
    local integer t = LoadInteger(Title_HT, GetHandleId(Boss_Name), 7) - 1
    if q >= 0 and q <= 7 then
        set c = Boss_Choice[q]
    endif
    if c < 0 or c > 2 then
        set c = -1
    elseif Boss_Icon[c] == 0 then
        set c = -1
    endif
    loop
        exitwhen i > 2
        call Title_Show(Esc_Prev[i], true)
        if i != c then
            call SetUnitScale(Esc_Prev[i], 0, 0, 0)
        endif
        set i = i + 1
    endloop
    call Title_Show(Boss_Name, true)
    if t < 0 then
        return
    endif
    if c >= 0 then
        set Tx_S[t] = Esc_Nom[c]
        set Tx_W[t] = Esc_NomW[c]
        call SetTextTagText(Tx_T[t], Tx_S[t], Tx_Size[t])
        call Tx_Place(t)
    else
        call SetUnitScale(Boss_Name, 0, 0, 0)
        call SetTextTagVisibility(Tx_T[t], false)
    endif
endfunction

// A cell: p's candidate (p's glow on it); the pick button confirms it.
''')
cambia('''    call Hero_ShowGlow(p, Boss_CellX(b), Boss_CellY(b))
endfunction
''', '''    call Hero_ShowGlow(p, Boss_CellX(b), Boss_CellY(b))
    // v24d: el centro enseña lo que cada uno tiene marcado.
    call Esc_Previa()
endfunction
''')
cambia('''    set Boss_SlotIcon[p] = Title_Pic('uidb', Hero_SlotX(p), 138.5, 53, 53, 402, Boss_Icon[b])
    call Boss_Display(b, p)
''', '''    set Boss_SlotIcon[p] = Title_Pic('uidb', Hero_SlotX(p), 138.5, 53, 53, 402, Boss_Icon[b])
    // v24d: el centro ya muestra su escenario (Esc_Previa); sólo el sonido de elegir, para él.
    if GetLocalPlayer() == Player(p) then
        call StopSound(Boss_PickSnd, false, false)
        call StartSound(Boss_PickSnd)
    endif
''')
cambia('''    set Boss_Final = tied[GetRandomInt(0, n - 1)]
    // v24c: la votación elige el escenario.
    set Esc_Elegido = Boss_Final
''', '''    set Boss_Final = tied[GetRandomInt(0, n - 1)]
    // v24c: la votación elige el escenario.
    set Esc_Elegido = Boss_Final
    // v24d: fuera las vistas previas; el ganador, para todos.
''' + OCULTA_PREV)
cambia('''    call Title_Show(Boss_Card, false)
    call Title_Show(Boss_Name, false)
    call Title_Show(Boss_PickBtn, false)
''', '''    call Title_Show(Boss_Card, false)
    call Title_Show(Boss_Name, false)
    call Title_Show(Boss_PickBtn, false)
    // v24d
''' + OCULTA_PREV)
cambia('''            set Strat_FlyTime = -1
            call Strat_Show()
            set Strat_GrowTime = Boss_Time + 0.15
''', '''            set Strat_FlyTime = -1
            // v24d: sin tablero de estrategia: se oculta lo que salió de pantalla y va la presentación de Nereus.
            call Esc_SinTablero()
            call Pres_Begin()
''')
cambia('''function Strat_Tick takes nothing returns nothing
''', '''// v24d: lo que Strat_Show ocultaba de la selección (celdas, huecos de jugador, brillos, rótulos), sin el tablero.
function Esc_SinTablero takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 39
        call Title_Show(Hero_CellQ[i], false)
        call Title_Show(Hero_CellFrame[i], false)
        if Boss_Icon[i] != 0 then
            call Title_Show(Boss_CellIcon[i], false)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i > 7
        call Title_Show(Hero_SlotQ[i], false)
        call Title_Show(Hero_SlotFrame[i], false)
        call Title_Show(Hero_SlotGlow[i], false)
        if Boss_SlotIcon[i] != null then
            call Title_Show(Boss_SlotIcon[i], false)
        endif
        call Title_Show(Hero_Glow[i], false)
        if i < 5 then
            call Title_Show(Boss_Bg[i], false)
        endif
        set i = i + 1
    endloop
endfunction

function Strat_Tick takes nothing returns nothing
''')
assert src.count(U('Esc_Previa()')) == 1 and src.count('call Esc_SinTablero()') == 1

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v24d')
