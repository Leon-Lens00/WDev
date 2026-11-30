#!/usr/bin/env python3
"""Pega el terreno de pattack130 (Ciudad) al norte del mapa ampliado por Leon a 480 x 480 (23/11/2026).

Leon: "copiemos ese terreno y lo coloquemos en nuestro mapa, hacer mas amplia la zona para poder pegarla y no
choque con la otra". Leon amplió `puntos/Ciudad-Ampliar.w3x` a 481 x 481 vértices (origen -32256, -32256). Swamped
conserva sus coordenadas del mundo: queda en las casillas x 132..356, y 180..340.

- Malla de pattack (97 x 97 vértices) con la X del mundo igual y +17920 en Y: casilla de origen (204, 344). Su zona
  jugable queda en X -4864..4864, Y 12544..22784.
- Tiles: los 10 de Swamped + Ydrt Ydtr Yblm Ybtl Ysqd Ygsb (16, el máximo). Ywmb pasa a Ysqd; Yrtl y Yhdg (sólo en
  el borde de pattack) a Ydrt.
- Cliffs del bioma actual, de momento (Leon): CYdi -> CZdi, CYsq -> CZlb.
- Franja de 8 casillas alrededor con el vértice de pattack más cercano (sin agua), sólo al norte de Swamped.
- Pathing y sombras copiados por casilla; el borde no jugable de pattack y la franja, sin paso (a pie, volando,
  construir) para que no se salga de la ciudad.
- Doodads de pattack añadidos con +17920 en Y.
Uso: ciudad_pegar.py DIR_AMPLIADO DIR_PATTACK DIR_SALIDA   (cada DIR con war3map.w3e/.wpm/.shd/.doo)
"""
import struct
import sys
from pathlib import Path

A, P, O = (Path(a) for a in sys.argv[1:4])
O.mkdir(parents=True, exist_ok=True)
OX, OY = 204, 344          # casilla de la malla grande donde va el vértice (0, 0) de pattack
DY = 17920.                # desplazamiento del mundo en Y
BANDA = 8
SW_TOP = 340               # última fila de vértices de Swamped
JUG = (6, 4, 90, 88)       # casillas jugables de pattack (x0, y0, x1, y1)


def lee_w3e(p):
    b = p.read_bytes()
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    tiles = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    cl = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    w, h = struct.unpack_from('<ii', b, o)
    cab = b[:13]
    pos = b[o:o + 16]
    o += 16
    V = [bytearray(b[o + 7 * i:o + 7 * i + 7]) for i in range(w * h)]
    assert o + 7 * w * h == len(b)
    return cab, tiles, cl, w, h, pos, V


cab, tA, cA, w, h, pos, V = lee_w3e(A / 'war3map.w3e')
_, tP, cP, wp, hp, _, VP = lee_w3e(P / 'war3map.w3e')
assert (w, h) == (481, 481) and (wp, hp) == (97, 97), (w, h, wp, hp)
assert cA == ['CZdi', 'CZlb'] and cP == ['CYdi', 'CYsq']
assert len(tA) == 10 and all(t[0] in 'ZA' for t in tA)
NUEVOS = ['Ydrt', 'Ydtr', 'Yblm', 'Ybtl', 'Ysqd', 'Ygsb']
tiles = tA + NUEVOS
assert len(tiles) == 16
CAMBIO = {'Ywmb': 'Ysqd', 'Yrtl': 'Ydrt', 'Yhdg': 'Ydrt'}
mapa_t = {i: tiles.index(CAMBIO.get(t, t)) for i, t in enumerate(tP)}


def vertice_p(x, y):
    v = bytearray(VP[y * wp + x])
    v[4] = (v[4] & 0xF0 & ~0x40) | mapa_t[v[4] & 15]                  # tile nuevo, sin agua
    ct = v[6] >> 4
    v[6] = ((0 if ct == 0 else 1) << 4) | (v[6] & 15)                 # cliffs del bioma actual
    agua = struct.unpack_from('<H', v, 2)[0] & ~0x4000                 # dentro del área jugable
    struct.pack_into('<H', v, 2, agua)
    return v


for y in range(OY - BANDA, OY + hp + BANDA):
    for x in range(OX - BANDA, OX + wp + BANDA):
        if y <= SW_TOP or not (0 <= x < w and y < h):
            continue
        px = min(max(x - OX, 0), wp - 1)
        py = min(max(y - OY, 0), hp - 1)
        V[y * w + x] = vertice_p(px, py)

b = bytearray(cab)
b += struct.pack('<i', 16) + ''.join(tiles).encode()
b += struct.pack('<i', 2) + ''.join(cA).encode()
b += struct.pack('<ii', w, h) + pos[8:]
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# Pathing (4 x 4 por casilla) y sombras.
wpm = bytearray((A / 'war3map.wpm').read_bytes())
wpmP = (P / 'war3map.wpm').read_bytes()
shd = bytearray((A / 'war3map.shd').read_bytes())
shdP = (P / 'war3map.shd').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
w4, h4 = struct.unpack_from('<ii', wpmP, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4) and (w4, h4) == ((wp - 1) * 4, (hp - 1) * 4)
assert len(shd) == W4 * H4 and len(shdP) == w4 * h4
x0j, y0j, x1j, y1j = (c * 4 for c in JUG)
for y in range((OY - BANDA) * 4, (OY + wp - 1 + BANDA) * 4):
    for x in range((OX - BANDA) * 4, (OX + wp - 1 + BANDA) * 4):
        if y < SW_TOP * 4 + 4 or not (0 <= x < W4 and y < H4):
            continue
        px, py = x - OX * 4, y - OY * 4
        dentro = 0 <= px < w4 and 0 <= py < h4
        if dentro:
            f = wpmP[16 + py * w4 + px]
            s = shdP[py * w4 + px]
        else:
            f, s = 0, 0
        if not (x0j <= px < x1j and y0j <= py < y1j):
            f |= 0x0E
        wpm[16 + y * W4 + x] = f
        shd[y * W4 + x] = s
(O / 'war3map.wpm').write_bytes(bytes(wpm))
(O / 'war3map.shd').write_bytes(bytes(shd))


# Doodads: se añaden los de pattack con +DY en Y y número de editor nuevo.
def lee_doo(p):
    b = p.read_bytes()
    ver, sub, n = struct.unpack_from('<iii', b, 4)
    o = 16
    R = []
    for _ in range(n):
        i = o
        o += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
        ns = struct.unpack_from('<i', b, o)[0]
        o += 4
        for _ in range(ns):
            k = struct.unpack_from('<i', b, o)[0]
            o += 4 + k * 8
        o += 4
        R.append(bytearray(b[i:o]))
    return b[:4], ver, sub, R, b[o:]


mg, ver, sub, RA, colaA = lee_doo(A / 'war3map.doo')
_, verP, subP, RP, colaP = lee_doo(P / 'war3map.doo')
assert (ver, sub) == (verP, subP) == (8, 11), (ver, sub, verP, subP)
assert struct.unpack_from('<ii', colaP, 0)[1] == 0          # pattack no tiene doodads especiales
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RA) + 1
for r in RP:
    y = struct.unpack_from('<f', r, 12)[0]
    struct.pack_into('<f', r, 12, y + DY)
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RA) + len(RP))
for r in RA + RP:
    d += r
d += colaA
(O / 'war3map.doo').write_bytes(bytes(d))
print('ciudad pegada:', len(RP), 'doodads,', 'tiles', tiles)
