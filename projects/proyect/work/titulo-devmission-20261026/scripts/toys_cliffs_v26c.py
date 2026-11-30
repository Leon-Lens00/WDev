#!/usr/bin/env python3
"""v26c (27/11/2026): cliffs deformes en la zona militar de Toys.

Leon: "estan los cliff rectos, y ese terreno lleva los cliff de tipo deformes, apliquemos ese cambio".
toys_pegar.py (v26a) pasó el CAgr de Toys (piezas Cliffs, las deformes) al índice 1 del mapa, CZlb, que usa CityCliffs
(rectas). Los 2930 vértices de cliff del recorte de Toys eran todos de ese índice. Aquí los vértices del recorte (x
218..335, y 186..282 de la malla) con índice 1 pasan al 0, CZdi: piezas Cliffs (deformes) y textura Cliff0. El motor
sólo admite dos tipos de cliff y los dos están ocupados por Swamped (CZdi y CZlb), así que no cabe el CAgr con su
textura Cliff1. Nada más cambia: alturas, capas, suelos y el resto del mapa quedan igual.
Uso: toys_cliffs_v26c.py ENTRADA.w3e SALIDA.w3e
"""
import struct
import sys
from pathlib import Path

b = bytearray(Path(sys.argv[1]).read_bytes())
o = 13
n = struct.unpack_from('<i', b, o)[0]
o += 4 + 4 * n
n = struct.unpack_from('<i', b, o)[0]
c = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
o += 4 + 4 * n
w, h = struct.unpack_from('<ii', b, o)
o += 16
assert c == ['CZdi', 'CZlb'] and (w, h) == (353, 449) and o + 7 * w * h == len(b), (c, w, h)
X0, X1, Y0, Y1 = 218, 335, 186, 282   # vértices del recorte de Toys (incluidos)
cambiados = cliff = 0
for y in range(Y0, Y1 + 1):
    for x in range(X0, X1 + 1):
        p = o + 7 * (y * w + x) + 6
        if b[p] >> 4 == 1:
            b[p] &= 0x0F
            cambiados += 1
for y in range(Y0, Y1):
    for x in range(X0, X1):
        capas = {b[o + 7 * ((y + dy) * w + x + dx) + 6] & 15 for dy in (0, 1) for dx in (0, 1)}
        if len(capas) > 1:
            assert b[o + 7 * (y * w + x) + 6] >> 4 == 0
            cliff += 1
assert cliff == 2930, cliff
Path(sys.argv[2]).write_bytes(bytes(b))
print('cliffs de Toys a CZdi (deformes):', cambiados, 'vértices;', cliff, 'con cliff')
