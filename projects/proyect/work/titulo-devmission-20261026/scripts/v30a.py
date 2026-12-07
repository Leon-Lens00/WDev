#!/usr/bin/env python3
"""v30a (02/12/2026), sobre v29z: fuera el diagnóstico de misiles (MissileStats).

Leon: "otro que pensaba en quitar esta ese guardado de punto que tiene los misiles y buscan en esa tabla cada vez que
se lanza un misil". Ver docs/planes/devmission-misiles-mana-v30a.md.
Uso: v30a.py ENTRADA.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'Man_Baja' in src and 'v30a' not in src and 'MissileDiagnostics__Init' in src
PRUEBA = 'function Reg takes string s returns nothing' in src


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:200])
    src = src.replace(viejo, nuevo)


def funcion(nombre):
    m = re.search(r'^( *)function ' + re.escape(nombre) + r' takes[^\n]*\n', src, re.M)
    assert m, nombre
    fin = src.index('\n' + m.group(1) + 'endfunction\n', m.end() - 1) + len(m.group(1)) + len('endfunction\n') + 1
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


def pon(nombre, nuevo):
    global src
    f = funcion(nombre)
    assert src.count(f) == 1 and nuevo.startswith('function ' + nombre + ' takes') and nuevo.endswith('endfunction\n')
    src = src.replace(f, U(nuevo))


def quita(nombre, comentario):
    """Quita la función y su comentario de cabecera (texto exacto)."""
    global src
    f = funcion(nombre)
    bloque = U(comentario) + f + '\n'
    assert src.count(bloque) == 1, nombre
    src = src.replace(bloque, '')



# 1) Diagnóstico de misiles (MissileStats, tablero -misiles) fuera. En cada misil creado, reciclado o devuelto buscaba
#    el dummy en una tabla hash y programaba un temporizador para redibujar; además lo revisaba todo cada segundo. No
#    corrige nada: sólo cuenta. Se quitan las 10 llamadas desde MissileRecycler y Missile y su inicialización; las
#    funciones quedan sin llamar.
for linea, n in (('                call s__MissileStats_acquire(u , true)\n', 1),
                 ('                call s__MissileStats_acquire(u , false)\n', 1),
                 ('                    call s__MissileStats_returned(u , false , MissileRecycler___DEATH_TIME)\n', 1),
                 ('                call s__MissileStats_returned(u , true , MissileRecycler___DEATH_TIME)\n', 1),
                 ('                call s__MissileStats_invalidReturn()\n', 1),
                 ('            call s__MissileStats_configure(MissileRecycler___ANG_N * MissileRecycler___ANG_STORAGE_MAX)\n', 1),
                 ('                    call s__MissileStats_preload(u)\n', 1),
                 ('                    call s__MissileStats_delay(toRecycle , Missile__DELAYED_MISSILE_DEATH_ANIMATION_TIME + 1.)\n', 1),
                 ('                    call s__MissileStats_released(this)\n', 1),
                 ('                call s__MissileStats_allocated(this)\n', 1),
                 ('call ExecuteFunc("MissileDiagnostics__Init")\n', 1)):
    cambia(linea, '', n)
# Sin tablero: el temporizador de Title_HideBoard (cada 0,02 s hasta que hubiera tablero) ya no se pone, y -misiles
# no muestra nada.
cambia_en('Title_Init', '    call TimerStart(CreateTimer(), 0.02, true, function Title_HideBoard)\n', '')
cambia_en('HealthBars__Diagnostics',
          '            call MultiboardDisplay(s__MissileStats_board, HealthBars__DiagnosticVisible)\n',
          '            if s__MissileStats_board != null then\n'
          '                call MultiboardDisplay(s__MissileStats_board, HealthBars__DiagnosticVisible)\n'
          '            endif\n')
cambia('    call HealthBarsSetVisible(true)\n    call MultiboardDisplay(s__MissileStats_board, false)\n',
       '    call HealthBarsSetVisible(true)\n')
# Ninguna llamada a MissileStats salvo dentro de sus propias funciones (y su Init, que ya nadie llama).
for m in re.finditer(r'call s__MissileStats_\w+\(', src):
    pos = src.rfind('\nfunction ', 0, m.start()); pos2 = src.rfind('\n    function s__MissileStats_', 0, m.start())
    assert pos2 > pos or src[pos:].startswith('\nfunction MissileDiagnostics__Init '), src[m.start() - 200:m.start() + 60]
assert 'MissileDiagnostics__Init()' not in src.replace('function MissileDiagnostics__Init', '')

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29z-1.txt")', 'call PreloadGenEnd("lat\\\\v30a-1.txt")')
    cambia('call Reg("inicio v29z-prueba")', 'call Reg("inicio v30a-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v30a listo', 'prueba' if PRUEBA else 'normal')
