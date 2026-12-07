#!/usr/bin/env python3
"""v30x (04/12/2026), sobre v30w. Guía del modo viaje (Leon, captura de v30w): vuelve a ir sobre la selección de
héroe, a pantalla completa (y 46-826, piezas 'uidb' a profundidad 390, delante de la selección), y mientras un
jugador la lee no ve ningún texto de la selección (Tx_T y el reloj); al terminar su guía le aparecen. Botones con
zonas de clic propias (GuiaHitBtn.mdx, más cerca del ojo que las celdas) en (905, 712), (1091, 712), (1275, 712).
Texturas sin la línea de las uniones (guia_v30x.py).
Uso: v30x.py ENTRADA_V30W.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30w:' in src and 'v30x:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^ *function ' + nombre + r' takes.*?^ *endfunction\n', src, re.S | re.M)
    assert m, nombre
    return m.group(0)


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


# La cámara ya no cambia de escena.
i = src.index(U('    // v30v: quien lee la guía, en su escena'))
j = src.index('    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Title_D(), 0)', i)
src = src[:i] + src[j:]

# Textos de la selección: ninguno para quien lee la guía.
reemplaza('Guia_Tapa', r'''
function Guia_Tapa takes integer i returns boolean
    // v30x: quien lee la guía no ve ningún texto de la selección.
    return Guia_On[GetPlayerId(GetLocalPlayer())]
endfunction
''')
cambia('    call SetTextTagVisibility(Clock_Tag, n >= 0 and Clock_F > 0.04)\n',
       '    call SetTextTagVisibility(Clock_Tag, n >= 0 and Clock_F > 0.04 and not Guia_On[GetPlayerId(GetLocalPlayer())])\n')

reemplaza('Guia_Ver', r'''
// v30x: la página de p sobre la selección (escala local) y los textos de la selección ocultos mientras la lee.
function Guia_Ver takes integer p returns nothing
    local integer j = 1
    local integer k
    local integer i = 0
    local real s
    if not Guia_Hecha or GetLocalPlayer() != Player(p) then
        return
    endif
    loop
        exitwhen j > Guia_N
        set k = 0
        loop
            exitwhen k > 3
            set s = 0.
            if Guia_On[p] and Guia_Pag[p] == j then
                set s = LoadReal(Title_HT, GetHandleId(Guia_U[j * 4 + k]), 1)
            endif
            call SetUnitScale(Guia_U[j * 4 + k], s, s, s)
            set k = k + 1
        endloop
        set j = j + 1
    endloop
    loop
        exitwhen i >= Tx_N
        if Tx_T[i] != null then
            call SetTextTagVisibility(Tx_T[i], Tx_On[i] and not Guia_On[p])
        endif
        set i = i + 1
    endloop
    if Clock_Tag != null then
        call SetTextTagVisibility(Clock_Tag, Clock_Last >= 0 and Clock_F > 0.04 and not Guia_On[p])
    endif
endfunction
''')
reemplaza('Guia_Pista', r'''
// v30x: zona de clic de un botón sobre la selección, más cerca del ojo (392) que las celdas (402).
function Guia_Pista takes integer p, real px, real py, integer kind returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = "war3mapImported\\GuiaHitBtn.mdx"
    endif
    set t = CreateTrackable(path, Title_WX(py, 392.), Title_WY(px, 392.), 0)
    call SaveInteger(Title_HT, GetHandleId(t), 0, p)
    call SaveInteger(Title_HT, GetHandleId(t), 1, kind)
    call TriggerRegisterTrackableHitEvent(Guia_Trig, t)
    call TriggerRegisterTrackableTrackEvent(Guia_Trig, t)
    set t = null
endfunction
''')
reemplaza('Guia_Crear', r'''
// v30x: 7 páginas de 4 piezas 'uidb' sobre la selección (y 46-826, a 390, delante de sus piezas 399-404).
function Guia_Crear takes nothing returns nothing
    local integer j = 1
    local integer k
    local integer p = 0
    if Guia_Hecha then
        return
    endif
    set Guia_Hecha = true
    loop
        exitwhen j > Guia_N
        set k = 0
        loop
            exitwhen k > 3
            set Guia_U[j * 4 + k] = Title_Pic('uidb', 570. + 780. * ModuloInteger(k, 2), 241. + 390. * (k / 2), 797.5, 398.8, 390., 'DU00' + j * 256 + k)
            call Title_Show(Guia_U[j * 4 + k], false)
            set k = k + 1
        endloop
        set j = j + 1
    endloop
    if Guia_Trig == null then
        set Guia_Trig = CreateTrigger()
        call TriggerAddAction(Guia_Trig, function Guia_Accion)
        loop
            exitwhen p > 7
            if Title_Registered[p] then
                call Guia_Pista(p, 905., 712., 37)
                call Guia_Pista(p, 1091., 712., 38)
                call Guia_Pista(p, 1275., 712., 39)
            endif
            set p = p + 1
        endloop
    endif
endfunction
''')
cambia('''            set Guia_U[i] = null
        endif
        set i = i + 1
    endloop
    set Guia_Hecha = false
''', '''            set Guia_U[i] = null
        endif
        set i = i + 1
    endloop
    set Guia_Hecha = false
    // v30x: los textos de la selección vuelven para todos.
    set i = 0
    loop
        exitwhen i >= Tx_N
        if Tx_T[i] != null then
            call SetTextTagVisibility(Tx_T[i], Tx_On[i])
        endif
        set i = i + 1
    endloop
''')
assert 'Fondo_Ver(p, 3' not in src and 'Guia_Ancla, 0.' not in src
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30x listo')
