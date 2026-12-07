#!/usr/bin/env python3
"""Pega el recinto marino de Dev Us Dimensional v0.76a en el hueco libre del sureste de la malla grande (06/12/2026).

Leon: "vamos a traer terreno mientras, de aqui /home/snz/Descargas/Dev Us Dimensional v0.76a.w3x esta a la derecha
superior, esta incluso rodeado el area por obstaculos de ruta en un cuadrado, usaras esa referencia para traer el mapa".
Copia de los miembros en puntos/dimensional076a-terreno (SHA256SUMS). Malla grande sin cambios (353 x 449, -15360,
-31744): nada de lo que existe se mueve.
- El cuadrado de 258 bloqueadores YTfc del original va de X 3136..11968 e Y 6848..15168 (vértices 152,5..221,5 y
  181,5..246,5). Recorte con 6 vértices de mar alrededor: x 146..227, y 175..252 (82 x 78). El vértice (146, 175) va al
  (251, 43) de la malla grande: +14464 en X, -32256 en Y (múltiplos de 128). Los pasillos que salían del cuadrado
  (oeste y noreste) quedan cortados en el borde del recorte.
- Casillas con paso: las de dentro del cuadrado (x 152..221, y 181..246) tal cual; el resto sin paso.
- Tiles: Zdrt, Zgrs y Zbks ya están; Zdtr ocupa el hueco de Bdrg (índice 1, sin uso en la malla ni en el script);
  Zdrg (439 vértices) pasa a Adrg (tierra con hierba). Cliffs CZdi/CZlb iguales (todo el recorte es cliff 0).
- Doodads del recorte: tipos del juego tal cual, salvo LWw0 (cascada; nuestro mapa la tiñe de azul) -> Ddm0 sin tinte.
  La puerta del pasillo oeste (LTg3 con banderas 0, la creaba su script) no se copia; las otras dos del pasillo
  noreste quedan cerradas. Propios: D006 (arco de coral sin paso, escalado) -> Ddm6; D007 (planta sin paso) -> Ddm7. Sin sombras (v32n ya no
  lleva war3map.shd). Las unidades del original no se copian.
Leon: "ponlas en el agua alrededor, nuestras unidades de waves deberán ser capaces de nadar en aguas profundas y unas
cuantas dentro del mapa": sin los 258 bloqueadores YTfc del cuadrado (todo lo caminable del recinto se alcanza nadando
desde el mar del borde). Fuera del cuadrado el wpm queda sin paso a pie ni en vuelo, con su agua.
Uso: dimensional_pegar.py DIR_MAPA DIR_DIM DIR_SALIDA
  DIR_MAPA: war3map.w3e/wpm/doo/w3d de la base (v32n); DIR_DIM: copia del original; salida: los cuatro.
"""
import struct
import sys
from pathlib import Path

M, G, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
O.mkdir(parents=True, exist_ok=True)
OX, OY = 251, 43                       # vértice de la malla grande para (CX0, CY0)
CX0, CY0, CX1, CY1 = 146, 175, 227, 252
JUG = (152, 181, 222, 247)             # casillas con paso (x0, y0, x1, y1), extremos excluidos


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
    return b[:o], t, c, w, h, ox, oy, [bytearray(b[o + 7 * i:o + 7 * i + 7]) for i in range(w * h)]


cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e')
_, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(G / 'war3map.w3e')
assert (w, h, ox, oy) == (353, 449, -15360., -31744.), (w, h, ox, oy)
assert (wg, hg, oxg, oyg) == (257, 257, -16384., -16384.)
assert cM == cG == ['CZdi', 'CZlb'], (cM, cG)
TM = ['Zdrt', 'Bdrg', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Adrt', 'Agrs', 'Adrg', 'Ybtl',
      'Ysqd', 'Ygsb']
assert tM == TM, tM
assert tG == ['Zdrt', 'Zdtr', 'Zdrg', 'Zbks', 'Zsan', 'Zbkl', 'Ztil', 'Zgrs', 'Zvin'], tG
assert not any(v[4] & 15 == 1 for v in VM), 'Bdrg en uso'
TN = list(TM)
TN[1] = 'Zdtr'
k = cab.index(b'Bdrg')
cab = cab[:k] + b'Zdtr' + cab[k + 4:]
equiv = {'Zdrt': 'Zdrt', 'Zdtr': 'Zdtr', 'Zdrg': 'Adrg', 'Zbks': 'Zbks', 'Zgrs': 'Zgrs'}
DX = ox + OX * 128 - (oxg + CX0 * 128)
DY = oy + OY * 128 - (oyg + CY0 * 128)
assert (DX, DY) == (14464., -32256.), (DX, DY)
assert OX - 4 >= 15 and OX + (CX1 - CX0) <= w - 1 - 15 and OY - 4 >= 15

wpm = (M / 'war3map.wpm').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4)
for y in range((OY - 4) * 4, (OY + CY1 - CY0 + 4) * 4):
    fila = wpm[16 + y * W4 + (OX - 4) * 4:16 + y * W4 + (OX + CX1 - CX0 + 4) * 4]
    assert all(f & 0x02 for f in fila), ('el hueco tiene paso en la fila', y)

V = list(VM)
usados = set()
for y in range(CY0, CY1 + 1):
    for x in range(CX0, CX1 + 1):
        v = bytearray(VG[y * wg + x])
        assert v[6] >> 4 == 0
        t = tG[v[4] & 15]
        usados.add(t)
        v[4] = (v[4] & 0xF0) | TN.index(equiv[t])
        V[(y - CY0 + OY) * w + (x - CX0 + OX)] = v
assert usados <= set(equiv), usados
b = bytearray(cab)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

wpmG = (G / 'war3map.wpm').read_bytes()
w4, h4 = struct.unpack_from('<ii', wpmG, 8)
assert (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
pw = bytearray(wpm)
x0j, y0j, x1j, y1j = (c * 4 for c in JUG)
for py in range(CY0 * 4, CY1 * 4):
    for px in range(CX0 * 4, CX1 * 4):
        f = wpmG[16 + py * w4 + px]
        if not (x0j <= px < x1j and y0j <= py < y1j):
            f |= 0x0E
        pw[16 + (py - CY0 * 4 + OY * 4) * W4 + (px - CX0 * 4 + OX * 4)] = f
(O / 'war3map.wpm').write_bytes(bytes(pw))


# --- w3d: tres tipos nuevos (con variación: formato con nivel) ---
def campo(cid, valor, var=0):
    if isinstance(valor, str):
        ty, v = 3, valor.encode() + b'\0'
    elif isinstance(valor, float):
        ty, v = 2, struct.pack('<f', valor)
    else:
        ty, v = 0, struct.pack('<i', valor)
    return cid.encode() + struct.pack('<Iii', ty, var, 0) + v + b'\0\0\0\0'


DOOD = [('Ddm0', 'LWw0', [('dnam', 'Cascada (Dimensional)')]),
        ('Ddm6', 'ZWca', [('dnam', 'Arco de coral (Dimensional)'), ('dmas', 10.0), ('dmis', 0.1), ('dptx', ' '),
                          ('dfxr', -1.0)]),
        ('Ddm7', 'ZPvp', [('dnam', 'Planta (Dimensional)'), ('dptx', ' ')])]
CAMBIO = {'LWw0': 'Ddm0', 'D006': 'Ddm6', 'D007': 'Ddm7'}
wd = (M / 'war3map.w3d').read_bytes()
ver = struct.unpack_from('<I', wd, 0)[0]
n0 = struct.unpack_from('<I', wd, 4)[0]
p = 8
for _ in range(n0):  # tabla de originales: saltar
    m = struct.unpack_from('<I', wd, p + 8)[0]
    p += 12
    for _ in range(m):
        t = struct.unpack_from('<I', wd, p + 4)[0]
        p += 16
        p = wd.index(b'\0', p) + 1 if t == 3 else p + 4
        p += 4
n1 = struct.unpack_from('<I', wd, p)[0]
cuerpo = wd[p + 4:]
for cod, _, _ in DOOD:
    assert cod.encode() not in wd, cod
nuevos = b''.join(base.encode() + cod.encode() + struct.pack('<I', len(c)) + b''.join(campo(*x) for x in c)
                  for cod, base, c in DOOD)
(O / 'war3map.w3d').write_bytes(wd[:p] + struct.pack('<I', n1 + len(DOOD)) + cuerpo + nuevos)


# --- doo ---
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
x0w, x1w = oxg + CX0 * 128, oxg + CX1 * 128
y0w, y1w = oyg + CY0 * 128, oyg + CY1 * 128
hx0, hx1 = x0w + DX, x1w + DX
hy0, hy1 = y0w + DY, y1w + DY
assert not any(hx0 - 512 <= struct.unpack_from('<f', r, 8)[0] <= hx1 + 512 and
               hy0 - 512 <= struct.unpack_from('<f', r, 12)[0] <= hy1 + 512 for r in RM), 'hueco con doodads'
eid = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos, cuenta = [], {}
for r in RG:
    x, y = struct.unpack_from('<ff', r, 8)
    if not (x0w <= x <= x1w and y0w <= y <= y1w):
        continue
    tid = r[:4].decode('latin-1')
    if tid == 'YTfc':  # sin el cuadrado de bloqueadores: las oleadas (anfibias) entran nadando desde el mar
        continue
    if r[36] == 0:  # oculto y sin paso: la puerta LTg3 del pasillo oeste que su script abría y cerraba
        assert tid == 'LTg3', tid
        continue
    assert not tid.startswith(('D0', 'B0')) or tid in CAMBIO, tid
    r = bytearray(r)
    if tid in CAMBIO:
        r[:4] = CAMBIO[tid].encode()
    struct.pack_into('<ff', r, 8, x + DX, y + DY)
    struct.pack_into('<i', r, len(r) - 4, eid)
    eid += 1
    cuenta[r[:4].decode()] = cuenta.get(r[:4].decode(), 0) + 1
    nuevos.append(r)
(O / 'war3map.doo').write_bytes(mg + struct.pack('<iii', ver, sub, len(RM) + len(nuevos)) + b''.join(RM) +
                                b''.join(nuevos) + colaM)
print('doodads nuevos', len(nuevos), sorted(cuenta.items(), key=lambda x: -x[1]))
print('desplazamiento', DX, DY, '; cuadrado en X', 3136 + DX, '..', 11968 + DX, ', Y', 6848 + DY, '..', 15168 + DY)
