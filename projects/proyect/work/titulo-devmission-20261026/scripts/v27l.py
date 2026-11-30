#!/usr/bin/env python3
"""v27l (29/11/2026), sobre v27k. Ivan y jefes a mitad de wave (Leon, tras jugar v27k).

Leon: "la W debe ser con punto cast como la Q y el intervalo entre crecimiento debe ser de 1 segundo, la R tambien
aplicara la nueva E durante su carga de 10 seg, adicional la unidades que arratra no debe hacerlas atravesar cosas ya
que en el momento del arrastre les hacia atravezar arboles y otros / otro los jefes saldra ahora a mitad de la oleada en
lugar al dejar 0 enemigos [...] Ivan tambien tendra las pasivas de ejecutar cualquiera de su Q W E R mediante sus
ataques, algo unico en el".

- W: a punto (Ncl2 2 en objetos_v27l.py); las 5 novas cada 1 s (antes 0,4 s).
- R: durante la carga lanza la E (Fénix) desde la copia a puntos del área a los 2,1, 4,5 y 6,9 s, al 30 %.
- Arrastre (Cop_Atraer), empujes (Emp_*) y tirones (Cop_oTirar): las unidades de tierra sólo pasan por donde cabe un
  objeto (IsTerrainWalkable: árboles, doodads y bordes); antes sólo se miraba el terreno. Vale también para Cairne y
  el Tauren. Las voladoras siguen pasando.
- Pasiva de Ivan (con la Chispa arcana): cada golpe que la dispara puede lanzar, como mucho cada 3 s, su Q, W o E al
  50 % sobre el blanco; con la R lista (una cada 30 s) hay 1 de 4 de que sea la R al 50 %.
- Rush: los dos jefes de la wave salen con la mitad de los comunes de la wave muertos (antes con todos).
Uso: v27l.py ENTRADA_V27K.j SALIDA.j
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


def cambia_en(nombre, viejo, nuevo):
    global src
    f = funcion(nombre)
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(f) == 1 and f.count(viejo) == 1, (nombre, f.count(viejo), viejo[:120])
    src = src.replace(f, f.replace(viejo, nuevo))


def reemplaza_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto))


def antes_funcion(nombre, texto):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1
    src = src.replace(f, U(texto) + f)


for n in ('Ivl_M', 'Ivo_M', 'Ivp_T', 'Ivn_Proc', 'Ivn_FenixEn', 'Ivn_OcasoEn'):
    assert n not in src, n
assert src.index('function IsTerrainWalkable takes') < src.index('function Cop_Atraer takes')

cambia('\ntimer Ivf_Reloj = null\n', '''
timer Ivf_Reloj = null
// v27l: multiplicador de cada copia lanzada y de cada carga de la R; relojes de la pasiva de Ivan.
real array Ivl_M
real array Ivo_M
real array Ivp_T
real array Ivp_R
''')

# --- sin atravesar árboles ni doodads ---
cambia_en('Cop_Atraer', '                if not IsTerrainPathable(nx, ny, PATHING_TYPE_WALKABILITY) then\n',
          '                // v27l: por donde cabe un objeto (sin cruzar árboles ni doodads); las voladoras, siempre.\n'
          '                if IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(nx, ny) then\n')
f = funcion('Cop_Area')
viejo = U('                if Cop_oTirar and not IsTerrainPathable(qx, qy, PATHING_TYPE_WALKABILITY) then\n')
assert f.count(viejo) == 1
src = src.replace(f, f.replace(viejo, U('                // v27l: sin cruzar árboles ni doodads.\n'
                                        '                if Cop_oTirar and ( IsUnitType(u, UNIT_TYPE_FLYING) or IsTerrainWalkable(qx, qy) ) then\n')))
viejo = '            if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) or not Cop_Dentro(x, y) then\n                set Emp_K[i] = 0\n'
cambia(viejo, '            // v27l: el empuje se para en árboles y doodads (antes sólo en el terreno).\n'
              '            if ( not IsUnitType(Emp_U[i], UNIT_TYPE_FLYING) and not IsTerrainWalkable(x, y) ) or not Cop_Dentro(x, y) then\n'
              '                set Emp_K[i] = 0\n')

# --- copias lanzadas: multiplicador y W cada 1 s ---
cambia_en('Ivn_LanzaQuitar', '    set Ivl_AFac[i] = Ivl_AFac[j]\n', '    set Ivl_AFac[i] = Ivl_AFac[j]\n    set Ivl_M[i] = Ivl_M[j]\n')
cambia_en('Ivn_LanzaTick', 'call Ivn_QDesde(p, x, y, 900., 1.)', 'call Ivn_QDesde(p, x, y, 900., Ivl_M[i])')
cambia_en('Ivn_LanzaTick', '                    set Ivl_NT[i] = 13\n                    set Ivl_K[i] = 13\n',
          '                    // v27l: novas cada 1 s (33 pasos; antes 13).\n                    set Ivl_NT[i] = 33\n                    set Ivl_K[i] = 33\n')
cambia_en('Ivn_LanzaTick', '            elseif Ivl_K[i] >= 13 then\n                // Cinco novas cada 0,4 s, cada una más grande.\n',
          '            elseif Ivl_K[i] >= 33 then\n                // Cinco novas cada 1 s, cada una más grande.\n')
cambia_en('Ivn_LanzaTick', 'Ivn_WRadio(p, Ivl_N[i]), 150., 1., Ivl_N[i] >= 5)', 'Ivn_WRadio(p, Ivl_N[i]), 150., Ivl_M[i], Ivl_N[i] >= 5)')
cambia('function Ivn_Lanzar takes integer p, integer tipo returns nothing\n',
       'function Ivn_Lanzar takes integer p, integer tipo, real m returns nothing\n')
cambia_en('Ivn_Lanzar', '    set Ivl_AFac[i] = Cop_AFac\n', '    set Ivl_AFac[i] = Cop_AFac\n    set Ivl_M[i] = m\n')
cambia('    call Ivn_Lanzar(p, 1)\n', '    call Ivn_Lanzar(p, 1, 1.)\n')
cambia('    call Ivn_Lanzar(p, 2)\n', '    call Ivn_Lanzar(p, 2, 1.)\n')
reemplaza_funcion('Ivn_OcasoW', '''function Ivn_OcasoW takes integer p, real x, real y, real m returns nothing
    call Ivn_Pieza('hIv8', x, y, 1., 20)
    call Ivn_Nova(p, x, y, 450. + 50. * (Ivn_Tier(p, 108) - 1), 600., m, true)
endfunction
''')

# --- Fénix: el cuerpo aparte (también desde la R y la pasiva) ---
f = funcion('Ivn_Fenix')
a = f.index('    loop\n        exitwhen j >= n or Ivf_Cnt >= 48\n')
b = f.index('    set Cop_Fac = 1.\n    set Cop_AFac = 1.\n    call Cop_Arrancar()\nendfunction\n')
cuerpo = f[a:b]
assert 'set Ivf_Fac[i] = Cop_Fac' in cuerpo and 'Ivf_D[i] = 700. / I2R(n)' in cuerpo
nuevo = U('''// v27l: los fénix desde (Cop_HX, Cop_HY) hacia (Cop_PX, Cop_PY), con m × el factor de la E.
function Ivn_FenixEn takes integer p, real m, boolean gesto returns nothing
    local integer n = 3 + (Ivn_Tier(p, 110) - 1) / 2
    local integer j = 0
    local integer i
    local real a
    local real tx
    local real ty
    local unit u
    set Cop_Fac = Tec_FacAb(p, 'AIq5') * m
    if gesto then
        call Cop_Gesto(p, 'hCpI', "spell", 30)
    endif
''') + cuerpo + U('''    set Cop_Fac = 1.
    set Cop_AFac = 1.
    call Cop_Arrancar()
endfunction
function Ivn_Fenix takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Cop_Punto(150., 1000.)
    call Ivn_FenixEn(p, 1., true)
endfunction
''')
src = src.replace(f, nuevo)

# --- R: cuerpo aparte con multiplicador; Q, W y E dentro ---
f = funcion('Ivn_Ocaso')
viejo_ini = U('''function Ivn_Ocaso takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer s = 0
    local integer i
    local real x
    local real y
    if p < 0 then
        return
    endif
''')
assert f.startswith(viejo_ini)
g = U('''function Ivn_OcasoEn takes integer p, real m returns nothing
    local integer s = 0
    local integer i
    local real x
    local real y
    set Cop_Fac = Tec_FacAb(p, 'AIq4') * m
''') + f[len(viejo_ini):]
v = U('    set Ivo_On[s] = true\n')
assert g.count(v) == 1
g = g.replace(v, v + U('    set Ivo_M[s] = m\n'))
g += U('''function Ivn_Ocaso takes nothing returns nothing
    local integer p = Cop_Inicio()
    if p < 0 then
        return
    endif
    call Ivn_OcasoEn(p, 1.)
endfunction
''')
src = src.replace(f, g)
cambia_en('Ivn_OcasoPaso', 'call Ivn_QDesde(p, x + d * Cos(a), y + d * Sin(a), r, 0.3)',
          'call Ivn_QDesde(p, x + d * Cos(a), y + d * Sin(a), r, 0.3 * Ivo_M[s])')
cambia_en('Ivn_OcasoPaso', 'call Ivn_OcasoW(p, x + d * Cos(a), y + d * Sin(a))',
          'call Ivn_OcasoW(p, x + d * Cos(a), y + d * Sin(a), 0.3 * Ivo_M[s])')
cambia_en('Ivn_OcasoPaso', '    set c = null\nendfunction\n', '''    // v27l: la E (Fénix) también, desde la copia a un punto del área, al 30 %.
    if k == 21 or k == 45 or k == 69 then
        set a = GetRandomReal(0., 2. * bj_PI)
        set d = GetRandomReal(0., 0.5) * r
        set Cop_HX = x
        set Cop_HY = y
        if c != null then
            set Cop_HX = GetUnitX(c)
            set Cop_HY = GetUnitY(c)
        endif
        set Cop_PX = x + d * Cos(a)
        set Cop_PY = y + d * Sin(a)
        if not Cop_Dentro(Cop_PX, Cop_PY) then
            set Cop_PX = x
            set Cop_PY = y
        endif
        set Cop_LA = Atan2(Cop_PY - Cop_HY, Cop_PX - Cop_HX)
        call Ivn_FenixEn(p, 0.3 * Ivo_M[s], false)
    endif
    set c = null
endfunction
''')

# --- pasiva de Ivan: sus golpes lanzan Q, W, E o R ---
antes_funcion('Prc_Golpe', r'''// v27l: pasiva única de Ivan. Desde la Chispa arcana, como mucho cada 3 s: Q, W o E al 50 % sobre el blanco; con la
// R lista (una cada 30 s), 1 de 4 de que sea la R al 50 %.
function Ivn_Proc takes integer p, unit t returns nothing
    local unit h = Game_Hero[p]
    local real ahora = TimerGetElapsed(s__RapidPair_clock)
    local integer r = GetRandomInt(0, 2)
    if h == null or t == null or ahora < Ivp_T[p] then
        set h = null
        return
    endif
    set Ivp_T[p] = ahora + 3.
    set Cop_HX = GetUnitX(h)
    set Cop_HY = GetUnitY(h)
    set Cop_PX = GetUnitX(t)
    set Cop_PY = GetUnitY(t)
    set Cop_LA = Atan2(Cop_PY - Cop_HY, Cop_PX - Cop_HX)
    set Cop_LD = SquareRoot((Cop_PX - Cop_HX) * (Cop_PX - Cop_HX) + (Cop_PY - Cop_HY) * (Cop_PY - Cop_HY))
    if ahora >= Ivp_R[p] and GetRandomInt(0, 3) == 0 and Cop_Dentro(Cop_PX, Cop_PY) then
        set Ivp_R[p] = ahora + 30.
        call Ivn_OcasoEn(p, 0.5)
    elseif r == 0 then
        call Cop_Punto(150., 1200.)
        call Ivn_Lanzar(p, 1, 0.5)
    elseif r == 1 then
        call Cop_Punto(150., 900.)
        call Ivn_Lanzar(p, 2, 0.5)
    else
        call Cop_Punto(150., 1000.)
        call Ivn_FenixEn(p, 0.5, false)
    endif
    set Cop_Fac = 1.
    set Cop_AFac = 1.
    set h = null
endfunction
''')
cambia_en('Prc_Golpe', '        call Ivn_Chispa(p, Prc_T)\n        set Cop_Fac = 1.\n        set Cop_AFac = 1.\n',
          '        call Ivn_Chispa(p, Prc_T)\n        set Cop_Fac = 1.\n        set Cop_AFac = 1.\n'
          '        // v27l: y a veces una de sus técnicas.\n        call Ivn_Proc(p, Prc_T)\n')
for x in ('function Ivn_FenixEn takes', 'function Ivn_OcasoEn takes', 'function Ivn_Lanzar takes'):
    assert src.index(x) < src.index('function Ivn_Proc takes'), x
assert src.index('function Ivn_FenixEn takes') < src.index('function Ivn_OcasoPaso takes')

# --- Rush: jefes a la mitad de la wave ---
cambia('''            // v27e Rush: todas (antes la mitad).
            if Fase_Muertos * 2 > Fase_Total and ( not Rush_Modo or Fase_Muertos >= Fase_Total ) then
''', '''            // v27l: también en Rush a la mitad (Leon; v27e esperaba a todas).
            if Fase_Muertos * 2 > Fase_Total then
''')

# --- panel ---
HAB = {
    105: ['Una copia de Ivan la carga 10 s: el', 'punto atrae a los enemigos cada vez', 'más fuerte y lejos; la Q, la W y los',
          'fénix saltan dentro. Luego estalla en', 'área doble y frena 3 s.'],
    106: ['Al acertar, un rayo cae sobre el', 'enemigo con más vida y salta a otros.', 'Además, como mucho cada 3 s, lanza',
          'su Q, W o E al 50 % sobre el blanco;', 'a veces la R (una cada 30 s).'],
    108: ['Lanza una copia de Ivan al punto. Al', 'caer suelta 5 novas de hielo, una por', 'segundo y cada una más grande (más aún',
          'con el tier): daña y frena 3 s; la', 'última congela 1 s el centro.'],
}
t = '    // v27l: textos de Ivan (W cada 1 s, R con fénix, pasiva con técnicas).\n'
for x, lin in HAB.items():
    assert len(lin) <= 7 and all(len(l) <= 40 for l in lin), (x, [l for l in lin if len(l) > 40])
    t += ''.join(f'    set Hab_L[{x * 8 + k}] = "{lin[k] if k < len(lin) else ""}"\n' for k in range(7))
t += '    set Hab_Nom[106] = "Chispa arcana (pasiva)"\n'
f = funcion('Hab_Datos')
assert f.endswith('endfunction\n') and src.count(f) == 1
src = src.replace(f, f[:-len('endfunction\n')] + U(t) + 'endfunction\n')

var = ''
mm = re.search(r'call Reg\("inicio v27k-([a-z0-9-]+)"\)', src)
if mm:
    var = mm.group(1)
    cambia('call Reg("inicio v27k-%s")' % var, 'call Reg("inicio v27l-%s")' % var)
for x, y in (('call PreloadGenEnd("lat\\\\v27k-1.txt")', 'call PreloadGenEnd("lat\\\\v27l-1.txt")'),
             ('"lat\\\\v27k-lan-j"', '"lat\\\\v27l-lan-j"'),
             ('"lat\\\\v27k-registro-j"', '"lat\\\\v27l-registro-j"')):
    assert src.count(x) <= 1, x
    src = src.replace(x, y)
assert 'v27k-' not in re.sub(r'//[^\n]*', '', src), 'quedan nombres v27k'
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v27l: W a punto cada 1 s, R con fénix, sin atravesar árboles, pasiva de Ivan, jefes a mitad', var and '(registro %s)' % var)
