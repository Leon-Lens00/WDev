#!/usr/bin/env python3
"""v31m (05/12/2026), sobre v31l: SetUnitAnimationByIndex no pasaba de 255, así que el jefe (202-302) y el héroe (303-403)
se quedaban con un número viejo. Ahora hay dos modelos de 202 secuencias (barras_v31m.py): 'ubrc' común/élite y 'ubrj'
jefe/héroe. Cada barra de enemigo tiene las dos piezas y enseña la que toca. Voladores (UNIT_TYPE_FLYING): +120 de altura.
Uso: v31m.py ENTRADA_V31L.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31l:' in src and 'v31m:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia('unit array Barras_BU\n', 'unit array Barras_BU\n// v31m: pieza de jefe (modelo BarraJ) por barra de enemigo.\nunit array Barras_BJ\n')
cambia('''function Barras_Pieza takes nothing returns unit
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, 'ubrc', 0., 0., 0.)''', '''function Barras_Pieza takes nothing returns unit
    return Barras_PiezaDe('ubrc')
endfunction

// v31m: 'ubrc' común (0-100) / élite (101-201); 'ubrj' jefe (0-100) / héroe (101-201).
function Barras_PiezaDe takes integer id returns unit
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, id, 0., 0., 0.)''')
# Barras_PiezaDe must precede Barras_Pieza: swap by moving the wrapper after
m = re.search(r"function Barras_Pieza takes nothing returns unit\n    return Barras_PiezaDe\('ubrc'\)\nendfunction\n\n", src)
wrapper = m.group(0); src = src.replace(wrapper, '', 1)
m = re.search(r"// v31m: 'ubrc' com.*?^endfunction\n", src, re.S | re.M)
src = src.replace(m.group(0), m.group(0) + '\n' + wrapper, 1)
cambia('''    if Barras_BU[i] != null then
        call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
    endif
''', '''    if Barras_BU[i] != null then
        call SetUnitVertexColor(Barras_BU[i], 255, 255, 255, 0)
        call SetUnitVertexColor(Barras_BJ[i], 255, 255, 255, 0)
    endif
''')
cambia('''                set n = Barras_Clase(u) * 101 + IMinBJ(100, Barras_Porcentaje(u))
                if n != Barras_Pct[i] then
                    set Barras_Pct[i] = n
                    call SetUnitAnimationByIndex(Barras_BU[i], n)
                endif
                call Barras_Poner(Barras_BU[i], u, 130. + LoadReal(Barras_HT, 1, GetUnitTypeId(u)) + GetUnitFlyHeight(u), Barras_Visible(u))
''', '''                set n = Barras_Clase(u) * 101 + IMinBJ(100, Barras_Porcentaje(u))
                // v31m: el jefe usa la pieza BarraJ (secuencias 0-100); común y élite la BarraC (0-201).
                if n != Barras_Pct[i] then
                    set Barras_Pct[i] = n
                    if n >= 202 then
                        call SetUnitAnimationByIndex(Barras_BJ[i], n - 202)
                    else
                        call SetUnitAnimationByIndex(Barras_BU[i], n)
                    endif
                endif
                set z = 130. + LoadReal(Barras_HT, 1, GetUnitTypeId(u)) + GetUnitFlyHeight(u)
                if IsUnitType(u, UNIT_TYPE_FLYING) then
                    set z = z + 120.
                endif
                call Barras_Poner(Barras_BU[i], u, z, n < 202 and Barras_Visible(u))
                call Barras_Poner(Barras_BJ[i], u, z, n >= 202 and Barras_Visible(u))
''')
f = re.search(r'^function Barras_Enemigos takes nothing returns nothing\n', src, re.M)
src = src[:f.end()] + '    local real z\n' + src[f.end():]
cambia('''        set Barras_BU[i] = Barras_Pieza()
''', '''        set Barras_BU[i] = Barras_Pieza()
        set Barras_BJ[i] = Barras_PiezaDe('ubrj')
''')
cambia('''                    set Barras_HB[p] = Barras_Pieza()''', '''                    set Barras_HB[p] = Barras_PiezaDe('ubrj')''')
cambia('call SetUnitAnimationByIndex(Barras_HB[p], 303 + e)', 'call SetUnitAnimationByIndex(Barras_HB[p], 101 + e)', 2)
src = src.replace('globals\n', 'globals\n// v31m: dos modelos de barras (índice de animación hasta 255) y voladores más altos.\n', 1)
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31m listo')
