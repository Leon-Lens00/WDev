#!/usr/bin/env python3
"""v29b (01/12/2026), sobre v29a. Leon: "la torreta tendra a su alrededor los barriles explosivos, unas 8, con esa
cerramos al pj" (y el retrato con el ángulo del juego, retrato_soldado_v29b.cjs).

- W Torreta centinela (también la doble del Apoyo por radio): 8 barriles explosivos de Toys (TNTBarrel del juego,
  pieza Ink 24) en círculo a 230. Un barril estalla a los 0,06 s de tener un enemigo a 140; al estallar hace 350 a 250
  (EXground2 ×1,5, destello, SldExplota2) y prende los barriles a 250 con 0,06-0,3 s de retardo (cadena como en Toys).
  Al acabar la torreta (20 s) estallan los que queden, escalonados en 0-0,36 s.
Uso: v29b.py ENTRADA_V29A.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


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


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + '\n' + f)


def grad(nombre):
    a, b = (0x96, 0xcd, 0xff), (0xfa, 0xfd, 0xff)
    n = len(nombre)
    out = []
    for k, ch in enumerate(nombre):
        t = 1 - abs((k - (n - 1) / 2) / ((n - 1) / 2)) if n > 1 else 1
        c = ''.join('%02x' % round(a[j] + (b[j] - a[j]) * t) for j in range(3))
        out.append('|cff%s%s|r' % (c, ch))
    return ''.join(out)


assert 'v28z' in src and 'v29b' not in src and 'Sld_PasoBarril' not in src

cambia_en('Ink_Tick', '''        elseif t >= 11 and t <= 23 then''', '''        elseif t >= 11 and t <= 24 then
            // v29b: hasta 24 (barriles).''')
cambia_en('Sld_Paso', '''    elseif t == 23 then
        return Sld_PasoOrbita(i)
    endif''', '''    elseif t == 23 then
        return Sld_PasoOrbita(i)
    elseif t == 24 then
        return Sld_PasoBarril(i)
    endif''')
antes_funcion('Sld_Paso', r'''// v29b: barril explosivo junto a la torreta (Explosive Barrel de Toys). Fase 0 espera un enemigo a 140 o el fin de
// la torreta (667 pasos); fase 1 estalla al llegar al paso Ink_D y prende los barriles propios a 250.
function Sld_PasoBarril takes integer i returns boolean
    local real x = Ink_X[i]
    local real y = Ink_Y[i]
    local real s = Ink_AFac[i]
    local integer j
    if Ink_Fase[i] == 0 then
        if Ink_K[i] >= 667 then
            set Ink_Fase[i] = 1
            set Ink_D[i] = I2R(Ink_K[i] + GetRandomInt(0, 12))
        elseif ModuloInteger(Ink_K[i], 3) == 0 then
            if Sld_Cerca(Ink_P[i], x, y, 140.) != null then
                set Ink_Fase[i] = 1
                set Ink_D[i] = I2R(Ink_K[i] + 2)
            endif
        endif
        return false
    endif
    if I2R(Ink_K[i]) < Ink_D[i] then
        return false
    endif
    call Cop_Opc()
    call Ink_Area(i, x, y, 250., 350.)
    call Sld_Boom('hSk8', x, y, 12., 1.5 * s)
    call Fnx_Efe("war3mapImported\\SldDestello.mdl", x, y, 40., 3. * s, 20)
    call Son_3D("war3mapImported\\SldExplota2.wav", x, y, 100, "SpellsEAX", Player(Ink_P[i]))
    set j = 0
    loop
        exitwhen j >= Ink_N
        if j != i and Ink_T[j] == 24 and Ink_Fase[j] == 0 and Ink_P[j] == Ink_P[i] then
            if (Ink_X[j] - x) * (Ink_X[j] - x) + (Ink_Y[j] - y) * (Ink_Y[j] - y) < 62500. then
                set Ink_Fase[j] = 1
                set Ink_D[j] = I2R(Ink_K[j] + GetRandomInt(2, 10))
            endif
        endif
        set j = j + 1
    endloop
    return true
endfunction
''')
antes_funcion('Sld_Radio', r'''// v29b: 8 barriles en círculo a 230 de la torreta (los que caen fuera del área jugable no se ponen).
function Sld_Barriles takes integer p, real x, real y returns nothing
    local integer k = 0
    local integer i
    local real a
    local real bx
    local real by
    loop
        exitwhen k > 7
        set a = I2R(k) * bj_PI / 4. + GetRandomReal(-0.15, 0.15)
        set bx = x + 230. * Cos(a)
        set by = y + 230. * Sin(a)
        if Cop_Dentro(bx, by) then
            set i = Ink_Nueva(24, p, bx, by)
            if i >= 0 then
                set Ink_U[i] = Fnx_Dumi(bx, by, 0., 1.2)
                call SetUnitFacing(Ink_U[i], GetRandomReal(0., 360.))
                set Ink_E[i] = AddSpecialEffectTarget("Units\\Other\\TNTBarrel\\TNTBarrel.mdl", Ink_U[i], "origin")
            endif
        endif
        set k = k + 1
    endloop
endfunction
''')
cambia_en('Sld_BotW', '''        call Son_3D("war3mapImported\\\\SldTorreta.wav", Cop_PX, Cop_PY, 110, "SpellsEAX", Player(p))
    endif''', '''        call Son_3D("war3mapImported\\\\SldTorreta.wav", Cop_PX, Cop_PY, 110, "SpellsEAX", Player(p))
        // v29b: barriles alrededor.
        call Sld_Barriles(p, Cop_PX, Cop_PY)
    endif''')
cambia_en('Sld_Radio', '''            call Son_3D("war3mapImported\\\\SldTorreta.wav", x, y, 110, "SpellsEAX", Player(p))
        endif''', '''            call Son_3D("war3mapImported\\\\SldTorreta.wav", x, y, 110, "SpellsEAX", Player(p))
            // v29b: la torreta doble también trae sus barriles.
            call Sld_Barriles(p, x, y)
        endif''')
cambia('''    set Hab_L[331] = ""
    set Hab_L[332] = ""
    set Hab_L[333] = ""
''', '''    // v29b: barriles.
    set Hab_L[331] = "La rodean 8 barriles: estallan si llega"
    set Hab_L[332] = "un enemigo (350 a 250), prenden a los"
    set Hab_L[333] = "de al lado y, al final, los que queden."
''')
cambia('''    call Preload("war3mapImported\\\\SldHumo.mdx")
''', '''    call Preload("war3mapImported\\\\SldHumo.mdx")
    // v29b: barril.
    call Preload("Units\\\\Other\\\\TNTBarrel\\\\TNTBarrel.mdx")
''')
src = src.replace('\n', '\r\n')
assert src.count('v29b') >= 6, src.count('v29b')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29b listo')
