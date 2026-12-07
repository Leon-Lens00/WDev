#!/usr/bin/env python3
"""v31a (04/12/2026), sobre v30z. La guía crece al abrirse y se encoge al terminar (0,3 s, suavizado), en vez de
aparecer y desaparecer de golpe; modelo corregido (guia_v31a.py: «Siguiente» llevaba a la página 7).
Guia_F[p] (0-1) avanza con un reloj de 0,02 s igual en todos los clientes; Guia_Ver aplica la escala sólo en el
cliente de p.
Uso: v31a.py ENTRADA_V30Z.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v30z:' in src and 'v31a:' not in src and 'Lan_Reg' not in src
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


def cambia_en(nombre, viejo, nuevo, veces=1):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert f.count(viejo) == veces, (nombre, f.count(viejo), viejo[:160])
    src = src.replace(f, f.replace(viejo, nuevo))


def antes_de(nombre, codigo):
    global src
    f = funcion(nombre)
    src = src.replace(f, U(codigo.lstrip('\n')) + '\n' + f)





cambia('integer array Guia_Pag\n', 'integer array Guia_Pag\nreal array Guia_F\ntimer Guia_Reloj = null\n')
cambia_en('Guia_Ver', '''    local real s
''', '''    local real s
    local real f = Guia_F[p]
''')
cambia_en('Guia_Ver', '''        set s = 0.
        if Guia_On[p] and Guia_Pag[p] == j then
            set s = LoadReal(Title_HT, GetHandleId(Guia_U[j * 9]), 1)
        endif''', '''        set s = 0.
        // v31a: la página actual a escala suavizada por Guia_F (crece al abrir, se encoge al terminar).
        if Guia_Pag[p] == j and f > 0. then
            set s = LoadReal(Title_HT, GetHandleId(Guia_U[j * 9]), 1) * f * f * (3. - 2. * f)
        endif''')
antes_de('Guia_Abrir', r'''
// v31a: 0,3 s de crecer o encoger por jugador.
function Guia_Tic takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 7
        if Guia_On[p] and Guia_F[p] < 1. then
            set Guia_F[p] = RMinBJ(1., Guia_F[p] + 0.02 / 0.3)
            call Guia_Ver(p)
        elseif not Guia_On[p] and Guia_F[p] > 0. then
            set Guia_F[p] = RMaxBJ(0., Guia_F[p] - 0.02 / 0.3)
            call Guia_Ver(p)
        endif
        set p = p + 1
    endloop
endfunction
''')
cambia_en('Guia_Abrir', '''            set Guia_Hov[p] = -1
''', '''            set Guia_Hov[p] = -1
            set Guia_F[p] = 0.
''')
cambia_en('Guia_Abrir', '''    call Hero_ClockShow(Hero_Left)
''', '''    call Hero_ClockShow(Hero_Left)
    if Guia_Reloj == null then
        set Guia_Reloj = CreateTimer()
        call TimerStart(Guia_Reloj, 0.02, true, function Guia_Tic)
    endif
''')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31a listo')
