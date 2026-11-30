#!/usr/bin/env python3
"""v26q (27/11/2026), sobre v26p: el panel de diálogo lo ven todos los jugadores.

Leon: "el cuadro de dialogo debe mostrarse para todos los jugadores, pero solo el jugador rojo puede hacer pasar la
conversacion con esc, en la de ahora no se muestra para los otros jugadores, ademas de que si el jugador azul ejemplo
se poner cerca del rojo puede llegar a ver su panel de dialogo".
Causa: el panel (unidades y texttags en el mundo) se proyecta con la cámara del primer jugador (Game_First), que sigue
a su héroe; las cámaras de los demás siguen a sus héroes, así que el panel queda fuera de su vista, o a un lado y
deformado si están cerca. Aquí, mientras hay diálogo (llegada o epílogo), todas las cámaras siguen al héroe del primer
jugador con la misma orientación: todos ven el panel igual. Al cerrarse, cada cámara vuelve a su héroe.
ESC ya era sólo del primer jugador (v24l, ConversationUI___Key); no cambia.
Uso: v26q.py ENTRADA_V26P.j SALIDA.j   (normal, intro-original, prueba, lan o jugadores)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''            set cam=Game_Cam[p]
            set u=Game_Hero[p]
            if GetUnitTypeId(u) != 0 then
''', '''            set cam=Game_Cam[p]
            set u=Game_Hero[p]
            // v26q: con el diálogo abierto, todas las cámaras siguen al héroe del primer jugador (el que lo pasa con
            // ESC); el panel se proyecta con su cámara y así lo ven todos igual.
            if ( Dlg_Espera or ConversationUI___Active ) and Game_First >= 0 then
                if GetUnitTypeId(Game_Hero[Game_First]) != 0 then
                    set u=Game_Hero[Game_First]
                endif
            endif
            if GetUnitTypeId(u) != 0 then
''')
var = ''
if 'call Reg("inicio v26p-prueba")' in src:
    cambia('call PreloadGenEnd("lat\\\\v26p-1.txt")', 'call PreloadGenEnd("lat\\\\v26q-1.txt")')
    cambia('call Reg("inicio v26p-prueba")', 'call Reg("inicio v26q-prueba")')
    var = '(prueba)'
elif 'call Reg("inicio v26p-lan")' in src:
    cambia('"lat\\\\v26p-lan-j"', '"lat\\\\v26q-lan-j"')
    cambia('call Reg("inicio v26p-lan")', 'call Reg("inicio v26q-lan")')
    var = '(lan)'
else:
    assert 'function Reg takes string s returns nothing' not in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26q: diálogo visible para todos', var)
