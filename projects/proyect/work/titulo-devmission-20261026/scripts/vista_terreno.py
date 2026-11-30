#!/usr/bin/env python3
"""Vista cenital de un w3e (sin PIL): color por tile, agua azul, borde negro oscurecido, doodads como puntos.
Uso: vista_terreno.py DIR (war3map.w3e y war3map.doo) SALIDA.png"""
import struct, sys, zlib, hashlib
from pathlib import Path
D = Path(sys.argv[1])
b = (D / 'war3map.w3e').read_bytes(); o = 13
n = struct.unpack_from('<i', b, o)[0]; t = [b[o+4+4*i:o+8+4*i].decode() for i in range(n)]; o += 4 + 4*n
n = struct.unpack_from('<i', b, o)[0]; o += 4 + 4*n
w, h, ox, oy = struct.unpack_from('<iiff', b, o); o += 16
def col(name):
    hsh = hashlib.md5(name.encode()).digest()
    return tuple(60 + c % 150 for c in hsh[:3])
C = [col(x) for x in t]
img = [[(0, 0, 0)] * w for _ in range(h)]
for y in range(h):
    for x in range(w):
        v = b[o + 7 * (y * w + x):o + 7 * (y * w + x) + 7]
        c = C[v[4] & 15]
        if v[4] & 0x40: c = (40, 80, 200)
        if struct.unpack_from('<H', v, 2)[0] & 0x4000: c = tuple(k // 3 for k in c)
        img[h - 1 - y][x] = c
d = (D / 'war3map.doo').read_bytes(); n = struct.unpack_from('<i', d, 12)[0]; p = 16
for _ in range(n):
    x, y = struct.unpack_from('<ff', d, p + 8)
    gx, gy = int((x - ox) / 128 + .5), int((y - oy) / 128 + .5)
    if 0 <= gx < w and 0 <= gy < h: img[h - 1 - gy][gx] = (20, 110, 20)
    p += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
    ns = struct.unpack_from('<i', d, p)[0]; p += 4
    for _ in range(ns):
        k = struct.unpack_from('<i', d, p)[0]; p += 4 + 8 * k
    p += 4
E = 2
raw = b''.join(b'\0' + bytes(c for px in fila for c in px * 1 for _ in [0]) for fila in [])
filas = []
for fila in img:
    r = b''.join(bytes(px) * E for px in fila)
    filas += [b'\0' + r] * E
def chunk(k, x): return struct.pack('>I', len(x)) + k + x + struct.pack('>I', zlib.crc32(k + x))
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w*E, h*E, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(filas), 9)) + chunk(b'IEND', b'')
Path(sys.argv[2]).write_bytes(png)
print('vista', w*E, 'x', h*E, t)
