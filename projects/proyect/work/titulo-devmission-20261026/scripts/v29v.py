#!/usr/bin/env python3
"""v29v (01/12/2026), sobre v29u. Nubes de sangre de Lob: buscan a 1200 (gigantes de la Luna 1750) y daño por rayo
ajustado al intervalo de 0,25 s: E 65 (antes 260), gigantes de la R 180 (antes 600).
Sólo -prueba: registro lat\\v29v-1.txt.
Uso: v29v.py ENTRADA_V29U.j SALIDA.j
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
assert 'v29u' in src and 'v29v' not in src and 'Lob_NubeBlanco' in src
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



REG = (lambda s: '    call Reg(' + s + ')\n') if PRUEBA else (lambda s: '')

# Más alcance de búsqueda: E 750 → 1200; gigantes de la Luna 1200 → 1750 (todo el área de la Luna).
cambia_en('Lob_PasoNube', '    local real r = 750. * Ink_AFac[i]\n', '    local real r = 1200. * Ink_AFac[i]\n')
cambia_en('Lob_PasoNube', '        set r = 1200. * Ink_AFac[i]\n', '        set r = 1750. * Ink_AFac[i]\n')
# Daño por rayo a la medida de 0,25 s (en v29t subió ×4 por segundo y ×1,6 en duración):
# E 260 → 65 (5 nubes × 4/s × 8 s: 10400 como mucho a un solo blanco; v29s daba 13000);
# gigantes de la R 600 → 180 (3 nubes × 4/s × 9 s: 19440 como mucho; casi el doble de la E por ser la R).
cambia_en('Lob_PasoNube', 'call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 350., 600., 2)',
          'call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 350., 180., 2)')
cambia_en('Lob_PasoNube', 'call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 150., 260., 1)',
          'call Lob_Golpe(p, Ink_Fac[i], Ink_AFac[i], tx, ty, 150., 65., 1)')
cambia('paso (gigante 30), nube ×2 (2,4) a ras y rayo desde el cuerpo del modelo (400 × escala × 0,95).',
       'paso (gigante 30), nube ×2 (2,4) a ras y rayo desde el cuerpo del modelo (400 × escala × 0,95). v29v: busca a\n'
       '// 1200 (gigante 1750); rayo 65 (gigante 180).')
for viejo, nuevo in [('sangre estalla en su blanco (260 a 150)', 'sangre estalla en su blanco (65 a 150)'),
                     ('gigantes (600 a 350), copia que caza y', 'gigantes (180 a 350), copia que caza y')]:
    cambia(U(viejo), U(nuevo))

if PRUEBA:
    cambia('call PreloadGenEnd("lat\\\\v29u-1.txt")', 'call PreloadGenEnd("lat\\\\v29v-1.txt")')
    cambia('call Reg("inicio v29u-prueba")', 'call Reg("inicio v29v-prueba")')

src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29v listo', 'prueba' if PRUEBA else 'normal')
