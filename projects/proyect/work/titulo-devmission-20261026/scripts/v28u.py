#!/usr/bin/env python3
"""v28u (01/12/2026), sobre v28t. Leon: "el meteorito cae de forma contraria a donde va avanzar, ejemplo puede caer de
izquierda a derecha, pero llegar al piso se va a la izquierda, seria mirar el trayecto de caida y darle fix".
El modelo InfernalBirth baja hacia atrás de su orientación: la pieza de caída (hIk1) se gira 180° para que caiga en el
sentido en que luego rueda.
Uso: v28u.py ENTRADA_V28T.j SALIDA.j
"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert '\r\n' in src and 'v28t' in src and 'v28u' not in src
src = src.replace('\r\n', '\n')
viejo = "    call Ink_Pieza('hIk1', x, y, 0., a * bj_RADTODEG, 2. * s, 0.58, 255, 0, 0, 18)\n"
nuevo = ("    // v28u: InfernalBirth baja hacia atrás de su orientación; girado 180° cae hacia donde luego rueda.\n"
         "    call Ink_Pieza('hIk1', x, y, 0., a * bj_RADTODEG + 180., 2. * s, 0.58, 255, 0, 0, 18)\n")
assert src.count(viejo) == 1
src = src.replace(viejo, nuevo)
Path(sys.argv[2]).write_bytes(src.replace('\n', '\r\n').encode('latin-1'))
print('v28u: caída del meteoro girada')
