#!/usr/bin/env python3
"""v35u (11/12/2026), sobre v35t. Leon («aplícala»): el daño de las técnicas sube con el juego (Tec_Escala):
- +30 % por nivel de tienda de la técnica (nivel 1-4: ×1 / ×1,3 / ×1,6 / ×1,9);
- la cargada (Tec_PLv >= 10: nivel 5 de tienda o botón cargado) ×1,5;
- +12 % por mapa superado (Etapa_Hechas).
Las técnicas sin daño de diseño (pasivas del Tauren y Cairne) ya subían +30 %/nivel: sólo cargada y mapas.
Sólo el mapa normal.
Uso: v35u.py IN.j OUT.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35t:' in src and 'v35u' not in src and 'Tec_Escala' not in src and len(sys.argv) == 3


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


a = 'function Tec_FacAb0 takes integer p, integer a returns real'
r(a, '''// v35u: subida del daño de las técnicas con el juego: cargada ×1,5 y +12 % por mapa superado; con n, además +30 % por
// nivel de tienda por encima del 1.
function Tec_Escala takes integer p, integer x, boolean n returns real
    local real f = 1. + 0.12 * I2R(IMaxBJ(0, Etapa_Hechas))
    if n then
        set f = f * (1. + 0.3 * I2R(IMinBJ(4, IMaxBJ(1, Tec_Niv[p * 200 + x])) - 1))
    endif
    if Tec_PLv >= 10 then
        set f = f * 1.5
    endif
    return f
endfunction
''' + a)
r('''                return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))] * Rush_Fac(p, x) * Mal_TecF(p, x)
            endif
            return (1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)) * Rush_Fac(p, x) * Mal_TecF(p, x)''',
  '''                return Tec_T6[x] / Tec_Base[x] * Tec_Curva[IMinBJ(7, IMaxBJ(1, Tec_Niv[p * 200 + x]))] * Rush_Fac(p, x) * Mal_TecF(p, x) * Tec_Escala(p, x, true)
            endif
            return (1. + 0.3 * IMaxBJ(0, Tec_Niv[p * 200 + x] - 1)) * Rush_Fac(p, x) * Mal_TecF(p, x) * Tec_Escala(p, x, false)''')
a = ' v35t: modo ligero también en Tauren, Cairne, Invoker y Yetix.'
r(a, a + ' v35u: daño de técnicas por nivel de tienda, cargada y mapas superados.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35u: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
