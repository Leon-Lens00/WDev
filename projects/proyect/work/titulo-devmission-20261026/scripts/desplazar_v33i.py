#!/usr/bin/env python3
"""v33i (07/12/2026): sube todo el contenido del mapa DY (2048 = 16 casillas) dentro de la malla ampliada por Leon
(Viaje-Puntos-v33f-sin-decorado, 481×481, X -29696..31744, Y -32256..29184). Motivo: la interfaz va hasta 1583 al sur
del héroe y lo caminable llegaba a Y -31488 con el mundo en -31744 (cierre v33c, ocultado v33g).

Archivos de terreno (no toca el j; ver v33i.py):
- war3map.w3e: malla de Leon con las filas subidas DY/128; abajo se repite su fila 0. Las marcas de borde
  (0x4000) se quedan en su sitio absoluto (dependen del borde del mapa, no del contenido). Con --recortar quita el 17.º
  tile y el 3.er cliff (sin uso), como terreno_v32u.
- war3map.wpm: el de BASE, colocado en la malla nueva (+64 celdas al este, +16+DY/32 al norte); el resto sin paso (0x0A).
- war3map.doo: el de BASE con Y + DY; los especiales (en casillas) +16 en X y +(4 + DY/128) en Y.
- war3mapUnits.doo, war3map.w3r: Y + DY.
- war3map.w3i: el de BASE con límites de cámara, márgenes y tamaño jugable de Leon.
Uso: desplazar_v33i.py DIR_BASE W3E_LEON W3I_LEON SALIDA DY [--recortar]
"""
import struct
import sys
from pathlib import Path

B, W3E, W3I, S = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
DY = int(sys.argv[5])
RECORTAR = '--recortar' in sys.argv
assert DY % 512 == 0 and DY > 0
S.mkdir(parents=True, exist_ok=True)
FY = DY // 128

# ---- w3e ----
def lee_w3e(b):
    n = struct.unpack_from('<I', b, 13)[0]
    p = 17 + 4 * n
    c = struct.unpack_from('<I', b, p)[0]
    q = p + 4 + 4 * c
    w, h = struct.unpack_from('<II', b, q)
    ox, oy = struct.unpack_from('<ff', b, q + 8)
    return n, c, q, w, h, ox, oy


vieja = (B / 'war3map.w3e').read_bytes()
_, _, qv, wv, hv, oxv, oyv = lee_w3e(vieja)
b = W3E.read_bytes()
n, c, q, W, H, OX, OY = lee_w3e(b)
v0 = q + 16
assert len(b) == v0 + 7 * W * H
DI, DJ = int((oxv - OX) / 128), int((oyv - OY) / 128)
assert (oxv - OX) % 128 == 0 and (oyv - OY) % 128 == 0 and DI >= 0 and DJ >= 0
# la malla vieja debe estar intacta dentro de la de Leon (salvo marcas de borde)
def vert(x, w, i, j, base):
    k = base + 7 * (j * w + i)
    return x[k:k + 7]
dif = 0
for j in range(hv):
    for i in range(wv):
        a = bytearray(vert(vieja, wv, i, j, qv + 16)); z = bytearray(vert(b, W, i + DI, j + DJ, v0))
        a[3] &= 0xBF; z[3] &= 0xBF
        dif += a != z
assert dif == 0, dif
assert oyv + (hv - 1) * 128 + DY <= OY + (H - 1) * 128, 'no cabe arriba'
filas = [b[v0 + 7 * W * j:v0 + 7 * W * (j + 1)] for j in range(H)]
nuevas = []
for j in range(H):
    src = filas[max(0, j - FY)]
    pos = filas[j]
    fila = bytearray(src)
    for i in range(W):
        k = 7 * i
        fila[k + 3] = (fila[k + 3] & 0xBF) | (pos[k + 3] & 0x40)
    nuevas.append(bytes(fila))
cuerpo = b''.join(nuevas)
cab = b[:v0]
if RECORTAR:
    tiles = [b[17 + 4 * i:21 + 4 * i] for i in range(n)]
    p = 17 + 4 * n
    cliffs = [b[p + 4 + 4 * i:p + 8 + 4 * i] for i in range(c)]
    assert tiles[16:] == [b'Zbkl'] and cliffs[2:] == [b'CAdi'], (tiles, cliffs)
    assert max(cuerpo[7 * i + 4] & 0x0F for i in range(W * H)) <= 15
    assert {cuerpo[7 * i + 6] >> 4 for i in range(W * H)} <= {0, 1, 15}
    cab = b[:13] + struct.pack('<I', 16) + b''.join(tiles[:16]) + struct.pack('<I', 2) + b''.join(cliffs[:2]) + b[q:v0]
(S / 'war3map.w3e').write_bytes(cab + cuerpo)

# ---- wpm ----
x = (B / 'war3map.wpm').read_bytes()
pw, ph = struct.unpack_from('<II', x, 8)
assert (pw, ph) == ((wv - 1) * 4, (hv - 1) * 4)
NW, NH = (W - 1) * 4, (H - 1) * 4
ci, cj = DI * 4, DJ * 4 + DY // 32
m = bytearray(b'\x0a' * (NW * NH))
for j in range(ph):
    m[(j + cj) * NW + ci:(j + cj) * NW + ci + pw] = x[16 + j * pw:16 + (j + 1) * pw]
(S / 'war3map.wpm').write_bytes(x[:8] + struct.pack('<II', NW, NH) + bytes(m))

# ---- doo ----
x = bytearray((B / 'war3map.doo').read_bytes())
nd = struct.unpack_from('<i', x, 12)[0]
p = 16
for _ in range(nd):
    yv = struct.unpack_from('<f', x, p + 12)[0]
    struct.pack_into('<f', x, p + 12, yv + DY)
    p += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
    ns = struct.unpack_from('<i', x, p)[0]; p += 4
    for _ in range(ns):
        ni = struct.unpack_from('<i', x, p)[0]; p += 4 + 8 * ni
    p += 4
sv, sn = struct.unpack_from('<ii', x, p); p += 8
assert sv == 0
for _ in range(sn):
    xi, yi = struct.unpack_from('<ii', x, p + 8)
    struct.pack_into('<ii', x, p + 8, xi + DI, yi + DJ + FY)
    p += 16
assert p == len(x), (p, len(x))
(S / 'war3map.doo').write_bytes(bytes(x))

# ---- war3mapUnits.doo ----
x = bytearray((B / 'war3mapUnits.doo').read_bytes())
assert x[:4] == b'W3do' and struct.unpack_from('<ii', x, 4) == (8, 11)
nu = struct.unpack_from('<i', x, 12)[0]
# Sólo se admiten ubicaciones de inicio ('sloc', registros de 107-111 bytes según la versión del editor): se buscan por
# su id y se sube su Y (+12). Si aparecen otras unidades (p. ej. marcadores nPto del mapa de puntos), se recorren con
# el formato completo de 1.27b.
pos = []
i = 16
while True:
    i = x.find(b'sloc', i)
    if i < 0:
        break
    pos.append(i)
    i += 4
if len(pos) == nu:
    for i in pos:
        yv = struct.unpack_from('<f', x, i + 12)[0]
        struct.pack_into('<f', x, i + 12, yv + DY)
else:
    # Formato 1.27b (8, 11); el editor escribe algunas ubicaciones de inicio con un entero menos tras el nivel de
    # héroe: se prueba primero el formato completo y se acepta si el siguiente registro empieza por un id imprimible.
    def i32(q):
        return struct.unpack_from('<i', x, q)[0]

    def recorre(q, completo):
        ns = i32(q + 55); q += 59
        for _ in range(ns):
            q += 4 + 8 * i32(q)
        q += 12 + (12 if completo else 8)
        q += 4 + 8 * i32(q)
        q += 4 + 12 * i32(q)
        r = i32(q); q += 4
        if r == 0:
            q += 4
        elif r == 1:
            q += 8
        elif r == 2:
            q += 4 + 8 * i32(q)
        else:
            return None
        return q + 12
    p = 16
    for _ in range(nu):
        sig = None
        for completo in (True, False):
            q = recorre(p, completo)
            if q and (q == len(x) or (q + 4 <= len(x) and all(32 < ch < 127 for ch in x[q:q + 4]))):
                sig = q
                break
        assert sig, ('units.doo ilegible', p)
        yv = struct.unpack_from('<f', x, p + 12)[0]
        struct.pack_into('<f', x, p + 12, yv + DY)
        p = sig
    assert p == len(x), ('units.doo', p, len(x))
(S / 'war3mapUnits.doo').write_bytes(bytes(x))

# ---- w3r ----
x = bytearray((B / 'war3map.w3r').read_bytes())
ver, nr = struct.unpack_from('<ii', x, 0)
assert ver == 5
p = 8
for _ in range(nr):
    a, bo, ri, to = struct.unpack_from('<4f', x, p)
    struct.pack_into('<4f', x, p, a, bo + DY, ri, to + DY)
    p = x.index(b'\0', p + 16) + 1 + 4 + 4
    p = x.index(b'\0', p) + 1 + 4
assert p == len(x), (p, len(x))
(S / 'war3map.w3r').write_bytes(bytes(x))

# ---- w3i ----
def campos(x):
    i = 12
    for _ in range(4):
        i = x.index(b'\0', i) + 1
    return i
wt, wb = (B / 'war3map.w3i').read_bytes(), W3I.read_bytes()
it, ib = campos(wt), campos(wb)
w3i = wt[:it] + wb[ib:ib + 56] + wt[it + 56:]
assert len(w3i) == len(wt)
(S / 'war3map.w3i').write_bytes(w3i)
print('desplazado DY=%d: malla %dx%d, doodads %d (+%d especiales), unidades %d, regiones %d' % (DY, W, H, nd, sn, nu, nr))
