#!/usr/bin/env python3
"""v32m (05/12/2026): fuera la Costa del Caribe (6) y la plantilla Zandalari, selva (7) y templo (8). Sobre v32l.
Leon: "quitemos esos terrenos y sus decorados del mapa". Terreno, decorado, objetos e imports: terreno_v32m.py.
- Rush: 0 1 2 3 4 5 (antes 0 1 2 3 6 4 5 7 8); el Campo de Yetix (5) es el mapa final (Esc_Final).
- El código de tiendas, puntos, razas y diálogos de 6, 7 y 8 queda sin uso; el epílogo sigue en el tercer juego.
Uso: v32m.py ENTRADA.j SALIDA.j
"""
import re, sys
src = open(sys.argv[1], encoding='latin-1').read()


def u(t):
    return t.encode('utf-8').decode('latin-1')


def cambia(v, n, veces=1):
    global src
    v, n = u(v), u(n)
    assert src.count(v) == veces, (src.count(v), v[:160])
    src = src.replace(v, n)


def cuerpo(nombre):
    m = re.search(r'^function %s takes.*?^endfunction\n' % nombre, src, re.M | re.S)
    assert m, nombre
    return m


def cambia_en(fun, v, n, veces=1):
    global src
    v, n = u(v), u(n)
    m = cuerpo(fun)
    t = m.group(0)
    assert t.count(v) == veces, (fun, t.count(v), v[:160])
    src = src[:m.start()] + t.replace(v, n) + src[m.end():]


def reemplaza(fun, nuevo):
    global src
    nuevo = u(nuevo)
    m = cuerpo(fun)
    src = src[:m.start()] + nuevo + src[m.end():]




F = 'Etapa_Montar'
cambia_en(F, """    if Esc_Elegido == 3 then
        set Esc_Elegido = 6
    elseif Esc_Elegido == 6 then
        set Esc_Elegido = 4
    // v26m: tras el campo de Yetix (5), la selva (7) y el templo Zandalari (8), el final.
    elseif Esc_Elegido == 5 then
        set Esc_Elegido = 7
    else
        set Esc_Elegido = IMinBJ(8, Esc_Elegido + 1)
    endif
    set e = Esc_Elegido
    set Esc_Final = e == 8
""", """    // v32m: sin el Caribe ni Zandalari: 0 1 2 3 4 5; el campo de Yetix (5) es el final.
    set Esc_Elegido = IMinBJ(5, Esc_Elegido + 1)
    set e = Esc_Elegido
    set Esc_Final = e == 5
""")
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32m ok')
