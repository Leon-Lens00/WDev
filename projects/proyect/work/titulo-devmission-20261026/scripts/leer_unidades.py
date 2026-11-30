#!/usr/bin/env python3
"""Lee war3mapUnits.doo (versión 8, subversión 11) y escribe JSON con tipo, dueño, X, Y, ángulo y número de creación.
Uso: leer_unidades.py war3mapUnits.doo SALIDA.json
"""
import json
import struct
import sys

b = open(sys.argv[1], 'rb').read()
assert b[:4] == b'W3do'
ver, sub, n = struct.unpack_from('<iii', b, 4)
assert (ver, sub) == (8, 11), (ver, sub)
o = 16
U = []
for _ in range(n):
    t = b[o:o + 4].decode('latin-1')
    x, y, z, ang = struct.unpack_from('<4f', b, o + 8)
    o += 4 + 4 + 12 + 4 + 12 + 1
    owner = struct.unpack_from('<i', b, o)[0]
    o += 4 + 2 + 4 + 4 + 4
    ns = struct.unpack_from('<i', b, o)[0]
    o += 4
    for _ in range(ns):
        k = struct.unpack_from('<i', b, o)[0]
        o += 4 + 8 * k
    o += 4 + 4 + 4 * 4
    k = struct.unpack_from('<i', b, o)[0]
    o += 4 + 8 * k
    k = struct.unpack_from('<i', b, o)[0]
    o += 4 + 12 * k
    r = struct.unpack_from('<i', b, o)[0]
    o += 4
    if r == 0:
        o += 4
    elif r == 1:
        o += 4
    elif r == 2:
        k = struct.unpack_from('<i', b, o)[0]
        o += 4 + 8 * k
    o += 4 + 4
    num = struct.unpack_from('<i', b, o)[0]
    o += 4
    U.append({'tipo': t, 'dueno': owner, 'x': round(x, 1), 'y': round(y, 1), 'ang': round(ang, 4), 'num': num})
assert o == len(b), (o, len(b))
json.dump(U, open(sys.argv[2], 'w'), indent=1)
print(len(U), 'unidades')
