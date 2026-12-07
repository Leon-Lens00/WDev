#!/usr/bin/env python3
"""v30v (04/12/2026), sobre v30u. La guía del modo viaje en una escena propia (Leon: más grande y sin la selección
detrás, que chocaba con sus textos y piezas):
- Escena propia (X 7200, Y 8700, con visión y fondo propios) con la cámara de la tienda mientras el jugador lee; al salir,
  Title_Camera vuelve a la selección. Title_Camera (cada 0,05 s) pone la cámara de la guía a quien la tiene abierta.
- Imagen de 1560x780 (4 piezas Cua_Pic 'uids' de 780x390 a 400, alfa local), centrada en x 960, y 30-810.
- Botones con zonas de clic propias (CuaHitBtn.mdx, 170x54) en (905, 696), (1091, 696) y (1275, 696).
Uso: v30v.py ENTRADA_V30U.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert "Guia_Crear" in src and "v30v:" not in src and 'Lan_Reg' not in src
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza(nombre, nuevo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(nuevo.lstrip('\n')))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


def despues_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, f + '\n' + U(codigo.lstrip('\n')))




cambia('unit array Guia_U\n', 'unit array Guia_U\nunit Guia_Ancla= null\ntrigger Guia_Trig= null\nfogmodifier array Guia_Vis\n')

i = src.index(U('// v30u: piezas de la guía: 7 páginas'))
j = src.index('function Hero_Go takes')
src = src[:i] + src[j:]
k = src.index(U('// v17s: escena de los cuadros en (4800, 8700)'))
src = src[:k] + U(r'''
// Sólo visual: la página de p en su pantalla (alfa de las piezas; la cámara la pone Title_Camera).
function Guia_Ver takes integer p returns nothing
    local integer j = 1
    local integer k
    local integer a
    if not Guia_Hecha then
        return
    endif
    call Fondo_Ver(p, 3, 7200., Guia_On[p])
    if GetLocalPlayer() != Player(p) then
        return
    endif
    loop
        exitwhen j > Guia_N
        set a = 0
        if Guia_On[p] and Guia_Pag[p] == j then
            set a = 255
        endif
        set k = 0
        loop
            exitwhen k > 3
            call SetUnitVertexColor(Guia_U[j * 4 + k], 255, 255, 255, a)
            set k = k + 1
        endloop
        set j = j + 1
    endloop
endfunction

function Guia_Alguno takes nothing returns boolean
    local integer p = 0
    loop
        exitwhen p > 7
        if Guia_On[p] then
            return true
        endif
        set p = p + 1
    endloop
    return false
endfunction

// p sale de la guía (Saltar o Empezar); con todos fuera el reloj baja a 1 min si quedaba más.
function Guia_Salir takes integer p returns nothing
    set Guia_On[p] = false
    call Guia_Ver(p)
    set Guia_Log = Guia_Log + " j" + I2S(p) + " p" + I2S(Guia_Pag[p]) + " t" + I2S(Hero_Left)
    if not Guia_Alguno() and Hero_Left > 60 then
        set Hero_Left = 60
        set Hero_Ticks = 0
        call Hero_ClockShow(60)
    endif
endfunction

// Clic de p con la guía abierta: 37 Saltar, 38 Anterior, 39 Siguiente (Empezar en la última).
function Guia_Clic takes integer p, integer k returns nothing
    if k == 37 then
        call UI_Click(p)
        call Guia_Salir(p)
    elseif k == 38 then
        if Guia_Pag[p] > 1 then
            set Guia_Pag[p] = Guia_Pag[p] - 1
            call UI_Click(p)
            call Guia_Ver(p)
        else
            call UI_Error(p)
        endif
    elseif k == 39 then
        call UI_Click(p)
        if Guia_Pag[p] < Guia_N then
            set Guia_Pag[p] = Guia_Pag[p] + 1
            call Guia_Ver(p)
        else
            call Guia_Salir(p)
        endif
    endif
endfunction

function Guia_Accion takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Title_HT, h, 0)
    local integer k = LoadInteger(Title_HT, h, 1)
    if not Guia_On[p] or not Hero_Ready then
        return
    endif
    if GetTriggerEventId() == EVENT_GAME_TRACKABLE_HIT then
        call Guia_Clic(p, k)
    elseif k != Guia_Hov[p] then
        set Guia_Hov[p] = k
        call UI_Over(p)
    endif
endfunction

// Zona de clic de un botón en la escena de la guía (como Shop_Pista, con Title_CX en 7200).
function Guia_Pista takes integer p, real px, real py, integer kind returns nothing
    local string path = ""
    local real depth = Shop_OJO - 14 - UserInterface_GetTerrainZ(Title_WX(Shop_PY(py), 1642.), Title_WY(px, 1642.))
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = "war3mapImported\\CuaHitBtn.mdx"
    endif
    set t = CreateTrackable(path, Title_WX(Shop_PY(py), depth), Title_WY(px, depth), 0)
    call SaveInteger(Title_HT, GetHandleId(t), 0, p)
    call SaveInteger(Title_HT, GetHandleId(t), 1, kind)
    call TriggerRegisterTrackableHitEvent(Guia_Trig, t)
    call TriggerRegisterTrackableTrackEvent(Guia_Trig, t)
    set t = null
endfunction

// v30v: piezas, ancla y zonas de clic en la escena propia (X 7200, libre: sus zonas de clic no pisan las de los cuadros en 4800); Title_CX vuelve a 0 (título).
function Guia_Crear takes nothing returns nothing
    local integer j = 1
    local integer k
    local integer p = 0
    local real cx = Title_CX
    if Guia_Hecha then
        return
    endif
    set Guia_Hecha = true
    set Title_CX = 7200.
    if Guia_Ancla == null then
        set Guia_Ancla = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', 7200., 8700., 0.)
    endif
    loop
        exitwhen j > Guia_N
        set k = 0
        loop
            exitwhen k > 3
            set Guia_U[j * 4 + k] = Cua_Pic(570. + 780. * ModuloInteger(k, 2), 225. + 390. * (k / 2), 780., 390., 400., 'DU00' + j * 256 + k)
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
                set Guia_Vis[p] = CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, Rect(6000., 7700., 8400., 9700.), true, true)
                call FogModifierStart(Guia_Vis[p])
                call Guia_Pista(p, 905., 696., 37)
                call Guia_Pista(p, 1091., 696., 38)
                call Guia_Pista(p, 1275., 696., 39)
            endif
            set p = p + 1
        endloop
    endif
    set Title_CX = cx
endfunction

function Guia_Abrir takes nothing returns nothing
    local integer p = 0
    if not Rush_Modo then
        return
    endif
    call Guia_Crear()
    set Hero_Left = 180
    set Guia_Log = ""
    loop
        exitwhen p > 7
        if Title_Registered[p] then
            set Guia_On[p] = true
            set Guia_Pag[p] = 1
            set Guia_Hov[p] = -1
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
    call Hero_ClockShow(Hero_Left)
endfunction

// Al acabar el tiempo: guía cerrada para todos.
function Guia_Fin takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Guia_On[p] then
            set Guia_On[p] = false
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
endfunction

// Al salir de la selección: fuera las piezas (las zonas de clic no se pueden borrar en 1.27; quedan sin uso).
function Guia_Quitar takes nothing returns nothing
    local integer i = 4
    call Guia_Fin()
    loop
        exitwhen i > Guia_N * 4 + 3
        if Guia_U[i] != null then
            call RemoveUnit(Guia_U[i])
            set Guia_U[i] = null
        endif
        set i = i + 1
    endloop
    set Guia_Hecha = false
    set i = 0
    loop
        exitwhen i > 7
        if Guia_Vis[i] != null then
            call FogModifierStop(Guia_Vis[i])
            call DestroyFogModifier(Guia_Vis[i])
            set Guia_Vis[i] = null
        endif
        set i = i + 1
    endloop
endfunction

''') + src[k:]

# Las llamadas desde funciones anteriores van por ExecuteFunc (la guía usa Cua y Fondo, definidos después).
cambia('    call Guia_Abrir()\n', '    call ExecuteFunc("Guia_Abrir")\n')
cambia('    call Guia_Quitar()\n', '    call ExecuteFunc("Guia_Quitar")\n')
cambia('            call Guia_Fin()\n', '            call ExecuteFunc("Guia_Fin")\n')

# Title_Camera: quien lee la guía la ve en su escena.
cambia_en('Title_Camera', '''    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Title_D(), 0)
''', '''    // v30v: quien lee la guía, en su escena (sólo cámara, por cliente).
    if Guia_Ancla != null and Guia_On[GetPlayerId(GetLocalPlayer())] then
        call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, 1650., 0)
        call SetCameraField(CAMERA_FIELD_ANGLE_OF_ATTACK, 270., 0)
        call SetCameraField(CAMERA_FIELD_ROTATION, 180., 0)
        call SetCameraField(CAMERA_FIELD_ROLL, 0., 0)
        call SetCameraField(CAMERA_FIELD_FIELD_OF_VIEW, 70., 0)
        call SetCameraField(CAMERA_FIELD_ZOFFSET, 0., 0)
        call SetCameraField(CAMERA_FIELD_FARZ, 5000., 0)
        call SetCameraTargetController(Guia_Ancla, 0., 0., false)
        return
    endif
    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Title_D(), 0)
''')
cambia_en('Hero_OnTrack', '''        if k != Guia_Hov[p] then
            set Guia_Hov[p] = k
            if k >= 37 and k <= 39 then
                call UI_Over(p)
            endif
        endif
        return''', '''        return''')
# Las celdas ya no hacen de botones (están en otra escena); con la guía abierta no responden.
cambia_en('Hero_OnHit', '''        if Hero_Ready then
            call Guia_Clic(p, k)
        endif
        return''', '''        return''')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30v listo')
