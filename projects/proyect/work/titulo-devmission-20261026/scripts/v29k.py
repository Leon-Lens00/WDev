#!/usr/bin/env python3
"""v29k (01/12/2026), sobre v29j: W un 35 % más rápida (18 por paso, antes 13,3) y un 50 % más larga (3000, antes
2000): estalla a los 167 pasos (5 s). Los 5 rayos que cargan cargan hasta entonces y recorren también 3000.
Sólo -prueba: registro lat\\v29k-1.txt.
Uso: v29k.py ENTRADA_V29J.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29j' in src and 'v29k' not in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end()) + len(m.group(1)) + len('endfunction\n') + 1
    return m.start(), fin


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    a, b = funcion(nombre)
    f = src[a:b]
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src[:a] + f.replace(viejo, nuevo) + src[b:]


def cambia(viejo, nuevo):
    global src
    assert src.count(U(viejo)) == 1, viejo
    src = src.replace(U(viejo), U(nuevo))


cambia_en('Ytx_PasoRayo', '''    // v29j: 2000 en 150 pasos (20 % de la velocidad de antes, el doble de recorrido).
    local real d = 2000. * Ink_AFac[i] * RMinBJ(1., I2R(k) / 150.)''',
          '''    // v29j: 2000 en 150 pasos. v29k: 3000 en 167 (+35 % de velocidad, +50 % de recorrido).
    local real d = 3000. * Ink_AFac[i] * RMinBJ(1., I2R(k) / 167.)''')
cambia_en('Ytx_PasoRayo', '''    if k > 150 then
        return k >= 210
    endif''', '''    if k > 167 then
        return k >= 227
    endif''')
cambia_en('Ytx_PasoRayo', '''    if k == 150 then''', '''    if k == 167 then''')
cambia_en('Ytx_PasoRayoB', '''    // v29j: cargan hasta que estalla el principal (paso 150).
    if k <= 150 then
        set s = 0.4 + 1.4 * I2R(k) / 150.
        set d = 100.
    elseif k <= 157 then
        set d = 100. - 140. * SquareRoot(I2R(k - 150) / 7.)
    else
        set d = -40. + 130. * Ink_AFac[i] * I2R(k - 157)
    endif''', '''    // v29j: cargan hasta que estalla el principal (v29k: paso 167).
    if k <= 167 then
        set s = 0.4 + 1.4 * I2R(k) / 167.
        set d = 100.
    elseif k <= 174 then
        set d = 100. - 140. * SquareRoot(I2R(k - 167) / 7.)
    else
        set d = -40. + 130. * Ink_AFac[i] * I2R(k - 174)
    endif''')
cambia_en('Ytx_PasoRayoB', '''    if k == 158 then''', '''    if k == 175 then''')
cambia_en('Ytx_PasoRayoB', '''    if k > 157 then''', '''    if k > 174 then''')
cambia_en('Ytx_PasoRayoB', '''    if d > 1300. * Ink_AFac[i] or''', '''    // v29k: recorren 3000, como el principal (antes 1300).
    if d > 3000. * Ink_AFac[i] or''')

CL = '|cff808080'
JF = '|cff80c0ffEn jefes, congelar o aturdir: la mitad.|r'
L = ['Rayo lento de 3000 (500 y congela 2 s)', 'con muro de picos y 5 fragmentos al',
     'final. Mientras, 5 rayos en abanico', 'crecen donde lo lanzaste; al estallar,',
     'salen con impulso y recorren 3000:', '800 a cada enemigo y congelan 2 s.', JF, CL + 'Recarga 19,74 s, sin maná.|r']
for l, s in enumerate(L):
    assert len(re.sub(r'\|c[0-9a-f]{8}|\|r', '', s)) <= 42, s
    src, n = re.subn(r'(    set Hab_L\[%d\] = )"[^"\n]*"' % (56 * 8 + l), lambda m: m.group(1) + '"' + U(s) + '"', src)
    assert n == 1, l

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29j-1.txt")', 'call PreloadGenEnd("lat\\\\v29k-1.txt")')
    cambia('call Reg("inicio v29j-prueba")', 'call Reg("inicio v29k-prueba")')

src = src.replace('\n', '\r\n')
assert src.count('v29k') >= 3
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29k listo', 'prueba' if PRUEBA else 'normal')
