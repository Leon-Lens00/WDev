"""v32u (06/12/2026): pega Battlegrounds (girada) y ESD, tal como quedaron en v32t, en el hueco libre del oeste del
mapa de ajuste (ajustar4), para que Leon las acomode a mano.

- Origen: v32t (malla 481 x 481, origen -31744, -31744). Lo que v32t añadió a v32r en cada caja (casillas con paso o
  con doodad que no estaban en la base) define la arena; se reparte entre Battlegrounds (sur) y ESD (norte) por la
  semilla más cercana, y se amplía 3 casillas sin entrar a 3 casillas de lo ocupado de la base (Grom, etc.).
- Destino: casilla (DESTX, DEST_BG / DEST_ESD) de la malla de ajuste (449 x 449, origen -27648, -31744), dentro del
  mayor rectángulo libre (x 0..191, y 94..447), con aserto de que no pisa nada ocupado ni los menús.
- Se copian los vértices completos (7 bytes; misma lista de 16 tiles y 2 cliffs), el wpm por casilla, los doodads
  (con número de editor nuevo) y los especiales por casilla (las 4 rampas de ESD). Los doodads propios Dg**/De** de
  v32t se añaden al w3d. Los modelos (BG_*.mdx y el brasero sin luz) los añade el lanzador desde v32t.
Uso: agregar_bg_esd_v32u.py DIR_V32T DIR_V32R DIR_AJUSTE SALIDA
"""
import collections
import struct
import sys
from pathlib import Path

import numpy as np

TD, RD, AD, OUT = (Path(a) for a in sys.argv[1:5])
SOLO = sys.argv[5].split(',') if len(sys.argv) > 5 else ['BG', 'ESD']   # ajustar6: sólo ESD
OUT.mkdir(parents=True, exist_ok=True)
CAJA = {'BG': (17, 39, 166, 251), 'ESD': (18, 241, 176, 339)}   # casillas de v32t (x0, y0, x1, y1 inclusive)
DEST = {'BG': (3, 97), 'ESD': (3, 322)}                         # esquina mínima de lo nuevo en la malla de ajuste
MENUS = (192, 296, 280, 336)
R = 3


def malla(d):
    b = (d / 'war3map.w3e').read_bytes()
    nt = struct.unpack_from('<I', b, 13)[0]
    o = 17 + 4 * nt
    nc = struct.unpack_from('<I', b, o)[0]
    lista = b[13:o + 4 + 4 * nc]
    o += 4 + 4 * nc
    w, h = struct.unpack_from('<II', b, o)
    ox, oy = struct.unpack_from('<ff', b, o + 8)
    v = np.frombuffer(b, np.uint8, 7 * w * h, o + 16).reshape(h, w, 7).copy()
    assert o + 16 + 7 * w * h == len(b)
    return b[:o + 16], lista, w, h, ox, oy, v


def lee_doo(d):
    b = (d / 'war3map.doo').read_bytes()
    assert b[:4] == b'W3do' and struct.unpack_from('<II', b, 4) == (8, 11)
    n = struct.unpack_from('<I', b, 12)[0]
    o, R_ = 16, []
    for _ in range(n):
        s = o
        k = struct.unpack_from('<I', b, o + 42)[0]
        o += 46
        for _ in range(k):
            o += 4 + 8 * struct.unpack_from('<I', b, o)[0]
        o += 4
        R_.append(bytearray(b[s:o]))
    ve, ne = struct.unpack_from('<ii', b, o)
    assert len(b) == o + 8 + 16 * ne
    esp = [bytearray(b[o + 8 + 16 * i:o + 24 + 16 * i]) for i in range(ne)]
    return b[:16], R_, ve, esp


def wpm(d):
    b = (d / 'war3map.wpm').read_bytes()
    W, H = struct.unpack_from('<II', b, 8)
    return b[:16], np.frombuffer(b, np.uint8, W * H, 16).reshape(H, W).copy()


def ocupado(d):
    _, _, w, h, ox, oy, _ = malla(d)
    _, p = wpm(d)
    occ = ((p & 2) == 0).reshape(h - 1, 4, w - 1, 4).any(axis=(1, 3))
    _, rows, _, _ = lee_doo(d)
    for r in rows:
        x, y = struct.unpack_from('<ff', r, 8)
        cx, cy = int((x - ox) // 128), int((y - oy) // 128)
        if 0 <= cx < w - 1 and 0 <= cy < h - 1:
            occ[cy, cx] = True
    return occ


def dilata(m, r):
    o = m.copy()
    for _ in range(r):
        n = o.copy()
        n[1:] |= o[:-1]
        n[:-1] |= o[1:]
        n[:, 1:] |= o[:, :-1]
        n[:, :-1] |= o[:, 1:]
        o = n
    return o


cabT, listaT, wt, ht, oxt, oyt, VT = malla(TD)
cabA, listaA, wa, ha, oxa, oya, VA = malla(AD)
assert listaT == listaA, 'tiles o cliffs distintos'
_, _, wr, hr, oxr, oyr, _ = malla(RD)
OT, OR_, OA = ocupado(TD), ocupado(RD), ocupado(AD)
base = np.zeros_like(OT)
rx, ry = round((oxr - oxt) / 128), round((oyr - oyt) / 128)
base[ry:ry + OR_.shape[0], rx:rx + OR_.shape[1]] = OR_
nuevo = OT & ~base
caja = np.zeros_like(OT)
for x0, y0, x1, y1 in CAJA.values():
    caja[y0:y1 + 1, x0:x1 + 1] = True
nuevo &= caja
# Reparto: BG = filas < 241, ESD = filas > 251; las de en medio por la semilla más cercana (BFS en 4 direcciones).
etiqueta = np.zeros(OT.shape, np.int8)
semilla = {1: nuevo & (np.arange(OT.shape[0])[:, None] < 241), 2: nuevo & (np.arange(OT.shape[0])[:, None] > 251)}
zona = dilata(nuevo, R) & ~dilata(base, R) & caja
cola = collections.deque()
for k, s in semilla.items():
    for y, x in zip(*np.nonzero(s)):
        etiqueta[y, x] = k
        cola.append((y, x))
while cola:
    y, x = cola.popleft()
    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= yy < OT.shape[0] and 0 <= xx < OT.shape[1] and zona[yy, xx] and not etiqueta[yy, xx]:
            etiqueta[yy, xx] = etiqueta[y, x]
            cola.append((yy, xx))

_, PT = wpm(TD)
cabP, PA = wpm(AD)
cabD, RA, veA, espA = lee_doo(AD)
_, RT, _, espT = lee_doo(TD)
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RA) + 1
ocupa_dest = np.zeros_like(OA)
ids_doo = collections.Counter()
for nombre, k in (('BG', 1), ('ESD', 2)):
    if nombre not in SOLO:
        continue
    m = etiqueta == k
    ys, xs = np.nonzero(m & nuevo)
    dx, dy = DEST[nombre][0] - xs.min(), DEST[nombre][1] - ys.min()
    ys, xs = np.nonzero(m)
    X, Y = xs + dx, ys + dy
    assert X.min() >= 0 and Y.min() >= 0 and X.max() < wa - 1 and Y.max() < ha - 1, nombre
    assert not OA[Y, X].any(), nombre + ' pisa algo ocupado'
    assert not ocupa_dest[Y, X].any(), nombre + ' pisa la otra arena'
    assert not ((X >= MENUS[0]) & (X <= MENUS[2]) & (Y >= MENUS[1]) & (Y <= MENUS[3])).any(), nombre + ' en los menús'
    ocupa_dest[Y, X] = True
    for y, x in zip(ys, xs):
        VA[y + dy:y + dy + 2, x + dx:x + dx + 2] = VT[y:y + 2, x:x + 2]
        PA[4 * (y + dy):4 * (y + dy) + 4, 4 * (x + dx):4 * (x + dx) + 4] = PT[4 * y:4 * y + 4, 4 * x:4 * x + 4]
    DXw, DYw = oxa - oxt + 128 * dx, oya - oyt + 128 * dy
    n = 0
    for r in RT:
        x, y = struct.unpack_from('<ff', r, 8)
        cx, cy = int((x - oxt) // 128), int((y - oyt) // 128)
        if 0 <= cx < wt - 1 and 0 <= cy < ht - 1 and m[cy, cx]:
            e = bytearray(r)
            struct.pack_into('<ff', e, 8, x + DXw, y + DYw)
            assert (int((x + DXw - oxa) // 128), int((y + DYw - oya) // 128)) == (cx + dx, cy + dy)
            struct.pack_into('<i', e, len(e) - 4, sig)
            sig += 1
            RA.append(e)
            ids_doo[e[:4].decode('latin-1')] += 1
            n += 1
    ne = 0
    for e in espT:
        tx, ty = struct.unpack_from('<ii', e, 8)
        if 0 <= tx < wt - 1 and 0 <= ty < ht - 1 and m[ty, tx]:
            f = bytearray(e)
            struct.pack_into('<ii', f, 8, tx + dx, ty + dy)
            espA.append(f)
            ne += 1
    print(nombre, 'casillas', int(m.sum()), 'desplazamiento en casillas', int(dx), int(dy),
          'x', int(X.min()), int(X.max()), 'y', int(Y.min()), int(Y.max()), 'doodads', n, 'especiales', ne)

(OUT / 'war3map.w3e').write_bytes(cabA + VA.tobytes())
(OUT / 'war3map.wpm').write_bytes(cabP + PA.tobytes())
(OUT / 'war3map.doo').write_bytes(cabD[:12] + struct.pack('<I', len(RA)) + b''.join(RA) +
                                  struct.pack('<ii', veA, len(espA)) + b''.join(espA))

# w3d: los doodads propios de v32t que use lo pegado y no estén en el mapa (Dg**, De**), copiados tal cual.
def tabla(b):
    n0 = struct.unpack_from('<I', b, 4)[0]
    o = 8
    def salta(o, n):
        ent = {}
        for _ in range(n):
            s = o
            new = b[o + 4:o + 8].decode('latin-1')
            m = struct.unpack_from('<I', b, o + 8)[0]
            o += 12
            for _ in range(m):
                t = struct.unpack_from('<I', b, o + 4)[0]
                o += 16
                o = (b.index(b'\0', o) + 1 if t == 3 else o + 4) + 4
            ent[new] = b[s:o]
        return o, ent
    o, _ = salta(o, n0)
    p1 = o
    n1 = struct.unpack_from('<I', b, o)[0]
    o, ent = salta(o + 4, n1)
    assert o == len(b)
    return p1, n1, ent


wdA = (AD / 'war3map.w3d').read_bytes()
p1, n1, entA = tabla(wdA)
_, _, entT = tabla((TD / 'war3map.w3d').read_bytes())
falta = sorted(i for i in ids_doo if i in entT and i not in entA)
for i in ids_doo:
    if i in entA and i in entT:
        assert entA[i] == entT[i], i + ' distinto en el mapa'
(OUT / 'war3map.w3d').write_bytes(wdA[:p1] + struct.pack('<I', n1 + len(falta)) + wdA[p1 + 4:] +
                                  b''.join(entT[i] for i in falta))
print('w3d: propios añadidos', len(falta), falta)
print('doodads por tipo', ids_doo.most_common(12), 'total doo', len(RA))
