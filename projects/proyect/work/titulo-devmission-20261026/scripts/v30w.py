#!/usr/bin/env python3
"""v30w (04/12/2026), sobre v30v. Guía del modo viaje (captura de Leon en v30v):
- La imagen baja: ocupa y 46-826 (antes 30-810, el borde de arriba quedaba bajo la barra superior).
- Cada pieza se veía un 2,2 % más pequeña de lo pedido y entre las columnas quedaba una franja con terreno: las
  piezas se piden 1,0225 veces más grandes (797,5x398,8) en las mismas posiciones.
- Zonas de clic de los botones a la nueva altura (y 712).
Uso: v30w.py ENTRADA_V30V.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'Guia_Vis' in src and 'v30w:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')


def cambia(viejo, nuevo, veces=1):
    global src
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


cambia("Cua_Pic(570. + 780. * ModuloInteger(k, 2), 225. + 390. * (k / 2), 780., 390., 400., 'DU00' + j * 256 + k)",
       "Cua_Pic(570. + 780. * ModuloInteger(k, 2), 241. + 390. * (k / 2), 797.5, 398.8, 400., 'DU00' + j * 256 + k)")
for x, k in (('905.', 37), ('1091.', 38), ('1275.', 39)):
    cambia('call Guia_Pista(p, %s, 696., %d)' % (x, k), 'call Guia_Pista(p, %s, 712., %d)' % (x, k))
cambia('function Guia_Ver takes integer p returns nothing\n',
       'function Guia_Ver takes integer p returns nothing\n    // v30w: imagen en y 46-826, piezas a 1,0225 (sin franja entre columnas).\n')
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v30w listo')
