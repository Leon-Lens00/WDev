#!/usr/bin/env python3
"""v35z (11/12/2026), sobre v35y (y v35y-torre). Leon: «otro no se mostraba su presentación».
- JefePres_Medidas sólo tenía las razas 0-8: con la Torre (13) y las razas 9-12 (Overcraft, Bosque del Anciano,
  Santuario) quedaban la escala y el sitio del mapa anterior, o 0 sin mapa anterior (el jefe no se veía). Se añaden sus
  medidas, calculadas como jefe_pres_v25r.py (giro 35, geosets medibles) sobre los modelos del mapa y del juego
  (scripts/pres_v35z.j); en la Torre, las de 'zjT' con JefePres_T y las de 'zjD' si no.
Uso: v35z.py IN.j OUT.j   (lee scripts/pres_v35z.j)
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35y:' in src and 'v35z' not in src and len(sys.argv) == 3
med = (Path(__file__).parent / 'pres_v35z.j').read_text(encoding='utf-8')


def r(a, b, n=1):
    global src
    a = a.encode('utf-8').decode('latin-1')
    b = b.encode('utf-8').decode('latin-1')
    assert src.count(a) == n, (src.count(a), a[:120])
    src = src.replace(a, b)


r('''function JefePres_Medidas takes nothing returns nothing
    if JefePres_Raza == 0 then''', '''function JefePres_Medidas takes nothing returns nothing
''' + med + '''    elseif JefePres_Raza == 0 then''')
a = ' v35y: jefes de la Torre de dos en dos, vida por tramo, comunes antes que refuerzos, 8 portales.'
r(a, a + ' v35z: presentación de los jefes de la Torre y de las razas 9-12.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35z: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
