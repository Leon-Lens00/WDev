#!/usr/bin/env python3
"""v31f (04/12/2026), sobre v31e.
Lo pesado que se hace para cada jugador al acabar la wave, en resultados, tienda y pantalla de listos pasa a su propio
hilo en cada llamada (ExecuteFunc): Cua_Mostrar, Cua_Ver, Shop_Cerrar, Lst_Entrar, ArmC_Cartas, Her_Cartas,
Her_CartasExtra, Game_Volver, Rush_TecSubir, Rush_ArmNuevaDar. Así los bucles por jugador (Her_Sortear, Lst_Abrir,
Cua_MuestraFin, Shop_CerrarTodos…) no pasan del límite de operaciones con 6 jugadores. En el HUD común, Punt_Tick y
JefePres_Tick van también en hilos propios. HT_Ini/HT_Fin cuentan hilos empezados/acabados (registro LAN).
Uso: v31f.py ENTRADA_V31E.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31e:' in src and 'v31f:' not in src and 'Lan_Reg' not in src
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


ENVOLVER = ['Cua_Mostrar', 'Cua_Ver', 'Shop_Cerrar', 'Lst_Entrar', 'ArmC_Cartas', 'Her_Cartas', 'Her_CartasExtra',
            'Game_Volver', 'Rush_TecSubir', 'Rush_ArmNuevaDar']
glob = ['// v31f: funciones por jugador en hilos propios (HT_Ini/HT_Fin por función, en el orden de HT_Nom).',
        'integer array HT_Ini', 'integer array HT_Fin', 'string array HT_Nom', 'integer HT_N= ' + str(len(ENVOLVER))]
for k, nom in enumerate(ENVOLVER):
    f = funcion(nom)
    m = re.match(r'function (\w+) takes (.*?) returns nothing\n', f)
    assert m, nom
    params = [] if m.group(2).strip() == 'nothing' else [x.strip().split() for x in m.group(2).split(',')]
    assert all(t in ('integer', 'boolean', 'real') for t, _ in params), (nom, params)
    for t, n in params:
        glob.append('%s HT_%s_%s= %s' % (t, nom, n, {'integer': '0', 'boolean': 'false', 'real': '0.'}[t]))
    orig = f.replace('function %s takes' % nom, 'function %s__0 takes' % nom, 1)
    assert ('call %s(' % nom) not in orig, ('recursiva', nom)
    args = ', '.join('HT_%s_%s' % (nom, n) for _, n in params)
    sets = ''.join('    set HT_%s_%s = %s\n' % (nom, n, n) for _, n in params)
    w = orig + '\n' + (
        'function %s__T takes nothing returns nothing\n'
        '    call %s__0(%s)\n'
        '    set HT_Fin[%d] = HT_Fin[%d] + 1\n'
        'endfunction\n\n'
        '// v31f: cada llamada en su propio hilo (límite de operaciones con muchos jugadores).\n'
        'function %s takes %s returns nothing\n%s'
        '    set HT_Ini[%d] = HT_Ini[%d] + 1\n'
        '    call ExecuteFunc("%s__T")\n'
        'endfunction\n') % (nom, nom, args, k, k, nom, m.group(2), sets, k, k, nom)
    src = src.replace(f, U(w))

cambia('integer array HB_Fin\n', 'integer array HB_Fin\n' + '\n'.join(glob) + '\n')

cambia_en('HB_Comun', """    call JefePres_Tick()
    call JefeBarra_Tick()
    call Punt_Tick()
""", """    // v31f: presentación de jefes y resultados en hilos propios.
    call ExecuteFunc("JefePres_Tick")
    call JefeBarra_Tick()
    call ExecuteFunc("Punt_Tick")
""")
assert re.search(r'function JefePres_Tick takes nothing returns nothing', src)
assert re.search(r'function Punt_Tick takes nothing returns nothing', src)

# Nombres para el registro, al empezar el HUD (sincronizado).
cambia_en('HealthBarsUpdate', """    if HB_TrgJ == null then
""", """    if HB_TrgJ == null then
""" + ''.join('        set HT_Nom[%d] = "%s"\n' % (k, n) for k, n in enumerate(ENVOLVER)))

out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31f listo')
