#!/usr/bin/env python3
"""v30u (04/12/2026), sobre v30t. Guía del modo viaje antes de la selección (Leon):
- 7 páginas (imagen de 1196x598 en 4 piezas 'DU<pág><0-3>', texturas war3mapImported\\Guia<pág>_<0-3>.blp de 512x256,
  guia_v30u.py) delante de la selección, por jugador (escala local). Botones dibujados en la imagen sobre las celdas
  37 (Saltar), 38 (Anterior) y 39 (Siguiente / Empezar): Hero_OnHit los atiende mientras la guía está abierta y no deja
  elegir ni ver técnicas. «Lock in» oculto en la pantalla de quien lee.
- Selección a 3 min; cuando todos han salido de la guía baja a 1 min (si quedaba más). A 0 se cierra la guía.
- Tarjeta de la misión del mapa: sin «Maldición del mapa:» vacía (la cadena sin asignar es null, no "").
- Cartas de armas: «Armas · acumulable» en dorado (el rojo es el de las maldiciones).
Uso: v30u.py ENTRADA_V30T.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert "Lsg_Par" in src and "Tec_Base" in src and "v30u:" not in src and 'Lan_Reg' not in src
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




cambia('integer Hero_Left= 0\n', '''integer Hero_Left= 0
// v30u: guía del modo viaje.
integer array Guia_Pag
boolean array Guia_On
integer array Guia_Hov
unit array Guia_U
boolean Guia_Hecha= false
integer Guia_N= 7
string Guia_Log= ""
''')

# Lock in oculto (local) mientras se lee la guía.
antes_de('Tx_Fade', '''
// v30u: sólo visual: el texto de «Lock in» no se ve en la pantalla de quien está en la guía.
function Guia_Tapa takes integer i returns boolean
    if Hero_Bg[4] == null or not Guia_On[GetPlayerId(GetLocalPlayer())] then
        return false
    endif
    return i == LoadInteger(Title_HT, GetHandleId(Hero_Bg[4]), 7) - 1
endfunction
''')
cambia_en('Tx_Fade', 'call SetTextTagVisibility(Tx_T[i], Tx_On[i])', 'call SetTextTagVisibility(Tx_T[i], Tx_On[i] and not Guia_Tapa(i))')

antes_de('Hero_Go', '''
// v30u: piezas de la guía: 7 páginas de 4 (598x299 cada una), a 390 (delante de la selección, 399-404).
function Guia_Crear takes nothing returns nothing
    local integer j = 1
    local integer k
    local integer tex
    if Guia_Hecha then
        return
    endif
    set Guia_Hecha = true
    loop
        exitwhen j > Guia_N
        set k = 0
        loop
            exitwhen k > 3
            set tex = 'DU00' + j * 256 + k
            set Guia_U[j * 4 + k] = Title_Pic('uidb', 661. + 598. * ModuloInteger(k, 2), 381.5 + 299. * (k / 2), 598., 299., 390., tex)
            call Title_Show(Guia_U[j * 4 + k], false)
            set k = k + 1
        endloop
        set j = j + 1
    endloop
endfunction

// Sólo visual: la página de p en su pantalla y el texto de «Lock in».
function Guia_Ver takes integer p returns nothing
    local integer j = 1
    local integer k
    local real s
    local integer i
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
    if Hero_Bg[4] != null then
        set i = LoadInteger(Title_HT, GetHandleId(Hero_Bg[4]), 7) - 1
        if i >= 0 then
            call SetTextTagVisibility(Tx_T[i], Tx_On[i] and not Guia_On[p])
        endif
    endif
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

// Clic de p con la guía abierta: celda 37 Saltar, 38 Anterior, 39 Siguiente (Empezar en la última).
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

// Al salir de la selección: fuera las piezas.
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
endfunction
''')
cambia_en('Hero_Go', '''    set Hero_Ready = true
''', '''    set Hero_Ready = true
    // v30u: guía del modo viaje y 3 min de selección.
    call Guia_Abrir()
''')
cambia_en('Hero_OnTrack', '''    local integer k = kind - 100
''', '''    local integer k = kind - 100
    // v30u: con la guía abierta sólo suenan los botones.
    if p < 8 and Guia_On[p] then
        if k != Guia_Hov[p] then
            set Guia_Hov[p] = k
            if k >= 37 and k <= 39 then
                call UI_Over(p)
            endif
        endif
        return
    endif
''')
cambia_en('Hero_OnHit', '''    local integer k = kind - 100
''', '''    local integer k = kind - 100
    // v30u: con la guía abierta los clics son de sus botones.
    if p < 8 and Guia_On[p] then
        if Hero_Ready then
            call Guia_Clic(p, k)
        endif
        return
    endif
''')
cambia_en('Hero_ClockTick', '''        if Hero_Left <= 0 then
''', '''        if Hero_Left <= 0 then
            call Guia_Fin()
''')
cambia_en('Esc_Saltar', '''    call Hero_Pieces(false)
''', '''    call Hero_Pieces(false)
    call Guia_Quitar()
''')
# Tarjeta del mapa: la maldición sólo si hay texto (null != "" es cierto en JASS).
cambia('''                if Mis_Ola == 1 and Mal_LargaTx[p] != "" then''', '''                if Mis_Ola == 1 and StringLength(Mal_LargaTx[p]) > 0 then''')
cambia('"|cffff7070Armas · acumulable|r', '"|cffffcc00Armas · acumulable|r', 2)
cambia('"|cffff7070Arma · acumulable|r', '"|cffffcc00Arma · acumulable|r')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30u listo')
