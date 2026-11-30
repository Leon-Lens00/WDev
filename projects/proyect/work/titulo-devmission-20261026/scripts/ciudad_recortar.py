#!/usr/bin/env python3
"""Recorta el mapa de 480 x 480 a Swamped + la ciudad, con los bordes de los dos mapas originales (23/11/2026).

Leon al abrir Ciudad-Puntos.w3x: "el mapa esta con terreno adicional, crees que lo puedes recortar? o agregar
pendientes alredor como limites del mapa original".
- Recorte: vértices x 132..356 e y 180..452 del mapa ampliado (225 x 273). El origen vuelve a ser el de Swamped
  (-15360, -9216): las coordenadas del mundo no cambian y los doodads especiales vuelven a sus casillas originales.
- Borde negro (bandera 0x4000 del vértice): Swamped con el de su mapa original (Swamped-Puntos-v14g), la ciudad con
  el de pattack y todo lo demás (agua entre las dos) como borde.
- Pathing: fuera de Swamped y de la zona jugable de la ciudad, sin paso.
- w3i: márgenes 15/10/15/12 como Swamped; área jugable 199 x 245; límites de cámara con los mismos márgenes que el
  original (512 a los lados, 256 arriba y abajo).
Uso: ciudad_recortar.py DIR_CIUDAD DIR_AMPLIADO DIR_PATTACK DIR_ORIGINAL DIR_SALIDA
  DIR_CIUDAD: salida de ciudad_pegar.py; DIR_AMPLIADO: w3i y war3mapUnits.doo de Ciudad-Ampliar;
  DIR_ORIGINAL: w3e de Swamped-Puntos-v14g.
"""
import struct
import sys
from pathlib import Path

C, A, P, G, O = (Path(a) for a in sys.argv[1:6])
O.mkdir(parents=True, exist_ok=True)
X0, Y0, X1, Y1 = 132, 180, 356, 452      # vértices del recorte, inclusive
OXP, OYP = 204, 344                      # vértice (0, 0) de pattack en el mapa ampliado
JUG = (6, 4, 90, 88)                     # casillas jugables de pattack
MAR = (15, 10, 15, 12)                   # márgenes izq., der., abajo, arriba (los de Swamped)


def lee_w3e(p):
    b = p.read_bytes()
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    o += 4 + 4 * n
    w, h = struct.unpack_from('<ii', b, o)
    return b, o, w, h


b, o, w, h = lee_w3e(C / 'war3map.w3e')
bg, og, wg, hg = lee_w3e(G / 'war3map.w3e')
bp, op, wp, hp = lee_w3e(P / 'war3map.w3e')
assert (w, h, wg, hg, wp, hp) == (481, 481, 225, 161, 97, 97)
ox, oy = struct.unpack_from('<ff', b, o + 8)
assert (ox, oy) == (-32256., -32256.)
nw, nh = X1 - X0 + 1, Y1 - Y0 + 1
V0 = o + 16


def bandera(buf, base, ancho, x, y):
    return struct.unpack_from('<H', buf, base + 7 * (y * ancho + x) + 2)[0] & 0x4000


out = bytearray(b[:o]) + struct.pack('<iiff', nw, nh, ox + X0 * 128, oy + Y0 * 128)
for y in range(Y0, Y1 + 1):
    for x in range(X0, X1 + 1):
        v = bytearray(b[V0 + 7 * (y * w + x):V0 + 7 * (y * w + x) + 7])
        gx, gy = x - X0, y - Y0
        px, py = x - OXP, y - OYP
        if 0 <= gx < wg and 0 <= gy < hg:
            f = bandera(bg, og + 16, wg, gx, gy)
        elif 0 <= px < wp and 0 <= py < hp:
            f = bandera(bp, op + 16, wp, px, py)
        else:
            f = 0x4000
        a = struct.unpack_from('<H', v, 2)[0] & ~0x4000 | f
        struct.pack_into('<H', v, 2, a)
        out += v
(O / 'war3map.w3e').write_bytes(bytes(out))

# Pathing y sombras.
for nom in ('war3map.wpm', 'war3map.shd'):
    d = (C / nom).read_bytes()
    cab = 16 if nom.endswith('wpm') else 0
    W4 = (w - 1) * 4
    r = bytearray(struct.pack('<4siii', b'MP3W', 0, (nw - 1) * 4, (nh - 1) * 4) if cab else b'')
    for y in range(Y0 * 4, Y1 * 4):
        fila = bytearray(d[cab + y * W4 + X0 * 4:cab + y * W4 + X1 * 4])
        if cab:
            cy = y // 4
            for i in range(len(fila)):
                cx = X0 + i // 4
                en_sw = Y0 <= cy < Y0 + hg - 1 and X0 <= cx < X0 + wg - 1
                pcx, pcy = cx - OXP, cy - OYP
                en_ciudad = JUG[0] <= pcx < JUG[2] and JUG[1] <= pcy < JUG[3]
                if not (en_sw or en_ciudad):
                    fila[i] |= 0x0E
        r += fila
    (O / nom).write_bytes(bytes(r))

# Doodads: mismas coordenadas; los especiales vuelven a sus casillas.
d = (C / 'war3map.doo').read_bytes()
ver, sub, n = struct.unpack_from('<iii', d, 4)
p = 16
xmin, ymin = ox + X0 * 128, oy + Y0 * 128
xmax, ymax = ox + X1 * 128, oy + Y1 * 128
for _ in range(n):
    x, y = struct.unpack_from('<ff', d, p + 8)
    assert xmin <= x <= xmax and ymin <= y <= ymax, (x, y)
    p += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
    ns = struct.unpack_from('<i', d, p)[0]
    p += 4
    for _ in range(ns):
        k = struct.unpack_from('<i', d, p)[0]
        p += 4 + k * 8
    p += 4
sv, ne = struct.unpack_from('<ii', d, p)
esp = bytearray(d[p:])
for i in range(ne):
    q = 8 + 16 * i
    t, z, cx, cy = struct.unpack_from('<4s3i', esp, q)
    struct.pack_into('<ii', esp, q + 8, cx - X0, cy - Y0)
(O / 'war3map.doo').write_bytes(d[:p] + bytes(esp))

# w3i: área jugable y límites de cámara.
i3 = bytearray((A / 'war3map.w3i').read_bytes())
q = 12
for _ in range(4):
    q = i3.index(b'\0', q) + 1
viejo = struct.unpack_from('<8f6i', i3, q)
assert viejo[8:] == (5, 10, 0, 12, 465, 468), viejo
L, R, B, T = MAR
jx0 = ox + (X0 + L) * 128
jx1 = ox + (X1 - R) * 128
jy0 = oy + (Y0 + B) * 128
jy1 = oy + (Y1 - T) * 128
cl, cr, cb, ct = jx0 + 512, jx1 - 512, jy0 + 256, jy1 - 256
struct.pack_into('<8f6i', i3, q, cl, cb, cr, ct, cl, ct, cr, cb, L, R, B, T, nw - 1 - L - R, nh - 1 - B - T)
(O / 'war3map.w3i').write_bytes(bytes(i3))

# Unidades colocadas (marcadores): todas dentro del recorte.
u = (A / 'war3mapUnits.doo').read_bytes()
print('recorte', nw, 'x', nh, 'vértices; origen', xmin, ymin, '; cámara', cl, cb, cr, ct, '; especiales', ne)
