#!/usr/bin/env python3
"""v31c (04/12/2026), sobre v31b. El personaje al azar de quien no eligió tampoco puede ser una celda que otro jugador
tenga señalada sin fijar: ese jugador se la queda al entrar (si vale), así que antes podían salir dos iguales
(sobre todo Tauren o Cairne, que sí se pueden repetir al elegirlos a mano).
Uso: v31c.py ENTRADA_V31B.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31b:' in src and 'v31c:' not in src and 'Lan_Reg' not in src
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


cambia_en('Ent_Libre', """                if i != p and Hero_Locked[i] and Hero_Choice[i] == k then
                    set libre = false
                endif""", """                // v31c: fijada por otro o señalada por otro jugador en la partida (se la queda al entrar).
                if i != p and Hero_Choice[i] == k and (Hero_Locked[i] or (i < 8 and GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING)) then
                    set libre = false
                endif""")

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31c listo')
