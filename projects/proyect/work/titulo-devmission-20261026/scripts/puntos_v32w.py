#!/usr/bin/env python3
"""v32w (06/12/2026; copia de puntos_v32u.py con la Torre en 5 tramos: Pueblo, Bosque, Hielo, Laberinto y Santuario). v32u: puntos de los escenarios nuevos (9-13), de la Costa rehecha (6) y de Grom (7), desde los marcadores
de Leon.

Fuente: war3mapUnits.doo de Viaje-Puntos-v32u-b (guardado de las 18:00 de Leon + puntos provisionales de la Torre).
- Paso: wpm más los destructibles del war3map.doo (el wpm no los lleva): cada uno tapa 4 x 4 celdas de 32 alrededor de
  su centro, como en puntos_grom.py.
- Zona de cada tramo: la caja de casillas de viaje-zonas-v32u.json (Costa: la caja de su cámara). Dentro, la parte a pie
  principal es la componente (4 vecinos) con más nPto; los marcadores fuera de ella se descartan y se informan (no se
  llega a pie). Un marcador que cae sobre un árbol se lleva a la celda libre más cercana de la zona (hasta 96).
- Topes: 100 nPto (WAVE_MAX_POINTS), 20 nPtA y 40 nPtB por tramo, por el más lejano de los ya elegidos.
- Tienda: facing del hpea más cercano (Leon lo gira en el editor).
- Inicio: celda con holgura >= 320 (o la mayor) más cercana al centro de las tiendas; 8 jugadores en círculo de 208.
- Visión: la caja de la zona, dentro de los límites de cámara del w3i. Cámara: la parte a pie de todos los tramos con
  512 de margen, apaisada 1,5:1 y corrida hacia dentro de los límites.
Uso: puntos_v32u.py DIR_B ZONAS.json DESTRUCTABLEDATA.slk SALIDA.json
"""
import json
import math
import re
import struct
import sys
from collections import deque

B, ZJ, SLK, OUT = sys.argv[1:5]
OX, OY = -27648., -31744.
LIM = (-27136., -31488., 29184., 25344.)
wpm = open(B + '/war3map.wpm', 'rb').read()
W, H = struct.unpack_from('<ii', wpm, 8)
ZONAS = {k: v['casillas'] for k, v in json.load(open(ZJ)).items()}
# Costa rehecha (6): caja de casillas de su cámara movida (v32u.py, paso 2), sin la Arena de Grom (otra componente).
ZONAS['Costa'] = [int((17856 - OX) // 128), int((-21184 - OY) // 128), int((31104 - OX) // 128), int((-12352 - OY) // 128)]
# Arena de Grom (7): marcadores nuevos de Leon en el guardado (06/12: «usemos los nuevos que coloqué»); caja de casillas
# de sus marcadores con 2 de margen.
ZONAS['Grom'] = [369, 0, 448, 77]
ESC = [  # (escenario, [zonas de cada tramo])
    (6, ['Costa']),
    (7, ['Grom']),
    (9, ['ESD']),
    (10, ['Pandaren 1 Panda Wars', 'Pandaren 2 Sanctuary']),
    (11, ['Overcraft']),
    (12, ['Altar']),
    (13, ['Torre Pueblo', 'Torre Bosque', 'Torre Hielo', 'Torre Laberinto', 'Torre Santuario']),
]

# ---- destructibles ----
ids_des = set()
for l in open(SLK, encoding='latin-1'):
    m = re.match(r'C;(?:Y\d+;)?X1;K"(\w{4})"', l)
    if m:
        ids_des.add(m.group(1).encode())
w3b = open(B + '/war3map.w3b', 'rb').read()
for m in re.finditer(rb'(?=([A-Za-z0-9]{4})([A-Za-z0-9]{4}))', w3b):
    if m.group(1) in ids_des:
        ids_des.add(m.group(2))
doo = open(B + '/war3map.doo', 'rb').read()
n = struct.unpack_from('<I', doo, 12)[0]
o = 16
bloq = set()
for _ in range(n):
    tid = doo[o:o + 4]
    x, y = struct.unpack_from('<ff', doo, o + 8)
    q = o + 42
    for _ in range(struct.unpack_from('<I', doo, q)[0]):
        q += 4
        q += 8 * struct.unpack_from('<I', doo, q)[0]
    o = q + 8
    if tid in ids_des:
        cx, cy = int((x - OX) // 32), int((y - OY) // 32)
        for dx in (-2, -1, 0, 1):
            for dy in (-2, -1, 0, 1):
                bloq.add((cx + dx, cy + dy))


def paso(c):
    x, y = c
    return 0 <= x < W and 0 <= y < H and not wpm[16 + y * W + x] & 2 and c not in bloq


def celda(x, y):
    return int((x - OX) // 32), int((y - OY) // 32)


def mundo(c):
    return OX + c[0] * 32 + 16, OY + c[1] * 32 + 16


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ---- marcadores (por firma de tipo, como viaje_b_v32u.py) ----
ul = open(B + '/war3mapUnits.doo', 'rb').read()
marcas = []
for m in re.finditer(rb'nPto|nPtA|nPtB|hpea', ul):
    o = m.start()
    if ul[o + 4:o + 8] in (b'\0\0\0\0', b'\1\0\0\0', b'\2\0\0\0'):
        x, y = struct.unpack_from('<ff', ul, o + 8)
        if abs(x) < 40000 and abs(y) < 40000:
            ang = struct.unpack_from('<f', ul, o + 20)[0]
            marcas.append((m.group().decode(), x, y, ang))


def lejanos(pts, n, primero):
    pts = sorted(pts)
    if len(pts) <= n:
        return pts
    out = [min(pts, key=lambda p: (dist(p, primero), p))]
    while len(out) < n:
        out.append(max((p for p in pts if p not in out), key=lambda p: (min(dist(p, q) for q in out), p)))
    return out


def tramo(nombre):
    x0, y0, x1, y1 = ZONAS[nombre]
    caja = (OX + x0 * 128, OY + y0 * 128, OX + (x1 + 1) * 128, OY + (y1 + 1) * 128)
    dentro = lambda c: caja[0] <= mundo(c)[0] < caja[2] and caja[1] <= mundo(c)[1] < caja[3]
    mk = [(t, x, y, a) for t, x, y, a in marcas if caja[0] <= x < caja[2] and caja[1] <= y < caja[3]]
    # componentes a pie dentro de la caja
    comp = {}
    ncomp = 0
    for t, x, y, a in mk:
        c = celda(x, y)
        if not paso(c) or c in comp:
            continue
        ncomp += 1
        comp[c] = ncomp
        q = deque([c])
        while q:
            cx, cy = q.popleft()
            for nb in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if nb not in comp and dentro(nb) and paso(nb):
                    comp[nb] = ncomp
                    q.append(nb)

    def ajusta(x, y):
        c = celda(x, y)
        if c in comp:
            return c
        cand = [(abs(dx) + abs(dy), (c[0] + dx, c[1] + dy)) for dx in range(-3, 4) for dy in range(-3, 4)
                if (c[0] + dx, c[1] + dy) in comp]
        return min(cand)[1] if cand else None
    votos = {}
    for t, x, y, a in mk:
        c = ajusta(x, y)
        if t == 'nPto' and c:
            votos[comp[c]] = votos.get(comp[c], 0) + 1
    principal = max(votos, key=lambda k: (votos[k], -k))
    zona = {c for c, k in comp.items() if k == principal}
    hol = {}
    q = deque()
    for c in zona:
        if any((c[0] + dx, c[1] + dy) not in zona for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            hol[c] = 0
            q.append(c)
    while q:
        c = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nb = (c[0] + dx, c[1] + dy)
                if nb in zona and nb not in hol:
                    hol[nb] = hol[c] + 1
                    q.append(nb)
    usa, fuera = {'nPto': [], 'nPtA': [], 'nPtB': []}, {'nPto': 0, 'nPtA': 0, 'nPtB': 0}
    llevados = {'nPto': 0, 'nPtA': 0, 'nPtB': 0}
    dentro_lim = lambda q: LIM[0] + 64 <= q[0] <= LIM[2] - 64 and LIM[1] + 64 <= q[1] <= LIM[3] - 64
    hpea = [(x, y, a) for t, x, y, a in mk if t == 'hpea']
    for t, x, y, a in mk:
        if t == 'hpea':
            continue
        c = ajusta(x, y)
        if c is None or c not in zona:
            fuera[t] += 1
            continue
        p = (round(x), round(y)) if celda(x, y) == c else tuple(round(v) for v in mundo(c))
        if not dentro_lim(p):
            # Marcador en el borde sin juego (Grom llega a Y -31488 y X 29471): a la celda con paso más cercana dentro
            # de los límites con 64 de margen.
            c = min((q for q in zona if dentro_lim(mundo(q))), key=lambda q: (dist(mundo(q), p), q))
            p = tuple(round(v) for v in mundo(c))
            llevados[t] += 1
        usa[t].append(p)
    tiendas = usa['nPtA']
    assert tiendas, nombre
    mt = (sum(p[0] for p in tiendas) / len(tiendas), sum(p[1] for p in tiendas) / len(tiendas))

    def anillo_ok(c):
        x, y = mundo(c)
        return all(celda(x + 208 * math.cos(math.radians(45 * i)), y + 208 * math.sin(math.radians(45 * i))) in hol
                   and hol[celda(x + 208 * math.cos(math.radians(45 * i)), y + 208 * math.sin(math.radians(45 * i)))] >= 3
                   for i in range(8))
    hmax = max(hol.values())
    s = min((c for c in hol if hol[c] >= min(10, hmax) and anillo_ok(c)), key=lambda c: (dist(mundo(c), mt), c))
    CX, CY = mundo(s)
    ini = [(round(CX + 208 * math.cos(math.radians(45 * i))), round(CY + 208 * math.sin(math.radians(45 * i))))
           for i in range(8)]
    tienda = lejanos(tiendas, 20, (CX, CY))
    face = []
    for x, y in tienda:
        h = min(hpea, key=lambda h: dist(h[:2], (x, y))) if hpea else None
        f = math.degrees(h[2]) % 360 if h and dist(h[:2], (x, y)) < 128 else math.degrees(math.atan2(CY - y, CX - x)) % 360
        face.append(round(f, 1))
    xs = [mundo(c)[0] for c in zona]
    ys = [mundo(c)[1] for c in zona]
    vis = [max(LIM[0], caja[0]), max(LIM[1], caja[1]), min(LIM[2], caja[2]), min(LIM[3], caja[3])]
    return {
        'zona': nombre, 'centro': [CX, CY], 'inicio': ini, 'vision': vis,
        'oleada': lejanos(usa['nPto'], 100, (CX, CY)),
        'tienda': [[x, y, f] for (x, y), f in zip(tienda, face)],
        'municion': lejanos(usa['nPtB'], 40, (CX, CY)),
        'marcadores': {t: len(v) for t, v in usa.items()}, 'descartados_sin_paso': fuera,
        'llevados_dentro': llevados,
        'bbox': [min(xs) - 512, min(ys) - 512, max(xs) + 512, max(ys) + 512],
    }


def camara(bb):
    x0, y0, x1, y1 = bb
    w, h = x1 - x0, y1 - y0
    if w < 1.5 * h:
        w = 1.5 * h
    else:
        h = w / 1.5
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    r = [mx - w / 2, my - h / 2, mx + w / 2, my + h / 2]
    for a, b in ((0, 2), (1, 3)):
        lo, hi = LIM[a], LIM[b]
        if r[b] - r[a] > hi - lo:
            r[a], r[b] = lo, hi
        elif r[a] < lo:
            r[b] += lo - r[a]
            r[a] = lo
        elif r[b] > hi:
            r[a] -= r[b] - hi
            r[b] = hi
    return [float(round(v / 16) * 16) for v in r]


res = {}
for e, zs in ESC:
    ts = [tramo(z) for z in zs]
    bb = [min(t['bbox'][0] for t in ts), min(t['bbox'][1] for t in ts), max(t['bbox'][2] for t in ts),
          max(t['bbox'][3] for t in ts)]
    res[e] = {'tramos': ts, 'camara': camara(bb)}
    for t in ts:
        print(e, t['zona'], 'oleada', len(t['oleada']), 'tienda', len(t['tienda']), 'municion', len(t['municion']),
              'de', t['marcadores'], 'descartados', t['descartados_sin_paso'],
              'llevados dentro', t['llevados_dentro'], file=sys.stderr)
json.dump(res, open(OUT, 'w'), indent=1, sort_keys=True)
