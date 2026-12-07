#!/usr/bin/env python3
"""v32l (05/12/2026): arreglos de la escala 0 de v32k. Sobre v32k.
Leon (captura v32k): «los iconos de indicador de boss se ven grande, el heroe no se ve, en los dialogos, no se ve el
cuadro».
- Hud_Ver/Hud_Oculto: la escala 0 sólo para piezas de interfaz (dueño CAMERA_DUMMY_PLAYER); el resto (héroe) vuelve a
  ShowUnit. El héroe se ocultaba con Hud_Ver (escala 0) y se mostraba con ShowUnit: quedaba invisible.
- Una pieza oculta con ShowUnit también cuenta como oculta, y al mostrarla se le quita.
- Todo ShowUnit posterior a Hud_Ver pasa por Hud_Ver (cuadro de diálogo, retratos, tutorial...): si no, una pieza
  ocultada por escala no volvía (cuadro del diálogo).
- Escala al mostrar: la guardada (Esc_HT; Esc_Pon ahora siempre la guarda en piezas de interfaz: la esfera del jefe
  no la guardaba y salía a escala 1, enorme) o la del objeto (usca del w3u, tabla Hud_EscTipo) o 1.
Uso: v32l.py ENTRADA.j SALIDA.j war3map.w3u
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



sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import struct
from w3b_titulo import parse
_, tab = parse(open(sys.argv[3], 'rb').read())
esc = {}
for t in tab:
    for base, new, mods in t:
        for m in mods:
            if m[0] == b'usca' and new and new != b'\0\0\0\0':
                v = struct.unpack('<f', m[2])[0]
                if abs(v - 1.) > 1e-4:
                    esc[new.decode('latin-1')] = v
assert esc, 'sin escalas de objeto'
lineas = ''.join("    call SaveReal(UI_HT, 3, '%s', %s)\n" % (k, repr(round(v, 5))) for k, v in sorted(esc.items()))

cambia('\nendglobals\n', """
    // v32l: tabla de escalas de objeto (usca) cargada.
    boolean Hud_EscOk = false
endglobals
""")

reemplaza('Hud_Oculto', """function Hud_Oculto takes unit u returns boolean
    local integer h
    // v32l: sólo las piezas de interfaz se ocultan con escala 0; el resto (héroe) con ShowUnit.
    if GetOwningPlayer(u) != CAMERA_DUMMY_PLAYER or IsUnitHidden(u) then
        return IsUnitHidden(u)
    endif
    set h = GetHandleId(u)
    return LoadBoolean(UI_HT, 1, h) and LoadUnitHandle(UI_HT, 2, h) == u
endfunction

// v32l: escalas de objeto (usca) de los tipos con escala distinta de 1, para devolver una pieza a su tamaño.
function Hud_EscTipo takes nothing returns nothing
""" + lineas + """    set Hud_EscOk = true
endfunction

function Hud_Escala takes unit u, integer h returns nothing
    local integer t
    if LoadUnitHandle(Esc_HT, h, 0) == u then
        call SetUnitScale(u, LoadReal(Esc_HT, h, 1), LoadReal(Esc_HT, h, 2), LoadReal(Esc_HT, h, 3))
        return
    endif
    if not Hud_EscOk then
        call ExecuteFunc("Hud_EscTipo")
    endif
    set t = GetUnitTypeId(u)
    if HaveSavedReal(UI_HT, 3, t) then
        call SetUnitScale(u, LoadReal(UI_HT, 3, t), LoadReal(UI_HT, 3, t), LoadReal(UI_HT, 3, t))
    else
        call SetUnitScale(u, 1., 1., 1.)
    endif
endfunction
""")
F = 'Hud_Ver'
cambia_en(F, """        call SaveBoolean(UI_HT, 1, h, false)
        if LoadUnitHandle(Esc_HT, h, 0) == u then
            call SetUnitScale(u, LoadReal(Esc_HT, h, 1), LoadReal(Esc_HT, h, 2), LoadReal(Esc_HT, h, 3))
        else
            call SetUnitScale(u, 1., 1., 1.)
        endif
""", """        if IsUnitHidden(u) then
            call ShowUnit(u, true)
        endif
        if GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER and LoadBoolean(UI_HT, 1, h) then
            call SaveBoolean(UI_HT, 1, h, false)
            call Hud_Escala(u, h)
        endif
""")
cambia_en(F, """        call SaveUnitHandle(UI_HT, 2, h, u)
        call SaveBoolean(UI_HT, 1, h, true)
        call SetUnitScale(u, 0., 0., 0.)
""", """        if GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER then
            call SaveUnitHandle(UI_HT, 2, h, u)
            call SaveBoolean(UI_HT, 1, h, true)
            call SetUnitScale(u, 0., 0., 0.)
        else
            call ShowUnit(u, false)
        endif
""")
cambia_en('Esc_Pon', """    if HaveSavedHandle(Esc_HT, h, 0) then
        call SaveReal(Esc_HT, h, 1, x)""", """    // v32l: las piezas de interfaz siempre la guardan (Hud_Ver la devuelve al mostrarlas).
    if HaveSavedHandle(Esc_HT, h, 0) or GetOwningPlayer(u) == CAMERA_DUMMY_PLAYER then
        call SaveUnitHandle(Esc_HT, h, 0, u)
        call SaveReal(Esc_HT, h, 1, x)""")

# Todo ShowUnit posterior a Hud_Ver pasa por Hud_Ver.
m = cuerpo('Hud_Ver')
cola = src[m.end():]
n = len(re.findall(r'\bcall ShowUnit\(', cola))
cola = re.sub(r'\bcall ShowUnit\(', 'call Hud_Ver(', cola)
src = src[:m.end()] + cola
print('ShowUnit -> Hud_Ver:', n, '; escalas de objeto:', len(esc))
open(sys.argv[2], 'w', encoding='latin-1', newline='').write(src)
print('v32l ok')
