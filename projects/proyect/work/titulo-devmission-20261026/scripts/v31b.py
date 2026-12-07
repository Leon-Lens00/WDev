#!/usr/bin/env python3
"""v31b (04/12/2026), sobre v31a. Con 6 jugadores la partida no arrancaba: ConversationUI___Start preparaba a todos los
jugadores en un solo hilo y el sexto pasaba el límite de operaciones de JASS (Game_On[5] falso, sin diálogo ni wave, y
desync entre clientes). Ahora cada Game_Enter y el montaje del diálogo van en su propio hilo (ExecuteFunc).
Quien no eligió recibe un personaje libre al azar (antes el de su color, aunque estuviera repetido).
Ent_Log anota la entrada (jugadores preparados y montaje) para el registro de la variante -lan.
Uso: v31b.py ENTRADA_V31A.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31a:' in src and 'v31b:' not in src and 'Lan_Reg' not in src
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)


cambia('string Guia_Log= ""\n', 'string Guia_Log= ""\n// v31b: entrada al mapa por hilos.\ninteger Ent_P= 0\nstring Ent_Log= ""\n')

cambia_en('ConversationUI___Start', """    set i=0
    loop
        exitwhen i > 7
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call Game_Enter(i)
        endif
        set i=i + 1
    endloop
    if Game_First < 0 then
        call DestroyTimer(GetExpiredTimer())
        return
    endif
    call Bot_Entrar()
    call Storm_Oscuro()
    // v24e: la oleada 1 espera al diálogo (Dlg_Abrir / Dlg_Fin).
    // v24n: el panel y sus piezas, también al llegar a cada escenario (ConversationUI___Montar).
    call ConversationUI___Montar()
    call DestroyTimer(GetExpiredTimer())""", """    // v31b: cada jugador en su propio hilo; con 6 el sexto pasaba el límite de operaciones y la partida no arrancaba.
    set i=0
    loop
        exitwhen i > 7
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set Ent_P = i
            call ExecuteFunc("Ent_Jugador")
        endif
        set i=i + 1
    endloop
    if Game_First < 0 then
        set Ent_Log = Ent_Log + " sin-jugadores"
        call DestroyTimer(GetExpiredTimer())
        return
    endif
    call ExecuteFunc("Ent_Montar")
    call DestroyTimer(GetExpiredTimer())""")

antes_de('ConversationUI___Start', """
// v31b: un jugador por hilo (Game_Enter crea héroe, cámara y todo su HUD).
function Ent_Jugador takes nothing returns nothing
    local integer p = Ent_P
    set Ent_Log = Ent_Log + " j" + I2S(p)
    call Game_Enter(p)
    if Game_On[p] then
        set Ent_Log = Ent_Log + "+"
    endif
endfunction

// v31b: bot, tormenta y diálogo de llegada en su propio hilo.
function Ent_Montar takes nothing returns nothing
    set Ent_Log = Ent_Log + " montar"
    call Bot_Entrar()
    call Storm_Oscuro()
    call ConversationUI___Montar()
    set Ent_Log = Ent_Log + " ok"
endfunction
""")

cambia_en('Game_Enter', """    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and k < 0 then
        set k = 0
        if p == 1 or p == 7 then""", """    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and k < 0 then
        // v31b: un personaje libre al azar (nadie lo fijó); si no queda ninguno, el de su color como antes.
        set k = Ent_Libre(p)
    endif
    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and k < 0 then
        set k = 0
        if p == 1 or p == 7 then""")

antes_de('Game_Enter', """
// v31b: una celda con personaje que ningún otro jugador haya fijado, al azar (igual en todos los clientes); -1 si no hay.
function Ent_Libre takes integer p returns integer
    local integer k = 0
    local integer i
    local integer n = 0
    local integer array c
    local boolean libre
    loop
        exitwhen k > 39
        if Hero_Icon[k] != 0 then
            set libre = true
            set i = 0
            loop
                exitwhen i > 11
                if i != p and Hero_Locked[i] and Hero_Choice[i] == k then
                    set libre = false
                endif
                set i = i + 1
            endloop
            if libre then
                set c[n] = k
                set n = n + 1
            endif
        endif
        set k = k + 1
    endloop
    if n == 0 then
        return -1
    endif
    return c[GetRandomInt(0, n - 1)]
endfunction
""")

cambia('function ConversationUI___Start takes nothing returns nothing\n', '// v31b: Game_Enter y Montar por hilos (Ent_Jugador, Ent_Montar).\nfunction ConversationUI___Start takes nothing returns nothing\n')

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31b listo')
