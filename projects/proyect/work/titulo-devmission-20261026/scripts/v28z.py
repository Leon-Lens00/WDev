#!/usr/bin/env python3
"""v28z (01/12/2026), sobre v28y. Leon: "la pasiva de radio tambien apoyara a la R, tendra la posibilidad de que la R
venga desde un inico con 2 aviones mas que se encontraran orbitando el area, primero a poca distancia y con el tiempo
se iran expandiendo mas o separando mientras orbitan, este par durara hasta que termine el par de aviones de la que va
en X", "el fenix en la parte de mvp necesita una subida" y "el soldado tener su movimiento de stand en el portrait de
la seleccion, no tiene talk pero estara siempre con stand, CD de todas las habilidades activables subiran a un 35%".

- Apoyo por radio (47) también en la R: 30 % de 2 aviones más (tipo Ink 23) desde el inicio, opuestos, orbitando el
  punto a 600/s; el radio pasa de 300 a 1300 en 6,3 s (lo que dura el par en X) y sueltan una bomba cada 0,24 s.
- MVP: el modelo del Fénix (hMfF) se coloca 70 más arriba en los dos cuadros (Mvp_Sube).
- Selección: el retrato del Soldado es animado con su Stand (retrato_soldado_v28z.cjs); sin habla (Hero_Say no lo
  cambia de secuencia).
- Recargas de Q W E R del Soldado ×1,35 (objetos_v28z.py) y sus textos del panel.
Uso: v28z.py ENTRADA_V28Y.j SALIDA.j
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


assert 'v28y' in src and 'v28z' not in src and 'Sld_PasoOrbita' not in src

# ---------------------------------------------------------------- MVP: Fénix más arriba
antes_funcion('Punt_Hud', '''// v28z: subida del modelo en el cuadro del MVP (el del Fénix quedaba bajo el borde).
function Mvp_Sube takes unit u returns real
    if GetUnitTypeId(u) == 'hMfF' then
        return 70.
    endif
    return 0.
endfunction
''')
cambia_en('Punt_Hud', '''MVP_MOD_X, 362.0 + dy, MVP_MOD_RANGO)''', '''MVP_MOD_X, 362.0 + dy - Mvp_Sube(Mvp_Mod[p * 2]), MVP_MOD_RANGO)''')
cambia_en('Punt_Hud', '''MVP_MOD_X, 594.0 + dy, MVP_MOD_RANGO)''', '''MVP_MOD_X, 594.0 + dy - Mvp_Sube(Mvp_Mod[p * 2 + 1]), MVP_MOD_RANGO)''')

# ---------------------------------------------------------------- selección: el Soldado sólo tiene Stand
cambia_en('Hero_Say', '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 or Hero_Choice[p] == 4 or Hero_Choice[p] == 5 then''',
          '''        elseif Hero_Choice[p] == 2 or Hero_Choice[p] == 3 or Hero_Choice[p] == 4 then
            // v28z: el Soldado (5) no tiene habla: sigue en Stand.''')

# ---------------------------------------------------------------- recargas ×1,35 en el panel
for k, viejo, nuevo, veces in [(327, '9,75', '13,16', 1), (335, '14,62', '19,74', 1), (343, '14,62', '19,74', 1),
                                (351, '27', '36,45', 2)]:
    cambia('    set Hab_L[%d] = "|cff808080Recarga %s s, sin maná.|r"\n' % (k, viejo),
           '    set Hab_L[%d] = "|cff808080Recarga %s s, sin maná.|r"\n' % (k, nuevo), veces)

# ---------------------------------------------------------------- Apoyo por radio en la R
cambia('''    set Cua_Des[47] = "Pasiva: tu Q, W o E a veces|nsale doble."''',
       '''    set Cua_Des[47] = "Pasiva: tu Q, W, E o R a veces|nllega con apoyo."''')
LINEAS = ['Al lanzar Q, W, E o R, 30 % de apoyo:', 'Q otros 6 obuses, W otra torreta,', 'E otro círculo de bombardeo al lado;',
          'R 2 aviones más que orbitan el punto', 'y se van abriendo mientras bombardean.', '', '', '']
assert len(LINEAS) == 8 and all(len(l) <= 42 for l in LINEAS)
VIEJAS = ['Al lanzar Q, W o E, 30 % de que salga', 'doble: otros 6 obuses, otra torreta', 'u otro círculo de bombardeo al lado.',
          '', '', '', '', '']
cambia(''.join('    set Hab_L[%d] = "%s"\n' % (376 + l, s) for l, s in enumerate(VIEJAS)),
       '    // v28z: también la R.\n' + ''.join('    set Hab_L[%d] = "%s"\n' % (376 + l, s) for l, s in enumerate(LINEAS)))
cambia_en('Ink_Tick', '''        elseif t >= 11 and t <= 22 then''', '''        elseif t >= 11 and t <= 23 then
            // v28z: hasta 23 (aviones en órbita).''')
cambia_en('Sld_Paso', '''    elseif t == 22 then
        return Sld_PasoCohete(i)
    endif''', '''    elseif t == 22 then
        return Sld_PasoCohete(i)
    elseif t == 23 then
        return Sld_PasoOrbita(i)
    endif''')
antes_funcion('Sld_Paso', r'''// v28z: avión de apoyo en órbita alrededor de (Ink_X, Ink_Y): ángulo en Ink_A, 600/s; radio de 300 a 1300 en 210
// pasos (6,3 s, hasta que acaba el par en X de la R); una bomba cada 8 pasos donde esté (700 a 320, como la R).
function Sld_PasoOrbita takes integer i returns boolean
    local real r = 300. + 1000. * I2R(Ink_K[i]) / 210.
    local real x
    local real y
    if Ink_K[i] >= 210 then
        call SetUnitScale(Ink_U[i], 0., 0., 0.)
        return true
    endif
    set Ink_A[i] = Ink_A[i] + 18. / r
    set x = Ink_X[i] + r * Cos(Ink_A[i])
    set y = Ink_Y[i] + r * Sin(Ink_A[i])
    call SetUnitX(Ink_U[i], x)
    call SetUnitY(Ink_U[i], y)
    call SetUnitFacing(Ink_U[i], (Ink_A[i] + bj_PI / 2.) * bj_RADTODEG)
    if ModuloInteger(Ink_K[i], 8) == 0 then
        set Cop_Fac = Ink_Fac[i]
        set Cop_AFac = Ink_AFac[i]
        call Sld_Caida(Ink_P[i], x, y, 700., 20, 700., 320., 1)
    endif
    return false
endfunction
''')
cambia_en('Sld_Radio', '''    if t == 1 then
        call Ink_Nueva(18, p, Cop_PX, Cop_PY)
        return
    endif''', '''    if t == 1 then
        call Ink_Nueva(18, p, Cop_PX, Cop_PY)
        return
    endif
    // v28z: R, 2 aviones opuestos que orbitan el punto abriéndose.
    if t == 4 then
        set k = 0
        loop
            exitwhen k > 1
            set i = Ink_Nueva(23, p, Cop_PX, Cop_PY)
            if i >= 0 then
                set Ink_A[i] = Cop_LA + I2R(k) * bj_PI
                set x = Cop_PX + 300. * Cos(Ink_A[i])
                set y = Cop_PY + 300. * Sin(Ink_A[i])
                set Ink_U[i] = Fnx_Dumi(x, y, 700., 2.5)
                call SetUnitFacing(Ink_U[i], (Ink_A[i] + bj_PI / 2.) * bj_RADTODEG)
                set Ink_E[i] = AddSpecialEffectTarget("Units\\\\Human\\\\Gyrocopter\\\\Gyrocopter.mdl", Ink_U[i], "origin")
            endif
            set k = k + 1
        endloop
        return
    endif''')
cambia_en('Sld_Radio', '''    local integer i
''', '''    local integer i
    local integer k
''')
cambia_en('Sld_BotR', '''        set k = k + 1
    endloop
    call Ink_Arrancar()''', '''        set k = k + 1
    endloop
    // v28z: Apoyo por radio también en la R.
    call Sld_Radio(p, 4)
    call Ink_Arrancar()''')

src = src.replace('\n', '\r\n')
assert src.count('v28z') >= 7, src.count('v28z')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v28z listo')
