#!/usr/bin/env python3
"""v30y (04/12/2026), sobre v30x. Guía del modo viaje (Leon, captura de v30x: celdas de la selección por delante,
corte en el centro, filas montadas y más abajo):
- 9 piezas por página (guia_v30y.py): 4 cuartos a profundidad 300, tiras horizontales a 262, verticales a 250 y el
  cruce a 230; todas más cerca que la selección (399-404) también por distancia real al ojo.
- Medido en la captura: en el título la altura de una pieza sale un 3,7 % mayor y las posiciones verticales
  y = 5,45 + 0,9633·py, x = px - 6. Se piden alto 385 (sale 390) con aspecto exacto 2:1 (ancho 770, sale 753) y
  centros calculados para que la imagen ocupe y 113-893 (la franja vacía de abajo queda bajo la consola).
- Botones a la nueva altura: zonas en (913, 1092, 1270; 802,7).
Uso: v30y.py ENTRADA_V30X.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30x:' in src and 'v30y:' not in src and 'Lan_Reg' not in src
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
// v30y: la página de p sobre la selección (9 piezas, escala local) y sus textos ocultos mientras la lee.
function Guia_Ver takes integer p returns nothing
    local integer j = 1
    local integer k
    local integer i = 0
    local real s
    if not Guia_Hecha or GetLocalPlayer() != Player(p) then
        return
    endif
    loop
        exitwhen j > Guia_N
        set k = 0
        loop
            exitwhen k > 8
            set s = 0.
            if Guia_On[p] and Guia_Pag[p] == j then
                set s = LoadReal(Title_HT, GetHandleId(Guia_U[j * 9 + k]), 1)
            endif
            call SetUnitScale(Guia_U[j * 9 + k], s, s, s)
            set k = k + 1
        endloop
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

function Guia_Pieza takes integer j, integer k, real px, real py, real w, real h, real d returns nothing
    set Guia_U[j * 9 + k] = Title_Pic('uidb', px, py, w, h, d, 'DU00' + j * 256 + k)
    call Title_Show(Guia_U[j * 9 + k], false)
endfunction
''')
reemplaza('Guia_Crear', r'''
// v30y: 7 páginas de 9 piezas (cuartos, tiras que tapan las uniones y el cruce) sobre la selección, y 113-893.
function Guia_Crear takes nothing returns nothing
    local integer j = 1
    local integer p = 0
    if Guia_Hecha then
        return
    endif
    set Guia_Hecha = true
    loop
        exitwhen j > Guia_N
        call Guia_Pieza(j, 0, 590., 314.1, 770., 385., 300.)
        call Guia_Pieza(j, 1, 1342., 314.1, 770., 385., 300.)
        call Guia_Pieza(j, 2, 590., 718.9, 770., 385., 300.)
        call Guia_Pieza(j, 3, 1342., 718.9, 770., 385., 300.)
        call Guia_Pieza(j, 4, 590., 516.5, 770., 96.25, 262.)
        call Guia_Pieza(j, 5, 1342., 516.5, 770., 96.25, 262.)
        call Guia_Pieza(j, 6, 966., 314.1, 96.25, 385., 250.)
        call Guia_Pieza(j, 7, 966., 718.9, 96.25, 385., 250.)
        call Guia_Pieza(j, 8, 966., 516.5, 96.25, 96.25, 230.)
        set j = j + 1
    endloop
    if Guia_Trig == null then
        set Guia_Trig = CreateTrigger()
        call TriggerAddAction(Guia_Trig, function Guia_Accion)
        loop
            exitwhen p > 7
            if Title_Registered[p] then
                call Guia_Pista(p, 913., 802.7, 37)
                call Guia_Pista(p, 1092., 802.7, 38)
                call Guia_Pista(p, 1270., 802.7, 39)
            endif
            set p = p + 1
        endloop
    endif
endfunction
''')
cambia('''    local integer i = 4
    call Guia_Fin()
    loop
        exitwhen i > Guia_N * 4 + 3''', '''    local integer i = 9
    call Guia_Fin()
    loop
        exitwhen i > Guia_N * 9 + 8''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30y listo')
