#!/usr/bin/env python3
"""v34t (09/12/2026), sobre v34s (y v34s-8). Leon: «va bien, solo que la misma habilidad debe tener 50 de consumo de
mana, no restarla por detonadores, subamos a 10 el mana tambien de las habilidades ahora, el poder cargado haria 5
veces el danio de lo que hace el normal para que tenga sentido, en la R tambien, debemos acelera esas caidas cuando
los tauren suben arriba, debe ser mas rapido ahora, con esto dicho aplicala con el resto de personajes tambien».
- Maná: la cargada sólo lo gasta su propia habilidad (50, objeto); el botón cargado ya no espera a tener 50 (sale con
  la carga llena y su recarga lista; sin maná, el juego avisa y no se gasta la carga). Normales, 10 (objeto).
- Cargadas ×5 del daño de la normal, R incluida (R normal ×0,4, cargada ×2). Tauren: sus valores cargados, ×5 de los
  normales.
- Tauren R: los espíritus suben en 0,3 s (antes 0,7), esperan mucho menos y caen en 0,15 s (antes 0,3).
- Los otros 8 personajes como el Tauren: niveles que añaden mecánica propia (Tec_Extra al lanzar y, en algunas, el
  nivel 1 recortado dentro de la técnica con Tec_Lv), sin las formas genéricas; sus pasivas vuelven dentro de su
  técnica (Tec_Espejo copia el nivel de la técnica a la pasiva); la cargada sale con todo, ×5 y un añadido propio.
- Arregla el nombre «Salto sísmico» (doble codificación anterior).
Uso: v34t.py ENTRADA_V34S.j SALIDA.j [--prueba8]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v34s:' in src and 'v34t:' not in src
prueba8 = sys.argv[3:] == ['--prueba8']
assert sys.argv[3:] in ([], ['--prueba8'])
assert ('v34h-8 (prueba)' in src) == prueba8
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
src0 = src
U = lambda s: s.encode('utf-8').decode('latin-1')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from textos_v34t import TX, PAS, HOST  # noqa: E402


def cambia(viejo, nuevo, veces=1, crudo=False):
    global src
    if not crudo:
        viejo = U(viejo)
    nuevo = U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'\nfunction ' + nombre + r' takes [^\n]*\n.*?\nendfunction\n', src, re.S)
    assert m and src.count('\nfunction ' + nombre + ' takes') == 1, nombre
    return m.group(0)[1:]


def sustituye(nombre, nuevo):
    cambia(funcion(nombre), nuevo, crudo=True)


def antes_de(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count('\n' + f) == 1
    src = src.replace('\n' + f, '\n' + U(nuevo) + f)


def ed(nombre, pares):
    global src
    f = funcion(nombre)
    f2 = f
    for viejo, nuevo in pares:
        assert f2.count(U(viejo)) == 1, (nombre, viejo[:80])
        f2 = f2.replace(U(viejo), U(nuevo))
    assert src.count(f) == 1
    src = src.replace(f, f2)


# --- globales ---
cambia('boolean Pod_FOn = false\n', '''boolean Pod_FOn = false
// v34t: añadidos por nivel de los demás personajes (Tec_Extra): factor, área y multiplicador del lanzamiento.
real Tec_XFac = 1.
real Tec_XAFac = 1.
real Tec_XM = 1.
unit array Tec_IveU
''')

# --- nombre roto (doble codificación de antes) ---
roto = 'set Cua_Nom[68] = "Salto s' + 'í'.encode('utf-8').decode('latin-1').encode('utf-8').decode('latin-1') + 'smico"'
assert src.count(roto) == 1
src = src.replace(roto, U('set Cua_Nom[68] = "Salto sísmico"'))

# --- botón cargado sin condición de maná ---
ed('Tec_Botones', [(' and GetUnitState(u, UNIT_STATE_MANA) >= 50. and UnitAlive', ' and UnitAlive')])
ed('Tec_Botones', [('    local boolean todo = Tec_CSuc[p]\n', '    local boolean todo = Tec_CSuc[p]\n'
                    '    // v34t: sin mirar el maná: la cargada cuesta 50 en su propia habilidad.\n')])

# --- Tauren: cargadas ×5 de las normales ---
ed('Cop_T1__0', [('Cop_X[i], Cop_Y[i], 220., 700.))', 'Cop_X[i], Cop_Y[i], 220., 1500.))'),
                 ('Cop_TX[i], Cop_TY[i], 400., 900.))', 'Cop_TX[i], Cop_TY[i], 400., 2500.))')])
ed('Cop_T2__0', [('Cop_X[i], Cop_Y[i], 200., 250.))', 'Cop_X[i], Cop_Y[i], 200., 250. * (1. + 4. * I2R(Cop_Lv[i] / 10))))'),
                 ('Cop_X[i], Cop_Y[i], 350., 120.))', 'Cop_X[i], Cop_Y[i], 350., 600.))'),
                 ('Cop_X[i], Cop_Y[i], 600., 500.))', 'Cop_X[i], Cop_Y[i], 600., 2500.))')])
ed('Cop_TaurenBota', [('            set Cop_D[i] = 500.\n', '            set Cop_D[i] = 1500.\n')])
ed('Cop_T20__0', [('Cop_X[i], Cop_Y[i], 450., 1600.))', 'Cop_X[i], Cop_Y[i], 450., 1500.))'),
                  ('                            set Cop_D[j] = 400.\n', '                            set Cop_D[j] = 1200.\n')])
ed('Cop_Bombardeo', [
    ('Cop_PX, Cop_PY, 300. + 25. * I2R(t), 500.)', 'Cop_PX, Cop_PY, 300. + 25. * I2R(t), 4500.)'),
    ('            set Cop_D[i] = 900.\n', '            set Cop_D[i] = 900.\n            if cg then\n'
     '                set Cop_D[i] = 4500.\n            endif\n'),
    ('            set Cop_Rest[i] = I2R(213 - 10 * k)\n',
     '            // v34t: esperan mucho menos arriba y caen juntos (normal a los 3 s, cargada a los 4,6 s).\n'
     '            set Cop_Rest[i] = I2R(110 - 15 * k)\n            if not cg then\n'
     '                set Cop_Rest[i] = I2R(60 - 15 * k)\n            endif\n')])
ed('Cop_T19__0', [
    ('            call SetUnitFlyHeight(Cop_U[i], 0., 1800. / 0.3)\n            call Cop_GolpeAl(i, 10)\n',
     '            // v34t: caen en 0,15 s (antes 0,3).\n'
     '            call SetUnitFlyHeight(Cop_U[i], 0., 1800. / 0.15)\n            call Cop_GolpeAl(i, 5)\n'),
    ('        if Cop_K[i] >= 10 then\n            call SetUnitFlyHeight(Cop_U[i], 0., 0.)',
     '        if Cop_K[i] >= 5 then\n            call SetUnitFlyHeight(Cop_U[i], 0., 0.)'),
    ('            call SetUnitFlyHeight(Cop_U[i], 1800., 1800. / 0.7)\n',
     '            // v34t: suben en 0,3 s (antes 0,7).\n            call SetUnitFlyHeight(Cop_U[i], 1800., 1800. / 0.3)\n')])

# --- Tec_Lv: nivel del lanzamiento (4 fuera de Tec_Lanzar: ecos, clones, bots) ---
antes_de('Cop_Inicio', '''// v34t: nivel 1-4 del lanzamiento en curso (Tec_PLv; 4 si no viene de Tec_Lanzar) y si es la cargada.
function Tec_Lv takes nothing returns integer
    local integer n = ModuloInteger(Tec_PLv, 10)
    if Tec_PLv <= 0 or n <= 0 then
        return 4
    endif
    return n
endfunction
''')

# --- niveles 1 recortados dentro de las técnicas ---
ed('Ytx_BotQ', [('    local integer n = -1\n', '    local integer n = -1\n    local integer hasta = 1\n'),
                ('    call Cop_Punto(150., 1100.)\n', '    call Cop_Punto(150., 1100.)\n'
                 '    // v34t: nivel 1, una sola bola.\n    if Tec_Lv() <= 1 then\n        set n = 0\n'
                 '        set hasta = 0\n    endif\n'),
                ('        exitwhen n > 1\n', '        exitwhen n > hasta\n')])
ed('Ytx_BotW', [('    // v29i: 5 rayos en abanico', '    // v34t: el abanico, desde el nivel 2 (el 1 es sólo el rayo principal).\n'
                 '    if Tec_Lv() <= 1 then\n        set n = 3\n    endif\n    // v29i: 5 rayos en abanico')])
ed('Ytx_BotR', [('            exitwhen n >= 3\n', '            // v34t: nivel 1, un solo volador.\n'
                 '            exitwhen n >= 3 or ( n >= 1 and Tec_Lv() <= 1 )\n')])
ed('Lob_BotW', [('    if x then\n        set n = 4\n    endif\n',
                 '    if x then\n        set n = 4\n    elseif Tec_Lv() <= 1 then\n'
                 '        // v34t: los lobos, desde el nivel 2 (Manada).\n        set n = 0\n    endif\n')])
ed('Lob_BotE', [('    if x then\n        set n = 7\n        set d = 333\n    endif\n',
                 '    if x then\n        set n = 7\n        set d = 333\n    elseif Tec_Lv() <= 1 then\n'
                 '        // v34t: nivel 1, 3 nubes.\n        set n = 3\n    endif\n')])
ed('Sld_BotR', [('        exitwhen k > 3\n', '        // v34t: nivel 1, sólo los 2 aviones en cruz.\n'
                 '        exitwhen k > 3 or ( k >= 2 and Tec_Lv() <= 1 )\n')])
ed('Shi_BotE', [('    loop\n        exitwhen j > 1\n', '    // v34t: nivel 1, un solo segador en el punto.\n'
                 '    if Tec_Lv() <= 1 then\n        call Shi_Segador(p, Cop_PX, Cop_PY, Cop_LA * bj_RADTODEG)\n'
                 '        set j = 3\n    endif\n    loop\n        exitwhen j > 1\n')])

# --- pasivas dentro de su técnica ---
par = '\n'.join(f'    set Tec_Niv[p * 200 + {x}] = Tec_Niv[p * 200 + {h}]' for x, h in PAS)
antes_de('Tec_Aplicar', f'''// v34t: cada pasiva toma el nivel de la técnica que la lleva (como el Disparo encantado del Tauren con su Q).
function Tec_Espejo takes integer p returns nothing
    if not Tec_Sin then
        return
    endif
{par}
endfunction
''')
ed('Tec_Aplicar', [('    call Tec_Rango(p)\n', '    call Tec_Espejo(p)\n    call Tec_Rango(p)\n')])
ed('Prc_Golpe', [
    ('    if Tec_Sin and not (t == \'h005\' and Tec_Niv[p * 200 + 65] > 0) then\n',
     '    // v34t: con alguna técnica aprendida; cada pasiva mira el nivel que le da su técnica (Tec_Espejo).\n'
     '    if Tec_Sin and Tec_Apr[p] <= 0 then\n'),
    ('    if t == \'h005\' then\n        set Prc_Listo[p] = ahora + 1.\n',
     '    if t == \'h005\' and Tec_Niv[p * 200 + 65] > 0 then\n        set Prc_Listo[p] = ahora + 1.\n'),
    ('    elseif t == \'hIvb\' and Cop_N < 190 then\n', '    elseif t == \'hIvb\' and Cop_N < 190 and Tec_Niv[p * 200 + 106] > 0 then\n'),
    ('        call Cop_MarcaHacer(p)\n', '        if Tec_Niv[p * 200 + 71] > 0 then\n            call Cop_MarcaHacer(p)\n'
     '        endif\n')])

# --- textos de mejora ---
ramas = []
for x, (l2, l3, l4) in sorted((t['x'], (t['l2'], t['l3'], t['l4'])) for t in TX.values()):
    ramas.append(f'''    {'if' if not ramas else 'elseif'} x == {x} then
        if j == 0 then
            return "{l2}"
        elseif j == 1 then
            return "{l3}"
        endif
        return "{l4}"''')
ed('Tec_MejTxt', [('    return Tec_ModTxt(Tec_Mod[x * 3 + j], k)\n',
                   '    // v34t: también los demás personajes.\n' + '\n'.join(ramas) + '\n    endif\n'
                   '    return Tec_ModTxt(Tec_Mod[x * 3 + j], k)\n')])

# --- añadidos al lanzar ---
J = Path(__file__).resolve().parent / 'extra_v34t.j'
antes_de('Tec_Lanzar', J.read_text(encoding='utf-8'))

f = funcion('Tec_Lanzar')
corte = U('    // v34s: el Tauren lleva sus mejoras dentro de cada técnica')
assert f.count(corte) == 1
cola = '''    // v34t: todos llevan sus mejoras dentro de cada técnica (nivel en Tec_PLv, +10 la cargada); la cargada hace ×5
    // del daño de la normal, R incluida (R normal ×0,4, cargada ×2). Sin las formas genéricas.
    set Tec_PLv = IMaxBJ(1, n)
    if carga then
        set Tec_PLv = Tec_PLv + 10
    endif
    if xi >= 63 and xi <= 69 then
        call Tec_Uno(p, a, x, y, b, 1., 1., false, 0., 0.)
        set Tec_PLv = 0
        set b = null
        return
    endif
    if k == 3 then
        set m = 0.4
    endif
    if carga then
        set m = m * 5.
        // Lob: la cargada sale siempre desatada.
        if xi >= 48 and xi <= 54 then
            set Lob_Fre[p] = IMaxBJ(Lob_Fre[p], 10)
        endif
    endif
    set hx = GetUnitX(Game_Hero[p])
    set hy = GetUnitY(Game_Hero[p])
    call Tec_Uno(p, a, x, y, b, m, r, false, 0., 0.)
    call Tec_Extra(p, a, xi, hx, hy, x, y, m)
    if carga and k == 3 then
        set Tec_PLv = 4
        call Tec_Clones(p, x, y, m)
    endif
    set Tec_PLv = 0
    set b = null
endfunction
'''
f2 = f[:f.index(corte)] + U(cola)
src = src.replace(f, f2)

src = src.replace(U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F). v34r: sólo T y A cargada. '
                    'v34s: Q W E R cargadas aparte.'),
                  U('// v34o: botones de los poderes (T carga; el Tauren, G, Q W E R y F). v34r: sólo T y A cargada. '
                    'v34s: Q W E R cargadas aparte. v34t: niveles propios en todos.'))
assert 'v34t:' in src
if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('pasivas', len(PAS), 'tecnicas', len(TX), 'cambio de bytes', len(src) - len(src0))
