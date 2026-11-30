#!/usr/bin/env python3
"""Pega Gold Port 2.8.2 al este del mapa (Swamped + ciudad de pattack) como tercera arena (24/11/2026).

Leon: "Prepara grupos wave de unidades y trae ese terreno"; elegido: Gold Port como arena predeterminada, liberar 2 tiles
poco usados. Origen del mapa sin cambios (-15360, -9216): nada de lo que existe se mueve.
- Malla: de 225 x 273 a 353 x 273 vértices (352 x 272 casillas). El vértice (0, 0) de Gold Port va en (224, 170):
  +21504 en X y +18688 en Y. Su zona jugable (casillas 8..117 x 1..91 del original) queda en X 14336..28416,
  Y 12672..24320, a la altura de la ciudad.
- Tiles: Ztil (123 vértices) y Zbkl (182), los menos usados, pasan a Zbks; sus huecos los ocupan Yhdg y Yrtl de Gold
  Port. El resto de tiles de Gold Port ya está en la lista.
- Cliffs: los del bioma actual (como la ciudad): todos los de Gold Port (CYsq) -> CZlb.
- Gold Port conserva su agua, rampas, capas y su borde negro; lo que rodea Gold Port en las columnas nuevas es borde
  sin agua.
- Pathing y sombras por casilla; las casillas no jugables de Gold Port y las de relleno, sin paso (a pie, volando,
  construir).
- Doodads: los 1726 de Gold Port con el desplazamiento y número de editor nuevo (Gold Port no tiene especiales).
- w3i: márgenes 15/10/15/10 (a la derecha y arriba, los de Gold Port), área jugable 327 x 247, cámara con los márgenes
  de siempre (512 a los lados, 256 arriba y abajo).
Uso: goldport_pegar.py DIR_MAPA DIR_GOLDPORT W3I_BASE DIR_SALIDA
  DIR_MAPA: w3e/wpm/shd/doo del mapa actual; DIR_GOLDPORT: los de Gold Port; W3I_BASE: w3i a ajustar.
"""
import struct
import sys
from pathlib import Path

M, G, I3, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
O.mkdir(parents=True, exist_ok=True)
OX, OY = 224, 170                   # vértice de la malla grande para el (0, 0) de Gold Port
NW = 353                            # vértices de ancho del mapa nuevo
JUG = (8, 1, 118, 92)               # casillas jugables de Gold Port (x0, y0, x1, y1), márgenes 8/10/1/4
MAR = (15, 10, 15, 10)


def lee_w3e(p):
    b = p.read_bytes()
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    t = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    c = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    w, h, ox, oy = struct.unpack_from('<iiff', b, o)
    o += 16
    assert o + 7 * w * h == len(b)
    return b[:13], t, c, w, h, ox, oy, [bytearray(b[o + 7 * i:o + 7 * i + 7]) for i in range(w * h)]


cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e')
_, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(G / 'war3map.w3e')
assert (w, h, ox, oy) == (225, 273, -15360., -9216.), (w, h, ox, oy)
assert (wg, hg, oxg, oyg) == (129, 97, -8192., -6144.)
assert cM == ['CZdi', 'CZlb'] and cG == ['CYdi', 'CYsq'], (cM, cG)
assert OY + hg <= h
DX = ox + OX * 128 - oxg
DY = oy + OY * 128 - oyg
assert (DX, DY) == (21504., 18688.), (DX, DY)

# Tiles: Ztil y Zbkl -> Zbks; sus casillas de la lista, para Yhdg y Yrtl.
tiles = list(tM)
fuera = {'Ztil': 'Zbks', 'Zbkl': 'Zbks'}
for viejo, nuevo in fuera.items():
    i, j = tiles.index(viejo), tiles.index(nuevo)
    for v in VM:
        if v[4] & 15 == i:
            v[4] = (v[4] & 0xF0) | j
tiles[tiles.index('Ztil')] = 'Yhdg'
tiles[tiles.index('Zbkl')] = 'Yrtl'
assert len(tiles) == 16 and len(set(tiles)) == 16
mapa_t = {i: tiles.index(t) for i, t in enumerate(tG)}


def vert_gp(x, y, borde=False):
    v = bytearray(VG[y * wg + x])
    v[4] = (v[4] & 0xF0) | mapa_t[v[4] & 15]
    v[6] = (1 << 4) | (v[6] & 15)                                      # CYsq (y 15 suelto) -> CZlb
    if borde:
        v[4] &= ~0x40                                                  # sin agua
        a = struct.unpack_from('<H', v, 2)[0] | 0x4000
        struct.pack_into('<H', v, 2, a)
    return v


V = []
for y in range(h):
    for x in range(NW):
        gx, gy = x - OX, y - OY
        if 0 <= gx < wg and 0 <= gy < hg:
            V.append(vert_gp(gx, gy))
        elif x < w:
            V.append(VM[y * w + x])
        else:
            V.append(vert_gp(min(max(gx, 0), wg - 1), min(max(gy, 0), hg - 1), borde=True))
b = bytearray(cab)
b += struct.pack('<i', 16) + ''.join(tiles).encode()
b += struct.pack('<i', 2) + ''.join(cM).encode()
b += struct.pack('<iiff', NW, h, ox, oy)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# Pathing (4 x 4 por casilla) y sombras.
wpm = (M / 'war3map.wpm').read_bytes()
wpmG = (G / 'war3map.wpm').read_bytes()
shd = (M / 'war3map.shd').read_bytes()
shdG = (G / 'war3map.shd').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
w4, h4 = struct.unpack_from('<ii', wpmG, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4) and (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
assert len(shd) == W4 * H4 and len(shdG) == w4 * h4
N4 = (NW - 1) * 4
x0j, y0j, x1j, y1j = (c * 4 for c in JUG)
pw = bytearray(wpm[:16])
struct.pack_into('<ii', pw, 8, N4, H4)
ps = bytearray()
for y in range(H4):
    fila = bytearray(N4)
    fs = bytearray(N4)
    fila[:W4] = wpm[16 + y * W4:16 + (y + 1) * W4]
    fs[:W4] = shd[y * W4:(y + 1) * W4]
    for x in range(OX * 4, N4):
        px, py = x - OX * 4, y - OY * 4
        if 0 <= px < w4 and 0 <= py < h4:
            f = wpmG[16 + py * w4 + px]
            s = shdG[py * w4 + px]
            if not (x0j <= px < x1j and y0j <= py < y1j):
                f |= 0x0E
        elif x < W4:
            continue
        else:
            f, s = 0x0E, 0
        fila[x] = f
        fs[x] = s
    pw += fila
    ps += fs
(O / 'war3map.wpm').write_bytes(bytes(pw))
(O / 'war3map.shd').write_bytes(bytes(ps))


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


mg, ver, sub, RM, colaM = lee_doo(M / 'war3map.doo')
_, verG, subG, RG, colaG = lee_doo(G / 'war3map.doo')
assert (ver, sub) == (verG, subG) == (8, 11)
assert struct.unpack_from('<ii', colaG, 0)[1] == 0
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
for r in RG:
    x, y = struct.unpack_from('<ff', r, 8)
    struct.pack_into('<ff', r, 8, x + DX, y + DY)
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RM) + len(RG))
for r in RM + RG:
    d += r
d += colaM
(O / 'war3map.doo').write_bytes(bytes(d))

# w3i: área jugable y límites de cámara.
i3 = bytearray(I3.read_bytes())
q = 12
for _ in range(4):
    q = i3.index(b'\0', q) + 1
viejo = struct.unpack_from('<8f6i', i3, q)
assert viejo[8:] == (15, 10, 15, 12, 199, 245), viejo
L, R, B, T = MAR
jx0, jx1 = ox + L * 128, ox + (NW - 1 - R) * 128
jy0, jy1 = oy + B * 128, oy + (h - 1 - T) * 128
cl, cr, cb, ct = jx0 + 512, jx1 - 512, jy0 + 256, jy1 - 256
struct.pack_into('<8f6i', i3, q, cl, cb, cr, ct, cl, ct, cr, cb, L, R, B, T, NW - 1 - L - R, h - 1 - B - T)
(O / 'war3map.w3i').write_bytes(bytes(i3))
print('Gold Port pegado:', NW, 'x', h, 'vértices;', len(RG), 'doodads; tiles', tiles)
print('jugable', jx0, jy0, jx1, jy1, '; cámara', cl, cb, cr, ct)
print('Gold Port jugable X', oxg + JUG[0] * 128 + DX, oxg + JUG[2] * 128 + DX, 'Y', oyg + JUG[1] * 128 + DY,
      oyg + JUG[3] * 128 + DY)
