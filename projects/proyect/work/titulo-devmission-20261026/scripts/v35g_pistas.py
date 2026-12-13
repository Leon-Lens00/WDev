#!/usr/bin/env python3
"""v35g-pistas (09/12/2026), sobre v35e: como v35f-pistas y además (Leon: con -d ico/marca/panel/z sigue sin clic, sólo
«encima»): -d aloc pone Langosta fija ('Aloc', sin quitarla) a todas las piezas de la tienda del jugador y a las
imágenes de los hexágonos; -d quitar borra (RemoveUnit) todas las piezas de la tienda del jugador (la tienda queda
inservible hasta el siguiente menú). Hipótesis: las piezas con Langosta puesta y quitada no se seleccionan pero sí
reciben el clic, aunque estén a escala 0.
v35f-pistas (09/12/2026), sobre v35e: mapa de diagnóstico de los clics con la tienda abierta (no es entrega normal).
- Cada clic escribe qué placa lo recibe (tienda en rojo, hexágono en verde); al pasar el ratón con la tienda abierta,
  escribe en gris «encima N» cuando cambia la placa bajo el cursor.
- Chat del jugador (con la tienda abierta):
  -d ico     oculta/muestra los iconos (y el grande)      -d panel  oculta/muestra el panel
  -d marca   oculta/muestra el marco del elegido           -d z N    lleva los iconos a profundidad N (200 normal)
  -d ver     vuelve a mostrar todo como estaba
- El menú dura 10 minutos en vez de 60 s (Leon: «aumenta más tiempo a la selección»).
- La tienda del anfitrión se abre sola al aparecer el menú (Leon: «que nos lleve directo a la tienda»).
Uso: v35g_pistas.py ENTRADA_V35E.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35e:' in src and 'v35f' not in src and 'v35g' not in src and len(sys.argv) == 3


def r(a, b):
    global src
    assert src.count(a) == 1, a[:120]
    src = src.replace(a, b)


r('\nendglobals\n', '''
    // v35g-pistas: diagnóstico de clics.
    integer Tnd_DbgP = 0
    string Tnd_DbgS = ""
    integer array Tnd_DbgK
    boolean array Tnd_DbgIco
    boolean array Tnd_DbgPan
    boolean array Tnd_DbgMar
endglobals
''')
r('''    local integer p = LoadInteger(Tnd_HT, h, 1)
    if not Men_On then
        return
    endif
''', '''    local integer p = LoadInteger(Tnd_HT, h, 1)
    // v35g-pistas: qué placa recibe el clic.
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 8., "|cffff6060clic placa tienda|r " + I2S(k))
    if not Men_On then
        return
    endif
''')
r('''function Men_Clic takes nothing returns nothing
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
''', '''function Men_Clic takes nothing returns nothing
    // v35g-pistas: qué placa recibe el clic.
    call DisplayTimedTextToPlayer(Player(Men_Host), 0., 0., 8., "|cff60ff60clic placa hexágono|r " + I2S(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0)))
    call Men_ClicK(LoadInteger(Men_HT, GetHandleId(GetTriggeringTrackable()), 0))
''')
r('''    local integer p = LoadInteger(Tnd_HT, h, 1)
    if Men_On and p == Men_Host and not Tnd_Ab[p] and k != 21 then''', '''    local integer p = LoadInteger(Tnd_HT, h, 1)
    // v35g-pistas: placa bajo el cursor con la tienda abierta.
    if Tnd_Ab[p] and Tnd_DbgK[p] != k then
        set Tnd_DbgK[p] = k
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "|cffa0a0a0encima|r " + I2S(k))
    endif
    if Men_On and p == Men_Host and not Tnd_Ab[p] and k != 21 then''')
r('''    elseif SubString(s, 0, 9) == "-comprar " then''', '''    elseif SubString(s, 0, 3) == "-d " then
        set Tnd_DbgP = p
        set Tnd_DbgS = SubString(s, 3, StringLength(s))
        call ExecuteFunc("Tnd_Dbg")
    elseif SubString(s, 0, 9) == "-comprar " then''')
r('''        call TriggerRegisterPlayerChatEvent(t, Player(k), "-comprar ", false)''', '''        call TriggerRegisterPlayerChatEvent(t, Player(k), "-comprar ", false)
        call TriggerRegisterPlayerChatEvent(t, Player(k), "-d ", false)''')
r('function Tnd_ElegidoPon takes integer p returns nothing\n', '''// v35g-pistas: piezas de la tienda abierta, una a una (ver la cabecera de v35f_pistas.py).
function Tnd_DbgTxt takes boolean oculto returns string
    if oculto then
        return "|cffff8080ocultos|r"
    endif
    return "|cff80ff80visibles|r"
endfunction
function Tnd_DbgIcos takes integer p, boolean on, real z returns nothing
    local integer m = 0
    loop
        exitwhen m >= Tnd_N
        if Tnd_Pag[m] == Tnd_PagV[p] then
            call Title_Show(Tnd_Ico[p * 32 + m], on)
            if z > 0. then
                call Sel_Mover(Tnd_Ico[p * 32 + m], Tnd_PX[m], Tnd_PY[m], z)
            endif
        endif
        set m = m + 1
    endloop
    set m = 0
    loop
        exitwhen m >= Evo_PN or m >= 40
        if Tnd_EIco[p * 40 + m] != null and Tnd_PagV[p] == 2 then
            call Title_Show(Tnd_EIco[p * 40 + m], on)
            if z > 0. then
                call Sel_Mover(Tnd_EIco[p * 40 + m], Tnd_EX(m), Tnd_EY(m), z)
            endif
        endif
        set m = m + 1
    endloop
    call Title_Show(Tnd_Grande[p], on)
endfunction
function Tnd_DbgU takes unit u, boolean aloc returns nothing
    if u == null then
        return
    endif
    if aloc then
        call UnitAddAbility(u, 'Aloc')
    else
        call RemoveUnit(u)
    endif
endfunction
function Tnd_DbgTodas takes integer p, boolean aloc returns nothing
    local integer m = 0
    loop
        exitwhen m >= 32
        call Tnd_DbgU(Tnd_Ico[p * 32 + m], aloc)
        set m = m + 1
    endloop
    set m = 0
    loop
        exitwhen m >= 40
        call Tnd_DbgU(Tnd_EIco[p * 40 + m], aloc)
        set m = m + 1
    endloop
    call Tnd_DbgU(Tnd_Grande[p], aloc)
    call Tnd_DbgU(Tnd_Marca[p], aloc)
    call Tnd_DbgU(Tnd_Panel1[p], aloc)
    call Tnd_DbgU(Tnd_Panel2[p], aloc)
    call Tnd_DbgU(Tnd_Panel[p], aloc)
    if aloc then
        set m = 0
        loop
            exitwhen m >= 12
            call Tnd_DbgU(Men_Hex[m], true)
            call Tnd_DbgU(Men_Blanco[m], true)
            call Tnd_DbgU(Men_Gris[m], true)
            set m = m + 1
        endloop
        call Tnd_DbgU(Tnd_Boton, true)
    endif
endfunction
function Tnd_Dbg takes nothing returns nothing
    local integer p = Tnd_DbgP
    local string s = Tnd_DbgS
    local real k = (0.544 / 718.18930543) * 300.
    if Tnd_Panel[p] == null or not Tnd_Ab[p] then
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d: abre la tienda primero.")
        return
    endif
    if s == "ico" then
        set Tnd_DbgIco[p] = not Tnd_DbgIco[p]
        call Tnd_DbgIcos(p, not Tnd_DbgIco[p], 0.)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d ico: iconos " + Tnd_DbgTxt(Tnd_DbgIco[p]))
    elseif s == "panel" then
        set Tnd_DbgPan[p] = not Tnd_DbgPan[p]
        if Tnd_DbgPan[p] then
            set k = 0.
        endif
        if Tnd_PagV[p] == 0 then
            call Esc_Pon(Tnd_Panel[p], k, k, k)
        elseif Tnd_PagV[p] == 1 then
            call Esc_Pon(Tnd_Panel1[p], k, k, k)
        else
            call Esc_Pon(Tnd_Panel2[p], k, k, k)
        endif
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d panel: panel " + Tnd_DbgTxt(Tnd_DbgPan[p]))
    elseif s == "marca" then
        set Tnd_DbgMar[p] = not Tnd_DbgMar[p]
        set k = (0.544 / 718.18930543) * 196.
        if Tnd_DbgMar[p] then
            set k = 0.
        endif
        call Esc_Pon(Tnd_Marca[p], k, k, k)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d marca: marco " + Tnd_DbgTxt(Tnd_DbgMar[p]))
    elseif SubString(s, 0, 2) == "z " then
        call Tnd_DbgIcos(p, true, S2R(SubString(s, 2, StringLength(s))))
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d z: iconos a profundidad " + SubString(s, 2, StringLength(s)))
    elseif s == "aloc" then
        call Tnd_DbgTodas(p, true)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 10., "-d aloc: Langosta fija en las piezas de la tienda y los hexágonos")
    elseif s == "quitar" then
        call Tnd_DbgTodas(p, false)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 10., "-d quitar: piezas de la tienda borradas")
    elseif s == "ver" then
        set Tnd_DbgIco[p] = false
        set Tnd_DbgPan[p] = false
        set Tnd_DbgMar[p] = false
        call Tnd_DbgIcos(p, true, 200.)
        call Tnd_Ver(p, true)
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "-d ver: todo como estaba")
    else
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 10., "-d ico | panel | marca | z N | aloc | quitar | ver")
    endif
endfunction
function Tnd_ElegidoPon takes integer p returns nothing
''')
r('''    call Tnd_MenuIni()
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
''', '''    call Tnd_MenuIni()
    // v35g-pistas: tienda abierta desde el principio.
    if not Tnd_Ab[Men_Host] then
        call Tnd_Abrir(Men_Host, true)
    endif
    call TimerStart(Men_RelojT, 1., true, function Men_Tic)
''')
r('    set Men_Seg = 60\n', '    // v35g-pistas: 10 minutos para probar.\n    set Men_Seg = 600\n')
a = 'v35e: iconos de la tienda con uidb.'
r(a, a + ' v35g-pistas: diagnóstico de clics.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35g-pistas: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
