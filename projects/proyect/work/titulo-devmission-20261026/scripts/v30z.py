#!/usr/bin/env python3
"""v30z (04/12/2026), sobre v30y. Guía con un modelo por página (Leon: idea del HD Loading Screen, y marco):
- Una unidad 'uidq' (GuiaPagina.mdx, guia_v30z.py) por página, opaca, a profundidad 396 (delante de las celdas
  399-404 y detrás de las zonas de clic, 392); su secuencia j-1 enseña la página j.
- Pantalla: 1500x750 en x 210-1710, y 62-812 (cámara del título medida en v30x: y = 5,45 + 0,9633·py,
  x = px - 6). Botones de la textura en (916,2 / 1084,7 / 1253,1; 743).
Uso: v30z.py ENTRADA_V30Y.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30y:' in src and 'v30z:' not in src and 'Lan_Reg' not in src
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




reemplaza('Guia_Ver', r'''
// v30z: la página de p (una unidad por página) sobre la selección y sus textos ocultos mientras la lee.
function Guia_Ver takes integer p returns nothing
    local integer j = 1
    local integer i = 0
    local real s
    if not Guia_Hecha or GetLocalPlayer() != Player(p) then
        return
    endif
    loop
        exitwhen j > Guia_N
        set s = 0.
        if Guia_On[p] and Guia_Pag[p] == j then
            set s = LoadReal(Title_HT, GetHandleId(Guia_U[j * 9]), 1)
        endif
        call SetUnitScale(Guia_U[j * 9], s, s, s)
        set j = j + 1
    endloop
    loop
        exitwhen i >= Tx_N
        if Tx_T[i] != null then
            call SetTextTagVisibility(Tx_T[i], Tx_On[i] and not Guia_On[p])
        endif
        set i = i + 1
    endloop
    if Clock_Tag != null then
        call SetTextTagVisibility(Clock_Tag, Clock_Last >= 0 and Clock_F > 0.04 and not Guia_On[p])
    endif
endfunction
''')
reemplaza('Guia_Pieza', r'''
// v30z: página j = una unidad 'uidq' (malla 100 de alto) a 1500x750 px en pantalla, centrada en (960, 437).
function Guia_Pieza takes integer j returns nothing
    local real d = 396.
    local unit u = CreateUnit(CAMERA_DUMMY_PLAYER, 'uidq', Title_WX(447.99, d), Title_WY(966., d), 0.)
    call SaveInteger(Title_HT, GetHandleId(u), 0, j - 1)
    call SaveReal(Title_HT, GetHandleId(u), 1, 750. / (0.9633 * 1.0296) * (0.302 / 387.73819261) * d / 100.)
    call SaveReal(Title_HT, GetHandleId(u), 2, d)
    call UnitAddAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitRemoveAbility(u, s__Interface_DESTROYER_FORM_ID)
    call UnitAddAbility(u, s__Interface_LOCUST_ID)
    call UnitRemoveAbility(u, s__Interface_LOCUST_ID)
    call Title_Height(u)
    call SetUnitAnimationByIndex(u, j - 1)
    call SetUnitScale(u, 0., 0., 0.)
    set Guia_U[j * 9] = u
    set u = null
endfunction
''')
cambia('''        call Guia_Pieza(j, 0, 590., 314.1, 770., 385., 300.)
        call Guia_Pieza(j, 1, 1342., 314.1, 770., 385., 300.)
        call Guia_Pieza(j, 2, 590., 718.9, 770., 385., 300.)
        call Guia_Pieza(j, 3, 1342., 718.9, 770., 385., 300.)
        call Guia_Pieza(j, 4, 590., 516.5, 770., 96.25, 262.)
        call Guia_Pieza(j, 5, 1342., 516.5, 770., 96.25, 262.)
        call Guia_Pieza(j, 6, 966., 314.1, 96.25, 385., 250.)
        call Guia_Pieza(j, 7, 966., 718.9, 96.25, 385., 250.)
        call Guia_Pieza(j, 8, 966., 516.5, 96.25, 96.25, 230.)''', '''        call Guia_Pieza(j)''')
cambia('''                call Guia_Pista(p, 913., 802.7, 37)
                call Guia_Pista(p, 1092., 802.7, 38)
                call Guia_Pista(p, 1270., 802.7, 39)''', '''                call Guia_Pista(p, 916.2, 743., 37)
                call Guia_Pista(p, 1084.7, 743., 38)
                call Guia_Pista(p, 1253.1, 743., 39)''')
cambia('// v30y: 7 páginas de 9 piezas (cuartos, tiras que tapan las uniones y el cruce) sobre la selección, y 113-893.',
       '// v30z: 7 páginas, una unidad cada una, sobre la selección.')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30z listo')
