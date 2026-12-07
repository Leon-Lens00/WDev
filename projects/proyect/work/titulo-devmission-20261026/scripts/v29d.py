#!/usr/bin/env python3
"""v29d (01/12/2026), sobre v29c. Leon: "un poco atras me parece para que el cuadro cubra esa parte" (el retrato del
Soldado quedaba recortado por la pared en medio del hueco, v29c; y en v29b su parte delantera pisaba el borde).

- El retrato del Soldado (celda 5) va a 418 del ojo en lugar de 405, detrás del marco DT3E (403), con la escala
  ×418/405 para conservar el tamaño en pantalla (Ret_Prof). Las demás celdas siguen a 405.
- El modelo vuelve al de v29b (pared 12,9 × 10,2, zoom 1,1): lo que pasa de la abertura queda tapado por el borde.
Uso: v29d.py ENTRADA_V29C.j SALIDA.j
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


assert 'v29b' in src and 'v29d' not in src and 'Ret_Prof' not in src

antes_funcion('Ret_Crear', '''// v29d: distancia al ojo de cada retrato de la selección; el Soldado va detrás del marco (403) porque su losa es gruesa.
function Ret_Prof takes integer k returns real
    if k == 5 then
        return 418.
    endif
    return 405.
endfunction
''')
cambia_en('Ret_Crear', '''CreateUnit(CAMERA_DUMMY_PLAYER, id, Title_WX(394, 405), Title_WY(1487, 405), 0)''',
          '''CreateUnit(CAMERA_DUMMY_PLAYER, id, Title_WX(394, Ret_Prof(k)), Title_WY(1487, Ret_Prof(k)), 0)''')
cambia_en('Ret_Crear', '''    call SetUnitFlyHeight(u, Title_D() + Title_Eye - 405, 0)''', '''    call SetUnitFlyHeight(u, Title_D() + Title_Eye - Ret_Prof(k), 0)''')
cambia_en('Ret_Pon', '''            call SetUnitScale(Hero_Ret[i], s, s, s)''', '''            // v29d: misma medida en pantalla a cualquier distancia.
            call SetUnitScale(Hero_Ret[i], s * Ret_Prof(i) / 405., s * Ret_Prof(i) / 405., s * Ret_Prof(i) / 405.)''')
cambia_en('Ret_Mover', '''        call SetUnitX(Hero_Ret[i], Title_WX(py, 405))
        call SetUnitY(Hero_Ret[i], Title_WY(px, 405))''', '''        call SetUnitX(Hero_Ret[i], Title_WX(py, Ret_Prof(i)))
        call SetUnitY(Hero_Ret[i], Title_WY(px, Ret_Prof(i)))''')
src = src.replace('\n', '\r\n')
assert src.count('v29d') >= 2, src.count('v29d')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v29d listo')
