#!/usr/bin/env python3
"""Puntos del recinto marino de Dimensional (escenario 6), generados sobre el wpm ya pegado (dimensional_pegar.py).

Leon (06/12/2026): "ponlas en el agua alrededor, nuestras unidades de waves deberán ser capaces de nadar en aguas
profundas y unas cuantas dentro del mapa".
- Oleadas: 16 en el agua profunda alrededor del cuadrado (fuera de él, a media distancia entre el cuadrado y el borde
  del recorte) y 6 dentro, en zonas con paso a más de 2000 del inicio.
- Inicio: centro con paso y holgura de 320 lo más cerca del centro del cuadrado; 8 jugadores en círculo de 208 (como
  los otros escenarios).
- Tienda (golem): 10 puntos en tierra con paso (sin agua), holgura 192, separados 1000, mirando al inicio.
- Munición: 30 zonas con paso, holgura 96, separadas 600 y a más de 300 de la tienda.
Elección determinista: el más lejano de los ya elegidos (empezando por el más cercano al inicio o por el norte).
Uso: puntos_dimensional.py WPM SALIDA.json [IMAGEN.png]
"""
import json
import math
import struct
import sys
from collections import deque

wpm = open(sys.argv[1], 'rb').read()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
OXW, OYW = -15360., -31744.
DX, DY = 14464., -32256.
SQ = (3136 + DX, 6848 + DY, 11968 + DX, 15168 + DY)            # cuadrado de los bloqueadores (ya sin ellos)
CR = (-16384 + 146 * 128 + DX, -16384 + 175 * 128 + DY, -16384 + 227 * 128 + DX, -16384 + 252 * 128 + DY)
cx0, cy0 = int((CR[0] - OXW) / 32), int((CR[1] - OYW) / 32)
cx1, cy1 = int((CR[2] - OXW) / 32), int((CR[3] - OYW) / 32)


def f(x, y):
    return wpm[16 + y * W4 + x]


def mundo(x, y):
    return OXW + x * 32 + 16, OYW + y * 32 + 16


def camina(v):
    return not v & 2


# Holgura: distancia (en celdas, 8 vecinos) a la celda sin paso más cercana.
hol = {}
q = deque()
for y in range(cy0, cy1):
    for x in range(cx0, cx1):
        if not camina(f(x, y)):
            hol[(x, y)] = 0
            q.append((x, y))
while q:
    x, y = q.popleft()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            n = (x + dx, y + dy)
            if cx0 <= n[0] < cx1 and cy0 <= n[1] < cy1 and n not in hol:
                hol[n] = hol[(x, y)] + 1
                q.append(n)


def holgura(c):
    return hol.get(c, 0) * 32


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def lejanos(cands, n, sep, primero, fijos=()):
    """Muestreo del más lejano: cands en mundo; empieza por 'primero'; separados al menos sep."""
    out = []
    cands = sorted(cands)
    if not cands:
        return out
    a = min(cands, key=lambda p: (dist(p, primero), p))
    out.append(a)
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


centro_sq = ((SQ[0] + SQ[2]) / 2, (SQ[1] + SQ[3]) / 2)
celdas = [(x, y) for y in range(cy0, cy1) for x in range(cx0, cx1)]
dentro = [c for c in celdas if SQ[0] <= mundo(*c)[0] <= SQ[2] and SQ[1] <= mundo(*c)[1] <= SQ[3]]
c0 = min((c for c in dentro if holgura(c) >= 320), key=lambda c: (dist(mundo(*c), centro_sq), c))
CX, CY = mundo(*c0)
ini = [(round(CX + 208 * math.cos(math.radians(45 * i))), round(CY + 208 * math.sin(math.radians(45 * i))))
       for i in range(8)]
for p in ini:
    c = (int((p[0] - OXW) / 32), int((p[1] - OYW) / 32))
    assert holgura(c) >= 64, p

# Oleadas en el agua de fuera: celdas sin paso a pie y con agua (anfibias), en la franja entre cuadrado y borde.
mx = ((SQ[0] - CR[0]) / 2)
agua = []
for c in celdas:
    x, y = mundo(*c)
    if SQ[0] - 128 <= x <= SQ[2] + 128 and SQ[1] - 128 <= y <= SQ[3] + 128:
        continue
    if not (CR[0] + 192 <= x <= CR[2] - 192 and CR[1] + 192 <= y <= CR[3] - 192):
        continue
    v = f(*c)
    if not v & 0x40 and v & 2:
        agua.append((x, y))
fuera = lejanos(agua, 16, 1200, (CX, SQ[3] + mx))
dentro_ola = lejanos([mundo(*c) for c in dentro if holgura(c) >= 128 and dist(mundo(*c), (CX, CY)) >= 2000], 6, 1500,
                     (CX, SQ[1]), fuera)
tierra = [mundo(*c) for c in dentro if holgura(c) >= 192 and f(*c) & 0x40 and dist(mundo(*c), (CX, CY)) >= 600]
tienda = lejanos(tierra, 10, 1000, (CX, CY))
rec = lejanos([mundo(*c) for c in dentro if holgura(c) >= 96 and min([dist(mundo(*c), t) for t in tienda]) >= 300],
              30, 600, (CX, CY))


def r(v):
    return float(round(v / 16) * 16)


out = {
    'centro': [r(CX), r(CY)],
    'inicio': [[float(x), float(y)] for x, y in ini],
    'oleada': [[r(x), r(y)] for x, y in fuera + dentro_ola],
    'oleada_fuera': len(fuera),
    'tienda': [[r(x), r(y), round(math.degrees(math.atan2(CY - y, CX - x)) % 360, 1)] for x, y in tienda],
    'municion': [[r(x), r(y)] for x, y in rec],
    'vision': [CR[0], CR[1], CR[2], CR[3]],
}
# Cámara apaisada 1,5:1 sobre el cuadrado, sin pasar el borde derecho del área jugable (28416).
alto = SQ[3] - SQ[1] + 512
ancho = 1.5 * alto
x1 = min(28416., centro_sq[0] + ancho / 2)
out['camara'] = [x1 - ancho, centro_sq[1] - alto / 2, x1, centro_sq[1] + alto / 2]
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print('oleada %d (fuera %d), tienda %d, munición %d, centro %s' % (len(out['oleada']), len(fuera), len(tienda),
                                                                  len(rec), out['centro']))
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw
    S = 2
    im = Image.new('RGB', ((cx1 - cx0) * S, (cy1 - cy0) * S))
    px = im.load()
    for (x, y) in celdas:
        v = f(x, y)
        c = (70, 150, 70) if camina(v) and v & 0x40 else (80, 150, 200) if camina(v) else (20, 50, 110) if not v & 0x40 \
            else (35, 35, 35)
        for i in range(S):
            for j in range(S):
                px[(x - cx0) * S + i, (cy1 - 1 - y) * S + j] = c
    d = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - OXW) / 32 - cx0) * S, (cy1 - (y - OYW) / 32) * S
    d.rectangle([*P(SQ[0], SQ[3]), *P(SQ[2], SQ[1])], outline=(120, 120, 120))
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
    d.text((6, 6), 'rojo: oleadas  amarillo: tienda  verde: municion  blanco: inicio', fill=(255, 255, 255))
    im.save(sys.argv[3])
