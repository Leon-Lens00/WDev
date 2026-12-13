#!/usr/bin/env python3
r"""v33t (07/12/2026), sobre v33s, tras la prueba de Leon:
- La consola del juego tapa la pantalla desde ~828 de 1080: el panel de iconos sube (celdas y LISTO a 755, título a
  690) y los personajes van a 950 delante del ojo (pies a ~590), con el nombre del jugador a 615.
- Cuadro de la izquierda como el de Dark Carnival: nombre arriba y el retrato animado del personaje (los de los
  diálogos, Lst_RetId, billboard) en un marco (CellFrame) sobre fondo oscuro; fuera vida, daño, velocidad y arma (todos
  llevan lo mismo). El retrato habla 3 s al elegir (Dlg_Talk) y vuelve al reposo (Dlg_Idle). Sólo lo ve quien elige
  (dueño local UI_HT 4, como las piezas de v33r).
- Textos: los texttags no se achican con la distancia; fuera el factor 150/400 de v33r (salían diminutos).
Modelos: scripts/seleccion_v33t.py. Uso: v33t.py ENTRADA_V33S.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v33s:' in src and 'Sel_Retrato' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('    unit array Sel_Ret\n', '''    unit array Sel_Ret
    // v33t: retrato animado de cada jugador, segundos de habla que le quedan y marco común.
    unit array Sel_RetU
    integer array Sel_Habla
    unit Sel_Marco = null
''')
cambia('    call SetTextTagText(Sel_Tx[i], s, size * Sel_TxF * 150. / 400.)',
       '    call SetTextTagText(Sel_Tx[i], s, size * Sel_TxF)')
cambia('call Sel_TxPon(0, "|cffd9edff" + I2S(Sel_Seg / 60) + ":" + I2S(s / 10) + I2S(s - s / 10 * 10) + "|r", 0.04, 961., 70., 4)',
       'call Sel_TxPon(0, "|cffd9edff" + I2S(Sel_Seg / 60) + ":" + I2S(s / 10) + I2S(s - s / 10 * 10) + "|r", 0.03, 961., 70., 4)')
cambia('call Sel_TxPon(8 + Sel_Slot[p], s, 0.022, Sel_SlotPX(Sel_Slot[p]), 660., n)',
       'call Sel_TxPon(8 + Sel_Slot[p], s, 0.018, Sel_SlotPX(Sel_Slot[p]), 615., n)')

# Cuadro: nombre y una línea de ayuda (los datos eran iguales para todos).
i = src.index(U('// Datos del cuadro de la izquierda (sólo para p).\nfunction Sel_Datos'))
j = src.index('endfunction\n', i) + len('endfunction\n')
src = src[:i] + U('''// v33t: quita una pieza de dueño local y su marca en UI_HT 4 (si no, un handle reutilizado quedaría oculto).
function Sel_Quitar takes unit u returns nothing
    if u != null then
        call RemoveSavedInteger(UI_HT, 4, GetHandleId(u))
        call RemoveUnit(u)
    endif
endfunction

// v33t: cuadro de la izquierda (sólo para p): nombre arriba y una línea de ayuda; el retrato es Sel_Retrato.
function Sel_Datos takes integer p returns nothing
    local integer k = Sel_Pick[p]
    if GetLocalPlayer() == Player(p) then
        if k < 0 then
            call Sel_TxPon(3, "|cff96cdffElige un personaje|r", 0.026, 215., 150., 18)
            call Sel_TxPon(4, " ", 0.017, 215., 490., 1)
        else
            call Sel_TxPon(3, "|cffffd060" + Sel_Nom[k] + "|r", 0.03, 215., 150., StringLength(Sel_Nom[k]))
            if Sel_Listo[p] then
                call Sel_TxPon(4, "|cff40ff60¡Listo!|r", 0.017, 215., 490., 6)
            else
                call Sel_TxPon(4, "|cff96cdffPulsa LISTO para confirmar|r", 0.017, 215., 490., 26)
            endif
        endif
    endif
endfunction

// v33t: retrato animado del personaje k para p (los de la charla, billboard), a 140 delante del ojo; sólo lo ve p.
function Sel_Retrato takes integer p, integer k returns nothing
    local real s = 248. * (0.302 / 387.73819261) * 140. / 21.4
    call Sel_Quitar(Sel_RetU[p])
    set Sel_RetU[p] = null
    if k < 0 then
        return
    endif
    set Sel_RetU[p] = CreateUnit(CAMERA_DUMMY_PLAYER, Lst_RetId(k), Sel_EX, Sel_EY + 140., 270.)
    call UnitAddAbility(Sel_RetU[p], s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(Sel_RetU[p], s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(Sel_RetU[p], s__Interface_LOCUST_ID)
    call UnitRemoveAbility(Sel_RetU[p], s__Interface_LOCUST_ID)
    call SetUnitInvulnerable(Sel_RetU[p], true)
    call Sel_Mover(Sel_RetU[p], 215., 320., 140.)
    // Dueño local (UI_HT 4, Hud_Loc): escala 0 en los demás clientes, con la misma llamada en todos.
    call SaveInteger(UI_HT, 4, GetHandleId(Sel_RetU[p]), p + 1)
    call Esc_Pon(Sel_RetU[p], s, s, s)
    call SetUnitAnimationByIndex(Sel_RetU[p], Dlg_Talk(k))
    set Sel_Habla[p] = 3
endfunction
''') + src[j:]

cambia('''    call Sel_TxPon(1, "|cffd9edffELIGE TU PERSONAJE|r", 0.026, 961., 730., 18)
    call Sel_TxPon(2, "|cff10200aLISTO|r", 0.028, 1430., 805., 5)''',
       '''    call Sel_TxPon(1, "|cffd9edffELIGE TU PERSONAJE|r", 0.022, 961., 690., 18)
    call Sel_TxPon(2, "|cffe8ffe8LISTO|r", 0.024, 1430., 755., 5)''')
# Personajes a 950 (pies a ~590, por encima del panel).
cambia('    local real x = Sel_PX(Sel_SlotPX(Sel_Slot[p]), 800.)\n', '    local real x = Sel_PX(Sel_SlotPX(Sel_Slot[p]), 950.)\n')
cambia('    set Sel_Heroe[p] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), Sel_Id[k], x, Sel_HY, 270.)',
       '    set Sel_Heroe[p] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), Sel_Id[k], x, Sel_EY + 950., 270.)')
cambia('    call SetUnitY(Sel_Heroe[p], Sel_HY)\n', '    call SetUnitY(Sel_Heroe[p], Sel_EY + 950.)\n')
cambia('AddSpecialEffect("war3mapImported\\\\SelPedestal.mdx", Sel_PX(Sel_SlotPX(Sel_Slot[p]), 800.), Sel_HY)',
       'AddSpecialEffect("war3mapImported\\\\SelPedestal.mdx", Sel_PX(Sel_SlotPX(Sel_Slot[p]), 950.), Sel_EY + 950.)')
# Elegir: marca a 755 y retrato en lugar del icono.
cambia('''    call Sel_Mover(Sel_Mar[p], Sel_CeldaPX(k), 805., 125.)
    call Title_Show(Sel_Mar[p], true)
    call Title_Skin(Sel_Ret[p], Hero_Icon[k])
    call Title_Show(Sel_Ret[p], true)''', '''    call Sel_Mover(Sel_Mar[p], Sel_CeldaPX(k), 755., 125.)
    call Title_Show(Sel_Mar[p], true)
    call Sel_Retrato(p, k)''')
cambia('        call Sel_NomPon(p)\n        call Hero_Say(p, 2)', '        call Sel_NomPon(p)\n        call Sel_Datos(p)\n        call Hero_Say(p, 2)')
cambia('        call Sel_Mover(Sel_Hov[p], Sel_CeldaPX(c), 805., 120.)', '        call Sel_Mover(Sel_Hov[p], Sel_CeldaPX(c), 755., 120.)')
# Piezas: sin icono de retrato; marca y resaltes a 755; marco común del retrato.
cambia('''            set Sel_Ret[p] = Sel_Pieza('uidb', 215., 310., 150., 150., 110., 'DT3Q', p)
            set Sel_Mar[p] = Sel_Pieza('uidb', Sel_CeldaPX(0), 805., 96., 96., 125., 'DT33', p)
            set Sel_Hov[p] = Sel_Pieza('uidg', Sel_CeldaPX(0), 805., 100., 100., 120., 'DT33', p)
            set Sel_HovL[p] = Sel_Pieza('uidg', 1430., 805., 190., 84., 120., 'DT33', p)''',
       '''            set Sel_Mar[p] = Sel_Pieza('uidb', Sel_CeldaPX(0), 755., 96., 96., 125., 'DT33', p)
            set Sel_Hov[p] = Sel_Pieza('uidg', Sel_CeldaPX(0), 755., 100., 100., 120., 'DT33', p)
            set Sel_HovL[p] = Sel_Pieza('uidg', 1430., 755., 190., 84., 120., 'DT33', p)''')
cambia("    set Sel_Fondo = Sel_Modelo('usF0', 1600.)\n", """    set Sel_Fondo = Sel_Modelo('usF0', 1600.)
    // v33t: marco del retrato (CellFrame) delante de él (130 contra 140), tapa el corte de la pared.
    set Sel_Marco = Title_Pic('uidb', 215., 320., 334., 258., 130., 'DT2P')
    call Sel_Mover(Sel_Marco, 215., 320., 130.)
""")
# Reloj: el retrato vuelve al reposo tras hablar.
cambia('''    set Sel_Seg = Sel_Seg - 1
    call Sel_Reloj()''', '''    set Sel_Seg = Sel_Seg - 1
    call Sel_Reloj()
    call Sel_HablaTic()''')
cambia('function Sel_Tic takes nothing returns nothing\n', '''function Sel_HablaTic takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Sel_Habla[p] > 0 then
            set Sel_Habla[p] = Sel_Habla[p] - 1
            if Sel_Habla[p] == 0 and Sel_RetU[p] != null then
                call SetUnitAnimationByIndex(Sel_RetU[p], Dlg_Idle(Sel_Pick[p]))
            endif
        endif
        set p = p + 1
    endloop
endfunction

function Sel_Tic takes nothing returns nothing
''')
# Cierre: el limpiado ya no depende de Sel_Ret; quita retratos y marco.
cambia('''        if Sel_Ret[p] != null then
            call RemoveUnit(Sel_Ret[p])
            call RemoveUnit(Sel_Hov[p])
            call RemoveUnit(Sel_HovL[p])
            call RemoveUnit(Sel_Mar[p])''', '''        call Sel_Quitar(Sel_RetU[p])
        set Sel_RetU[p] = null
        if Sel_Mar[p] != null then
            call Sel_Quitar(Sel_Hov[p])
            call Sel_Quitar(Sel_HovL[p])
            call Sel_Quitar(Sel_Mar[p])''')
cambia('    call RemoveUnit(Sel_Fondo)\n', '    call RemoveUnit(Sel_Fondo)\n    call RemoveUnit(Sel_Marco)\n    set Sel_Marco = null\n')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v33t: cuadro con retrato y panel sobre la consola')
