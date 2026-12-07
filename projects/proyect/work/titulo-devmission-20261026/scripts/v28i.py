#!/usr/bin/env python3
"""v28i (30/11/2026), sobre v28h. Leon: "Si hay posibilidad de hacer el rayo más ancho y grande quedaría genial".
- Rayo del cielo de los espíritus de W: nuevo rayo SRAW (LightningData.slk: DrainManaLightning.blp, ancho 110; SRAY
  tiene 40) desde 2400 de altura (antes 1600). Pequeños: 3 haces en un círculo de 20; grande: 6 haces en 45 (antes 2
  haces SRAY separados 12). Los haces extra usan Fnx_HL de la pieza (libres en el tipo 2) y se apagan igual.
Uso: v28i.py ENTRADA_V28H.j SALIDA.j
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


assert 'Fnx_CieloRayos' not in src and '"SRAW"' not in src
f = funcion('Fnx_PasoBola')
src = src.replace(f, U(r'''// v28i: rayo del cielo ancho (SRAW) y alto: 3 haces (pequeño) o 6 (grande) en círculo, en L, L2 y HL de la pieza.
function Fnx_CieloRayos takes integer i, real x, real y, real z returns nothing
    local integer n = 3
    local real r = 20.
    local integer j = 0
    local real a
    local lightning l
    if Fnx_M[i] == 2 then
        set n = 6
        set r = 45.
    endif
    loop
        exitwhen j >= n
        set a = I2R(j) * 2. * bj_PI / I2R(n)
        set l = AddLightningEx("SRAW", true, x + r * Cos(a), y + r * Sin(a), z + 2400., x + r * Cos(a), y + r * Sin(a), z)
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
function Fnx_CieloColor takes integer i, real a returns nothing
    local integer j = 0
    if Fnx_L[i] != null then
        call SetLightningColor(Fnx_L[i], 1., 1., 1., a)
    endif
    if Fnx_L2[i] != null then
        call SetLightningColor(Fnx_L2[i], 1., 1., 1., a)
    endif
    loop
        exitwhen j >= 4
        if Fnx_HL[i * 4 + j] != null then
            call SetLightningColor(Fnx_HL[i * 4 + j], 1., 1., 1., a)
        endif
        set j = j + 1
    endloop
endfunction
''') + f)
cambia_en('Fnx_PasoBola', '''        set Fnx_L[i] = Fnx_Rayo(x, y, z + 1600., x, y, z)
        set Fnx_L2[i] = Fnx_Rayo(x + 12., y, z + 1600., x + 12., y, z)
''', '''        call Fnx_CieloRayos(i, x, y, z)
''')
cambia_en('Fnx_PasoBola', '''        call SetLightningColor(Fnx_L[i], 1., 1., 1., I2R(100 - k) / 10.)
        call SetLightningColor(Fnx_L2[i], 1., 1., 1., I2R(100 - k) / 10.)
''', '''        call Fnx_CieloColor(i, I2R(100 - k) / 10.)
''')
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28i: j listo')
