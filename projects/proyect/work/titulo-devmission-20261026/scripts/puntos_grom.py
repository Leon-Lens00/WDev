#!/usr/bin/env python3
"""Puntos de la Arena de Grom (escenario 7, v32q), generados sobre el terreno ya pegado (grom_pegar.py).

Leon aceptó la propuesta (06/12/2026): oleadas que salen de las salas laterales (campamentos de centauros) y de los
bordes del bosque; inicio, tienda y munición en el claro grande del centro.
- Paso: wpm pegado más los árboles ZTtw del recorte (el wpm no lleva destructibles): un árbol tapa 2 x 2 casillas de 64
  alrededor de su centro (PathTextures 4x4Default).
- Zona principal: la componente a pie (4 vecinos) que contiene el centro del claro; lo que no está unido a ella (la sala
  cerrada del noroeste) no recibe puntos.
- Inicio: celda con holgura >= 320 más cercana al centro del claro; 8 jugadores en círculo de 208.
- Oleadas (22): holgura >= 128, a más de 2500 del inicio, separadas >= 900; muestreo del más lejano empezando por la
  más lejana del inicio, así salen primero las salas y las esquinas del bosque.
- Tienda (10): holgura >= 192, entre 600 y 3200 del inicio, separadas 900, mirando al inicio.
- Munición (30): holgura >= 96, a menos de 4200 del inicio, separadas 550 y a más de 300 de la tienda.
- Visión: el recorte pegado. Cámara apaisada 1,5:1 sobre la zona principal, sin salir del área jugable del w3i por el
  oeste (X -12928) ni por el sur (Y -29568, con 256 de margen como el resto).
Uso: puntos_grom.py WPM DOO SALIDA.json [IMAGEN.png]
"""
import json
import math
import struct
import sys
from collections import deque

wpm = open(sys.argv[1], 'rb').read()
doo = open(sys.argv[2], 'rb').read()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
OXW, OYW = -15360., -31744.
CR = (-12032., -29184., -1664., -17408.)          # recorte pegado (grom_pegar.py)
CENTRO = (-6016., -22912.)                         # claro grande: (768, 640) del original + desplazamiento
cx0, cy0 = int((CR[0] - OXW) / 32), int((CR[1] - OYW) / 32)
cx1, cy1 = int((CR[2] - OXW) / 32), int((CR[3] - OYW) / 32)


def celda(x, y):
    return int((x - OXW) // 32), int((y - OYW) // 32)


def mundo(c):
    return OXW + c[0] * 32 + 16, OYW + c[1] * 32 + 16


# Árboles: ZTtw del recorte.
arbol = set()
ver, sub, n = struct.unpack_from('<iii', doo, 4)
o = 16
narb = 0
for _ in range(n):
    tid = doo[o:o + 4]
    x, y = struct.unpack_from('<ff', doo, o + 8)
    o += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
    ns = struct.unpack_from('<i', doo, o)[0]
    o += 4
    for _ in range(ns):
        k = struct.unpack_from('<i', doo, o)[0]
        o += 4 + k * 8
    o += 4
    if tid == b'ZTtw' and CR[0] <= x <= CR[2] and CR[1] <= y <= CR[3]:
        narb += 1
        c = celda(x, y)
        for dx in (-2, -1, 0, 1):
            for dy in (-2, -1, 0, 1):
                arbol.add((c[0] + dx, c[1] + dy))


def paso(c):
    x, y = c
    return cx0 <= x < cx1 and cy0 <= y < cy1 and not wpm[16 + y * W4 + x] & 2 and c not in arbol


# Holgura (8 vecinos) a la celda sin paso más cercana.
hol = {}
q = deque()
for y in range(cy0, cy1):
    for x in range(cx0, cx1):
        if not paso((x, y)):
            hol[(x, y)] = 0
            q.append((x, y))
while q:
    x, y = q.popleft()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            nb = (x + dx, y + dy)
            if cx0 <= nb[0] < cx1 and cy0 <= nb[1] < cy1 and nb not in hol:
                hol[nb] = hol[(x, y)] + 1
                q.append(nb)


def holgura(c):
    return hol.get(c, 0) * 32


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# Zona principal: componente a pie del centro del claro.
s = min((c for c in hol if holgura(c) >= 320), key=lambda c: (dist(mundo(c), CENTRO), c))
zona = {s}
q = deque([s])
while q:
    x, y = q.popleft()
    for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if nb not in zona and paso(nb):
            zona.add(nb)
            q.append(nb)
CX, CY = mundo(s)
ini = [(round(CX + 208 * math.cos(math.radians(45 * i))), round(CY + 208 * math.sin(math.radians(45 * i))))
       for i in range(8)]
for p in ini:
    assert celda(*p) in zona and holgura(celda(*p)) >= 96, p


def lejanos(cands, n, sep, primero, fijos=()):
    out = []
    cands = sorted(cands)
    if not cands:
        return out
    out.append(min(cands, key=lambda p: (dist(p, primero), p)))
    while len(out) < n:
        best, bd = None, -1
        for p in cands:
            d = min([dist(p, o) for o in out] + [dist(p, o) for o in fijos] + [1e9])
            if d > bd or (d == bd and p < best):
                best, bd = p, d
        if bd < sep:
            break
        out.append(best)
    return out


Z = sorted(zona)
lejos = max((mundo(c) for c in Z), key=lambda p: (dist(p, (CX, CY)), p))
oleada = lejanos([mundo(c) for c in Z if holgura(c) >= 128 and dist(mundo(c), (CX, CY)) >= 2500], 22, 900, lejos)
tienda = lejanos([mundo(c) for c in Z if holgura(c) >= 192 and 600 <= dist(mundo(c), (CX, CY)) <= 3200], 10, 900,
                 (CX, CY))
rec = lejanos([mundo(c) for c in Z if holgura(c) >= 96 and dist(mundo(c), (CX, CY)) <= 4200 and
               min(dist(mundo(c), t) for t in tienda) >= 300], 30, 550, (CX, CY))
assert len(oleada) == 22 and len(tienda) == 10 and len(rec) == 30, (len(oleada), len(tienda), len(rec))


def r(v):
    return float(round(v / 16) * 16)


xs = [mundo(c)[0] for c in Z]
ys = [mundo(c)[1] for c in Z]
alto = max(ys) - min(ys) + 512
ancho = 1.5 * alto
mx = (max(xs) + min(xs)) / 2
my = (max(ys) + min(ys)) / 2
x0 = max(-12928., mx - ancho / 2)
y0 = max(-29568. + 256, my - alto / 2)
out = {
    'centro': [r(CX), r(CY)],
    'inicio': [[float(x), float(y)] for x, y in ini],
    'oleada': [[r(x), r(y)] for x, y in oleada],
    'tienda': [[r(x), r(y), round(math.degrees(math.atan2(CY - y, CX - x)) % 360, 1)] for x, y in tienda],
    'municion': [[r(x), r(y)] for x, y in rec],
    'vision': list(CR),
    'camara': [x0, y0, x0 + ancho, y0 + alto],
}
for k in ('oleada', 'tienda', 'municion'):
    for p in out[k]:
        assert celda(p[0], p[1]) in zona, (k, p)
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print('árboles %d, zona %d celdas, oleada %d, tienda %d, munición %d, centro %s, cámara %s' % (
    narb, len(zona), len(oleada), len(tienda), len(rec), out['centro'], [round(v) for v in out['camara']]))
if len(sys.argv) > 4:
    from PIL import Image, ImageDraw
    S = 2
    im = Image.new('RGB', ((cx1 - cx0) * S, (cy1 - cy0) * S))
    px = im.load()
    for y in range(cy0, cy1):
        for x in range(cx0, cx1):
            c = (70, 150, 70) if (x, y) in zona else (25, 70, 25) if (x, y) in arbol else \
                (110, 110, 80) if paso((x, y)) else (35, 35, 35)
            for i in range(S):
                for j in range(S):
                    px[(x - cx0) * S + i, (cy1 - 1 - y) * S + j] = c
    d = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - OXW) / 32 - cx0) * S, (cy1 - (y - OYW) / 32) * S
    for x, y in out['oleada']:
        a, b = P(x, y)
        d.ellipse([a - 6, b - 6, a + 6, b + 6], outline=(255, 60, 60), width=2)
    for x, y, _ in out['tienda']:
        a, b = P(x, y)
        d.rectangle([a - 6, b - 6, a + 6, b + 6], outline=(255, 210, 0), width=2)
    for x, y in out['municion']:
        a, b = P(x, y)
        d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(0, 255, 120))
    for x, y in out['inicio']:
        a, b = P(x, y)
        d.ellipse([a - 2, b - 2, a + 2, b + 2], fill=(255, 255, 255))
    d.text((6, 6), 'rojo: oleadas  amarillo: tienda  verde: municion  blanco: inicio  gris: sin unir', fill=(255, 255, 255))
    im.save(sys.argv[4])
