#!/usr/bin/env python3
"""v26o (27/11/2026), sobre v26n: el Refuerzo del golem vuelve a dar sus mejoras al azar y, además, +10 de vida máxima.

Leon: "en el refuerzo de golem, ese refuerzo de vida era un adicional, asi que seran mejoras aleatorias y refuerzo de
vida permanen de +10".
Uso: v26o.py ENTRADA_V26N.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
prueba = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('''    // v26n: +10 de vida máxima para siempre (antes 4 cartas con RefP_Jug).
    if Game_Hero[p] != null and UnitAlive(Game_Hero[p]) then
''', '''    // v26o: las 4 mejoras al azar de siempre (RefP_Jug) y, además, +10 de vida máxima para siempre (v26n).
    set Premio_P = p
    call ExecuteFunc("RefP_Jug")
    if Game_Hero[p] != null and UnitAlive(Game_Hero[p]) then
''')
cambia('"REFUERZO DE VIDA", 0.036)', '"REFUERZO DE MEJORAS Y VIDA", 0.036)')
cambia('"ESC en la tienda: +10 de vida · " + I2S(Ref_Resta) + " s"',
       '"ESC en la tienda: mejoras y +10 de vida · " + I2S(Ref_Resta) + " s"')
cambia('    set Premio_Tit = "Refuerzo de mejoras"\n', '    set Premio_Tit = "Refuerzo de mejoras · +10 de vida"\n')
if prueba:
    cambia('call PreloadGenEnd("lat\\\\v26n-1.txt")', 'call PreloadGenEnd("lat\\\\v26o-1.txt")')
    cambia('call Reg("inicio v26n-prueba")', 'call Reg("inicio v26o-prueba")')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v26o: Refuerzo con mejoras y +10 de vida', '(prueba)' if prueba else '')
