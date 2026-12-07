#!/usr/bin/env python3
"""v28j (30/11/2026), sobre v28i. Leon: "Así irá más de acuerdo al área que hace danio" (rayo del cielo).
- El rayo del cielo cubre el área en la que quema: un haz en el centro y 5 en anillo.
  Pequeños (quema en 375): SRAW (ancho 110), anillo a 300 → borde ~355.
  Grande (quema en 500): SRAX nuevo (ancho 180), anillo a 430 → borde ~520.
Uso: v28j.py ENTRADA_V28I.j SALIDA.j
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


assert '"SRAX"' not in src
f = funcion('Fnx_CieloRayos')
nueva = r'''// v28i: rayo del cielo ancho y alto; v28j: cubre el área que quema: un haz en el centro y 5 en anillo (pequeño SRAW
// a 300, grande SRAX a 430), en L, L2 y HL de la pieza.
function Fnx_CieloRayos takes integer i, real x, real y, real z returns nothing
    local real r = 300.
    local string c = "SRAW"
    local integer j = 0
    local real a
    local real px
    local real py
    local lightning l
    if Fnx_M[i] == 2 then
        set r = 430.
        set c = "SRAX"
    endif
    loop
        exitwhen j >= 6
        if j == 0 then
            set px = x
            set py = y
        else
            set a = I2R(j - 1) * 2. * bj_PI / 5.
            set px = x + r * Cos(a)
            set py = y + r * Sin(a)
        endif
        set l = AddLightningEx(c, true, px, py, Cop_Z(px, py) + 2400., px, py, Cop_Z(px, py))
        if j == 0 then
            set Fnx_L[i] = l
        elseif j == 1 then
            set Fnx_L2[i] = l
        else
            set Fnx_HL[i * 4 + j - 2] = l
        endif
        set j = j + 1
    endloop
    set l = null
endfunction
'''
src = src.replace(f, U(nueva))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28j: j listo')
