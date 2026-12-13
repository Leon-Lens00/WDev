#!/usr/bin/env python3
"""v35e (09/12/2026), sobre v35d (y v35d-8). Vídeo de Leon con v35b-pistas (18.29.01): con la tienda abierta, el clic en
el centro de un icono no llega a ninguna placa (ni de la tienda ni de los hexágonos); sí llega en las esquinas fuera
del icono, en las pestañas y en las casillas vacías de ENEMIGOS. Los iconos son 'utI0' (TndIcono.mdl, FilterMode None)
desde v34y; hasta v34x eran 'uidb' (TitleDummyBlend) y se elegían bien, como las imágenes de los hexágonos. Los iconos
de la tienda vuelven a 'uidb'. 'utI0' queda en los objetos sin uso.
Uso: v35e.py ENTRADA_V35D.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v35d:' in src and 'v35e:' not in src and len(sys.argv) == 3


def r(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)


r("    local unit u = Title_Pic('utI0', px, py, w, w, 200., tex)",
  "    // v35e: 'uidb' (TitleDummyBlend), como hasta v34x: el icono opaco 'utI0' se quedaba el clic de la placa.\n"
  "    local unit u = Title_Pic('uidb', px, py, w, w, 200., tex)")
a = 'v35d: placas con TitleHit.blp blanco a alfa 3/255 y GeosetAnim a 1.'
r(a, a + ' v35e: iconos de la tienda con uidb.')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v35e: cambio de bytes', len(src.encode('latin-1')) - len(Path(sys.argv[1]).read_bytes()))
