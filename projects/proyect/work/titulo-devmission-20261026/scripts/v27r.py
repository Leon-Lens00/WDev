#!/usr/bin/env python3
"""v27r (29/11/2026), sobre v27r. Selección: quien no confirma no entra con un personaje oculto.

Leon (LAN de v27r): "pasa un error, si no eligen unos jugadores, les toca los jugadores bloqueados ademas de que no
empieza la ronda como no cargar la interfaz".
Causa: Hero_OnHit guarda en Hero_Choice cualquier celda pulsada, también las ocultas desde v25q (Hero_Icon 0, celdas
3-8); al acabar el tiempo, Game_Enter sólo daba el personaje del color a quien tenía Hero_Choice < 0, así que el que
había tocado una oculta sin confirmar entraba con ese personaje (sin kit en Rush).
- Game_Enter: sin confirmar, la celda tocada sólo si vale (Hero_Valida: con icono y, si es de D.O.N, no fijada por
  otro); si no, la del color (Tauren pares, Cairne impares).
Uso: v27r.py ENTRADA_V27Q.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return src[m.start():fin]


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


assert 'Hero_Valida' not in src
antes_funcion('Game_Enter', '''// v27r: la celda k vale para p: tiene personaje (las ocultas desde v25q no tienen icono) y, si es de D.O.N (k >= 2),
// no la fijó ya otro jugador.
function Hero_Valida takes integer p, integer k returns boolean
    local integer i = 0
    if k < 0 or k > 39 then
        return false
    endif
    if Hero_Icon[k] == 0 then
        return false
    endif
    if k >= 2 then
        loop
            exitwhen i > 11
            if i != p and Hero_Locked[i] and Hero_Choice[i] == k then
                return false
            endif
            set i = i + 1
        endloop
    endif
    return true
endfunction

''')
cambia_en('Game_Enter', '''    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and k < 0 then
''', '''    // v27r: quien no confirmó se queda la celda que tocó sólo si vale; si no (oculta, vacía o ya fijada por otro),
    // la de su color, como quien no tocó ninguna (antes entraba con el personaje oculto y la partida no arrancaba).
    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and not Hero_Locked[p] then
        if Hero_Valida(p, k) then
            set Hero_Locked[p] = true
        else
            set k = - 1
        endif
    endif
    if GetPlayerController(Player(p)) == MAP_CONTROL_USER and k < 0 then
''')
var = ''
mm = re.search(r'call Reg\("inicio v27q-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27q-%s")' % var, 'call Reg("inicio v27r-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27q-1.txt")', 'call PreloadGenEnd("lat\\\\v27r-1.txt")'),
             ('"lat\\\\v27q-lan-j"', '"lat\\\\v27r-lan-j"'),
             ('"lat\\\\v27q-registro-j"', '"lat\\\\v27r-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27q-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27q'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27r: selección sin personajes ocultos', var and '(registro %s)' % var)
