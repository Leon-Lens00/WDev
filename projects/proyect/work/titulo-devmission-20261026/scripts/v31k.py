#!/usr/bin/env python3
"""v31k (05/12/2026), sobre v31j: barras BarraC más grandes (barras_v31k.py) y la del héroe sin el símbolo biológico:
su secuencia (303 + vida, clase héroe) se vuelve a poner en cada paso (en v31j quedaba la de común al crearla).
El nombre del héroe sube a 305 para quedar sobre la barra más alta.
Uso: v31k.py ENTRADA_V31J.j SALIDA.j"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31j:' in src and 'v31k:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')


def cambia(viejo, nuevo):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == 1, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


cambia('''            if Barras_HB[p] != null then
                call Barras_Poner(Barras_HB[p], u, 205. + GetUnitFlyHeight(u), e <= 100 and Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
            endif
''', '''            if Barras_HB[p] != null then
                // v31k: secuencia del héroe en cada paso (al crearla quedaba la de común, con el símbolo).
                if e <= 100 then
                    call SetUnitAnimationByIndex(Barras_HB[p], 303 + e)
                endif
                call Barras_Poner(Barras_HB[p], u, 205. + GetUnitFlyHeight(u), e <= 100 and Barras_Visible(u) and not Ola_PremioOn and not Mis_Previa())
            endif
''')
cambia('GetUnitY(u), 262. + GetUnitFlyHeight(u))', 'GetUnitY(u), 305. + GetUnitFlyHeight(u))')
src = src.replace('globals\n', 'globals\n// v31k: barras más grandes y la del héroe sin símbolo.\n', 1)
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31k listo')
