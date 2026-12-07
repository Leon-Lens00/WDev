#!/usr/bin/env python3
"""v28o (30/11/2026), sobre v28n. Planeta de la R de Ivan en lo alto.

Leon: "al planeta de ivan hay que darle mucha altura, esta mucho al suelo".
- El planeta flota a 500 + 0,5 de su radio (antes 0,25 del radio: ≤ 100), es decir 560 al aparecer y ~695 al final, con
  el centro a esa altura + 1,04 del radio (~1100 al final). Con la cámara de partida (1650, 56°) el ojo está ~920 al sur
  y ~1370 de alto, así que el planeta no la toca.
- Las explosiones que salen de él (pequeñas, la secuencia del original y el estallido final) siguen su nueva altura.
Uso: v28o.py ENTRADA_V28N.j SALIDA.j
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


assert 'Ivn_PlanetaTam' in src and 'Ivn_PlanetaZ' not in src

antes_funcion('Ivn_PlanetaTam', '''// v28o: altura de vuelo del planeta de radio rp (su centro queda 1,04·rp más arriba).
function Ivn_PlanetaZ takes real rp returns real
    return 500. + 0.5 * rp
endfunction
''')
cambia_en('Ivn_PlanetaTam', '        call SetUnitFlyHeight(Ivo_Pla[s], 0.25 * rp, 0.)\n',
          '        call SetUnitFlyHeight(Ivo_Pla[s], Ivn_PlanetaZ(rp), 0.)\n')
cambia_en('Ivn_OcasoPaso', '    local real zc = 1.29 * rp\n', '    local real zc = Ivn_PlanetaZ(rp) + 1.04 * rp\n')
cambia_en('Ivn_OcasoFin', "    call Ivn_PiezaZ('hIv6', x, y, 1.29 * rp, 0.6, 20, 0.8 * ps)\n    call Ivn_PiezaZ('hIv7', x, y, 1.29 * rp, 0.5, 30, 1.1 * ps)\n",
          "    call Ivn_PiezaZ('hIv6', x, y, Ivn_PlanetaZ(rp) + 1.04 * rp, 0.6, 20, 0.8 * ps)\n    call Ivn_PiezaZ('hIv7', x, y, Ivn_PlanetaZ(rp) + 1.04 * rp, 0.5, 30, 1.1 * ps)\n")
assert '1.29' not in funcion('Ivn_OcasoPaso') + funcion('Ivn_OcasoFin')
assert src.index(U('function Ivn_PlanetaZ takes')) < src.index(U('function Ivn_OcasoFin takes'))
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28o: j listo')
