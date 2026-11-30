#!/usr/bin/env python3
"""v25s (26/11/2026): terreno de Village Protectors desde el guardado de Leon (puntos/guardado-vp-1747, 17:47).
Leon: "los cliff que tiene ahora no son los correctos ... el de village lleva el deforme" y "borre zonas inecesarias
que eran decoracion o sin acceso". Se parte del pegado al sur (vp_pegar_sur.py, DIR_SUR) y se toma de su guardado:
- w3e: las 176 filas del sur (VP) tal cual las dejó el editor, con todos los cliffs en el tipo 0 (CZdi, "Cliffs",
  natural); en su guardado eran CZlb (ciudad) y CYsq, que el editor añadió. Lista de tiles y cliffs: la del pegado
  (Zbkl, el tile 16 que añadió el editor, no lo usa ningún vértice). El norte queda como en el pegado (v25q).
- wpm y shd: filas del sur del guardado; norte del pegado.
- doo: doodads con Y < -9216 (VP) y rampas especiales con casilla Y < 176 del guardado; el resto del pegado.
Uso: vp_leon_v25s.py DIR_SUR DIR_LEON DIR_SALIDA
"""
import struct
import sys
from pathlib import Path

A, L, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
O.mkdir(parents=True, exist_ok=True)
ADD = 176
YSUR = -9216.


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


cab, tA, cA, w, h, ox, oy, VA = lee_w3e(A / 'war3map.w3e')
_, tL, cL, wl, hl, oxl, oyl, VL = lee_w3e(L / 'war3map.w3e')
assert (w, h, ox, oy) == (wl, hl, oxl, oyl) == (353, 449, -15360., -31744.)
assert tL[:16] == tA and len(tL) <= 17 and cL[:2] == cA == ['CZdi', 'CZlb'], (tL, cL)
assert all(v[4] & 15 < 16 for v in VL), 'el guardado usa el tile 16'
cambiados = 0
V = []
for i in range(w * h):
    if i // w < ADD:
        v = bytearray(VL[i])
        if v[6] >> 4:
            cambiados += 1
        v[6] &= 0x0F
        V.append(v)
    else:
        V.append(VA[i])
b = bytearray(cab)
b += struct.pack('<i', len(tA)) + ''.join(tA).encode()
b += struct.pack('<i', len(cA)) + ''.join(cA).encode()
b += struct.pack('<iiff', w, h, ox, oy)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# Pathing y sombras.
wA, wL = (A / 'war3map.wpm').read_bytes(), (L / 'war3map.wpm').read_bytes()
sA, sL = (A / 'war3map.shd').read_bytes(), (L / 'war3map.shd').read_bytes()
W4, H4 = struct.unpack_from('<ii', wA, 8)
assert (W4, H4) == struct.unpack_from('<ii', wL, 8) == ((w - 1) * 4, (h - 1) * 4) and wA[:16] == wL[:16]
n = ADD * 4 * W4
# El editor recalcula el pathing sin la máscara del pegado: fuera de la zona con paso de VP (casillas 10..150 x
# 6..154 de VP = 106..246 x 16..164 de la malla), sin paso, como en vp_pegar_sur.py.
OX, OY, CX0, CY0 = 104, 14, 8, 4
x0j, y0j, x1j, y1j = ((c - d) * 4 for c, d in ((10 + OX, CX0), (6 + OY, CY0), (150 + OX, CX0), (154 + OY, CY0)))
sur4 = bytearray(wL[16:16 + n])
for y in range(ADD * 4):
    for x in range(W4):
        if not (x0j <= x < x1j and y0j <= y < y1j):
            sur4[y * W4 + x] |= 0x0E
pw = wA[:16] + bytes(sur4) + wA[16 + n:]
ps = sL[:n] + sA[n:]
assert len(pw) == len(wA) and len(ps) == len(sA)
(O / 'war3map.wpm').write_bytes(pw)
(O / 'war3map.shd').write_bytes(ps)
paso_norte = sum(1 for x, y in zip(wA[16 + n:], wL[16 + n:]) if x != y)


def lee_doo(p):
    b = p.read_bytes()
    ver, sub, n = struct.unpack_from('<iii', b, 4)
    o = 16
    R = []
    for _ in range(n):
        i = o
        o += 42
        ns = struct.unpack_from('<i', b, o)[0]
        o += 4
        for _ in range(ns):
            k = struct.unpack_from('<i', b, o)[0]
            o += 4 + k * 8
        o += 4
        R.append(b[i:o])
    return b[:4], ver, sub, R, b[o:]


mg, ver, sub, RA, colaA = lee_doo(A / 'war3map.doo')
_, verL, subL, RL, colaL = lee_doo(L / 'war3map.doo')
assert (ver, sub) == (verL, subL) == (8, 11)
sur = lambda r: struct.unpack_from('<f', r, 12)[0] < YSUR
norte = [r for r in RA if not sur(r)]
assert len(norte) == len([r for r in RL if not sur(r)]), 'el guardado cambió doodads del norte'
vp = [bytearray(r) for r in RL if sur(r)]
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in norte) + 1
for r in vp:
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
esp = []
for cola, deSur in ((colaA, False), (colaL, True)):
    v0, ne = struct.unpack_from('<ii', cola, 0)
    assert v0 == 0 and len(cola) == 8 + 16 * ne
    for i in range(ne):
        e = cola[8 + 16 * i:24 + 16 * i]
        if (struct.unpack_from('<i', e, 12)[0] < ADD) == deSur:
            esp.append(e)
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(norte) + len(vp))
for r in norte + vp:
    d += r
d += struct.pack('<ii', 0, len(esp)) + b''.join(esp)
(O / 'war3map.doo').write_bytes(bytes(d))
(O / 'war3map.w3i').write_bytes((A / 'war3map.w3i').read_bytes())
print('VP de Leon:', cambiados, 'vértices de cliff a CZdi;', len(vp), 'doodads de VP (antes',
      len([r for r in RA if sur(r)]), ');', len(esp), 'rampas; pathing del norte distinto en el guardado:', paso_norte)
