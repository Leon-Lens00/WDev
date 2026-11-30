#!/usr/bin/env python3
"""Terreno de v22x (23/11/2026): Swamped de v22w + la ciudad de pattack130 al norte, del guardado de Leon.

Leon: "sera por nuestra intro, de momento useamos ese nuevo terreno como predeterminado". El guardado
`puntos/guardado-ciudad-1048/` (Ciudad-Recortado.w3x, SHA-256 9fc7c547…) tiene 224 × 272 casillas con el origen de
Swamped (-15360, -9216): las coordenadas del mundo no cambian.
- w3e: filas de vértices 0..159 de v22w (su terreno ya procesado: franjas selladas, menús, tutorial); la fila 160
  (costura con los cliffs que Leon añadió) del guardado donde Leon la cambió, si no de v22w; filas 161.. del guardado.
  La marca de borde (0x4000) de todo el mapa, la del guardado. Lista de tiles del guardado (16; las 10 primeras son las
  de v22w en el mismo orden) y cliffs CZdi/CZlb (el guardado añadía CYsq sin usarlo).
- wpm y shd: casillas 0..158 de v22w, el resto del guardado.
- doo: los de v22w (con sus especiales) + los del guardado al norte de Y 11264 (la ciudad), con id de editor nuevo.
- w3i: el de v22w con los límites de cámara, márgenes y área jugable del guardado.
Uso: terreno_v22x.py DIR_V22W DIR_GUARDADO DIR_P14G DIR_SALIDA   (DIR_P14G: w3e de Swamped-Puntos-v14g, para saber
qué vértices cambió Leon en la fila 160)
"""
import struct
import sys
from pathlib import Path

V, G, B, O = (Path(a) for a in sys.argv[1:5])
O.mkdir(parents=True, exist_ok=True)
Y_CIUDAD = 11264.


def w3e(p):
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


cab, tv, cv, wv, hv, oxv, oyv, VV = w3e(V / 'war3map.w3e')
_, tg, cg, wg, hg, oxg, oyg, VG = w3e(G / 'war3map.w3e')
_, _, _, wb, hb, _, _, VB = w3e(B / 'war3map.w3e')
assert (wv, hv, wb, hb, wg, hg) == (225, 161, 225, 161, 225, 273) and (oxv, oyv) == (oxg, oyg) == (-15360., -9216.)
assert tg[:10] == tv and len(tg) == 16 and cv == ['CZdi', 'CZlb'] and cg[:2] == cv
assert all(v[6] >> 4 in (0, 1) for v in VG), 'el guardado usa un tercer cliff'


def sinb(v):
    v = bytearray(v)
    v[3] &= ~0x40
    return bytes(v)


out = []
fila160 = 0
for y in range(hg):
    for x in range(wg):
        g = VG[y * wg + x]
        if y < 160:
            v = bytearray(VV[y * wv + x])
        elif y == 160:
            if sinb(g) != sinb(VB[y * wb + x]):
                v = bytearray(g)
                fila160 += 1
            else:
                v = bytearray(VV[y * wv + x])
        else:
            v = bytearray(g)
        v[3] = (v[3] & ~0x40) | (g[3] & 0x40)
        out.append(v)
b = bytearray(cab) + struct.pack('<i', 16) + ''.join(tg).encode() + struct.pack('<i', 2) + ''.join(cv).encode()
b += struct.pack('<iiff', wg, hg, oxg, oyg)
for v in out:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# wpm y shd.
for nom, cabz in (('war3map.wpm', 16), ('war3map.shd', 0)):
    a = (V / nom).read_bytes()
    g = bytearray((G / nom).read_bytes())
    W4 = (wg - 1) * 4
    assert len(a) == cabz + W4 * (hv - 1) * 4 and len(g) == cabz + W4 * (hg - 1) * 4
    n = 159 * 4 * W4
    g[cabz:cabz + n] = a[cabz:cabz + n]
    (O / nom).write_bytes(bytes(g))


# Doodads.
def doo(p):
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


mg, ver, sub, RV, colaV = doo(V / 'war3map.doo')
_, verg, subg, RG, _ = doo(G / 'war3map.doo')
assert (ver, sub) == (verg, subg)
ciudad = [r for r in RG if struct.unpack_from('<f', r, 12)[0] > Y_CIUDAD]
assert all(struct.unpack_from('<f', r, 12)[0] < Y_CIUDAD for r in RV)
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RV) + 1
for r in ciudad:
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RV) + len(ciudad))
for r in RV + ciudad:
    d += r
d += colaV
(O / 'war3map.doo').write_bytes(bytes(d))

# w3i: límites de cámara, márgenes y área jugable del guardado.
def pos_lim(b):
    q = 12
    for _ in range(4):
        q = b.index(b'\0', q) + 1
    return q


iv = bytearray((V / 'war3map.w3i').read_bytes())
ig = (G / 'war3map.w3i').read_bytes()
qv, qg = pos_lim(iv), pos_lim(ig)
viejo = struct.unpack_from('<8f6i', iv, qv)
nuevo = struct.unpack_from('<8f6i', ig, qg)
assert viejo[8:] == (15, 10, 15, 12, 199, 133) and nuevo[8:] == (15, 10, 15, 12, 199, 245), (viejo, nuevo)
iv[qv:qv + 56] = ig[qg:qg + 56]
(O / 'war3map.w3i').write_bytes(bytes(iv))
print('terreno v22x:', wg, 'x', hg, 'vértices; fila 160 de Leon:', fila160, '; doodads', len(RV), '+', len(ciudad))
