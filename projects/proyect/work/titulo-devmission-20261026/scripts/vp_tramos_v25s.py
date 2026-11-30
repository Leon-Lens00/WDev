#!/usr/bin/env python3
"""v25s (26/11/2026): datos de los tres tramos de Village Protectors desde los marcadores de Leon.

Leon: "el terreno tiene 3 tramos, izquierda centro y derecha"; tandas 1-3 en la izquierda, 4-6 en la derecha y 7-10
en el centro. Los tramos son las tres zonas con paso del pathing de VP (sin unión entre ellas tras su guardado); cada
marcador va con la zona a la que pertenece (la casilla con paso más cercana). Orden de juego: 0 izquierda, 1 derecha,
2 centro (con la Fuente).
- Oleadas: sus 'nPto'; tienda: sus 'nPtA' con el facing del 'hpea' más cercano; munición: sus 'nPtB'.
- Inicio de los héroes: corona de 8 (como Gold Port) alrededor del punto con paso más despejado cercano al centro de la
  zona (en el centro, a 500..900 de la Fuente); toda la corona con 96 libres.
- Visión por tramo: la caja de su zona + 384. Cámara: toda VP a 1,5:1 (el minimapa la encaja sin estirar).
Uso: vp_tramos_v25s.py WPM UNIDADES_JSON SALIDA_JSON
"""
import json
import math
import struct
import sys
from pathlib import Path

b = Path(sys.argv[1]).read_bytes()
W, H = struct.unpack_from('<ii', b, 8)
g = b[16:]
OX, OY = -15360., -31744.
H2 = 176 * 4
FUENTE = (7428.3, -22717.4)
paso = lambda x, y: 0 <= x < W and 0 <= y < H2 and not g[y * W + x] & 2

# Zonas con paso del sur.
lab = [-1] * (W * H2)
zonas = []
for s in range(W * H2):
    if lab[s] >= 0 or g[s] & 2:
        continue
    c = len(zonas)
    pila = [s]
    lab[s] = c
    celdas = []
    while pila:
        i = pila.pop()
        celdas.append(i)
        x, y = i % W, i // W
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            j = yy * W + xx
            if paso(xx, yy) and lab[j] < 0:
                lab[j] = c
                pila.append(j)
    zonas.append(celdas)
grandes = sorted(range(len(zonas)), key=lambda c: -len(zonas[c]))[:3]
assert all(len(zonas[c]) > 20000 for c in grandes) and len(zonas[sorted(range(len(zonas)), key=lambda c: -len(zonas[c]))[3]]) < 1000
cx = {c: sum(i % W for i in zonas[c]) / len(zonas[c]) for c in grandes}
izq, cen, der = sorted(grandes, key=lambda c: cx[c])
orden = [izq, der, cen]
mundo = lambda x, y: (OX + x * 32 + 16, OY + y * 32 + 16)


def zona_de(wx, wy):
    x, y = int((wx - OX) // 32), int((wy - OY) // 32)
    for r in range(16):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if max(abs(dx), abs(dy)) == r and paso(x + dx, y + dy) and lab[(y + dy) * W + x + dx] in orden:
                    return orden.index(lab[(y + dy) * W + x + dx])
    raise AssertionError((wx, wy))


def libre(wx, wy, rad):
    x, y = int((wx - OX) // 32), int((wy - OY) // 32)
    k = int(rad // 32) + 1
    return all(paso(x + dx, y + dy) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if dx * dx + dy * dy <= k * k)


u = json.loads(Path(sys.argv[2]).read_text())
vp = [m for m in u if m['y'] < -9216]
pts = {}
for m in vp:
    pts.setdefault(m['tipo'], []).append((round(m['x']), round(m['y']), m['ang']))
assert {k: len(v) for k, v in pts.items()} == {'nPto': 54, 'nPtA': 10, 'hpea': 10, 'nPtB': 27}, {k: len(v) for k, v in pts.items()}
CORONA = [(203, 84), (84, 203), (-84, 203), (-203, 84), (-203, -84), (-84, -203), (84, -203), (203, -84)]
tramos = []
for t, c in enumerate(orden):
    xs = [i % W for i in zonas[c]]
    ys = [i // W for i in zonas[c]]
    caja = (OX + min(xs) * 32 - 384, OY + min(ys) * 32 - 384, OX + (max(xs) + 1) * 32 + 384, OY + (max(ys) + 1) * 32 + 384)
    mx, my = mundo(sum(xs) / len(xs), sum(ys) / len(ys))
    cands = []
    for i in zonas[c][::7]:
        wx, wy = mundo(i % W, i // W)
        wx, wy = round(wx / 16) * 16, round(wy / 16) * 16
        if c == cen:
            d = math.hypot(wx - FUENTE[0], wy - FUENTE[1])
            if not 500 <= d <= 900:
                continue
            ref = (FUENTE[0], FUENTE[1] - 700)
        else:
            ref = (mx, my)
        if all(libre(wx + a, wy + bb, 96) for a, bb in CORONA) and libre(wx, wy, 320):
            cands.append((math.hypot(wx - ref[0], wy - ref[1]), wx, wy))
    assert cands, t
    _, sx, sy = min(cands)
    sel = lambda k: [p for p in pts[k] if zona_de(p[0], p[1]) == t]
    tienda = []
    for x, y, _ in sel('nPtA'):
        _, _, ang = min(pts['hpea'], key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
        tienda.append((x, y, round(math.degrees(ang)) % 360))
    tramos.append({'nombre': ['izquierda', 'derecha', 'centro'][t], 'centro': (sx, sy),
                   'inicio': [(sx + a, sy + bb) for a, bb in CORONA], 'vision': caja,
                   'oleada': [(x, y) for x, y, _ in sel('nPto')], 'tienda': tienda,
                   'municion': [(x, y) for x, y, _ in sel('nPtB')]})
assert sum(len(t['oleada']) for t in tramos) == 54 and sum(len(t['tienda']) for t in tramos) == 10
assert sum(len(t['municion']) for t in tramos) == 27 and all(len(t['municion']) <= 26 and len(t['tienda']) >= 2 for t in tramos)
# Cámara de toda VP a 1,5:1.
x0 = min(t['vision'][0] for t in tramos) + 128
y0 = min(t['vision'][1] for t in tramos) + 128
x1 = max(t['vision'][2] for t in tramos) - 128
y1 = max(t['vision'][3] for t in tramos) - 128
ancho, alto = x1 - x0, y1 - y0
if ancho < 1.5 * alto:
    m = (x0 + x1) / 2
    x0, x1 = m - 0.75 * alto, m + 0.75 * alto
else:
    m = (y0 + y1) / 2
    y0, y1 = m - ancho / 3, m + ancho / 3
camara = tuple(round(v / 32) * 32 for v in (x0, y0, x1, y1))
assert -13440 <= camara[0] and camara[2] <= 28416 and camara[1] >= -30464 and camara[3] <= -9216 + 512, camara
Path(sys.argv[3]).write_text(json.dumps({'tramos': tramos, 'camara': camara, 'fuente': FUENTE}, indent=1))
for t in tramos:
    print(t['nombre'], 'inicio', t['centro'], 'oleada', len(t['oleada']), 'tienda', len(t['tienda']), 'munición',
          len(t['municion']), 'visión', t['vision'])
print('cámara', camara, 'proporción', round((camara[2] - camara[0]) / (camara[3] - camara[1]), 3))
