#!/usr/bin/env python3
"""v26r (27/11/2026), sobre v26q: la cámara de cada jugador se calibra sola al abrirse el panel de diálogo.

Leon: "al momento de entrar al mapa salia descuadrado el cuadro de dialogo, asi que aplique -calibrar en ambos y se
soluciono, colocarias calibracion a cada jugador al abrir el panel?".
Causa: ConversationUI___Montar ya calibraba a los 0,10 s, pero desde v26q las cámaras de los demás aún van hacia el
héroe del primer jugador en ese momento, y la altura medida sale mal. Aquí Dlg_Abrir (1,5 s después) repite la misma
calibración que -calibrar para todos (ConversationUI___CalibrateCamera) a los 0,05 s y otra vez a los 0,50 s.
Uso: v26r.py ENTRADA_V26Q.j SALIDA.j   (normal, intro-original, prueba, lan o jugadores)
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


cambia('''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
''', '''function Dlg_Abrir takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v26r: calibrar la cámara de todos al abrir el panel, ya quietas sobre el héroe del primer jugador (como -calibrar).
    call TimerStart(CreateTimer(), 0.05, false, function ConversationUI___CalibrateCamera)
    call TimerStart(CreateTimer(), 0.50, false, function ConversationUI___CalibrateCamera)
''')
var = ''
if 'call Reg("inicio v26q-prueba")' in src:
    cambia('call PreloadGenEnd("lat\\\\v26q-1.txt")', 'call PreloadGenEnd("lat\\\\v26r-1.txt")')
    cambia('call Reg("inicio v26q-prueba")', 'call Reg("inicio v26r-prueba")')
    var = '(prueba)'
elif 'call Reg("inicio v26q-lan")' in src:
    cambia('"lat\\\\v26q-lan-j"', '"lat\\\\v26r-lan-j"')
    cambia('call Reg("inicio v26q-lan")', 'call Reg("inicio v26r-lan")')
    var = '(lan)'
else:
    assert 'function Reg takes string s returns nothing' not in src
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26r: calibración al abrir el diálogo', var)
