#!/usr/bin/env python3
"""v26m (27/11/2026): puntos provisionales de la selva (7) y el templo (8) Zandalari, hasta que Leon coloque los suyos
en puntos/Zandalari-Puntos.w3x.

Con el wpm de zandalari_v26m.py: subcasillas con paso a pie dentro de la región jugable de cada recorte, en la zona
conexa mayor (sin doodads con paso propio, que el wpm no incluye: el juego los rodea al crear unidades). Un punto vale
si todo el círculo de radio 3 casillas tiene paso. Centro = el punto válido más cerca del centro de la región; los 8
inicios en octógono de radio 208 alrededor; 16 de oleada, 4 de tienda (mirando al centro) y 8 de munición repartidos
por distancia máxima (en orden fijo, sin azar).
Visión = región jugable redondeada a casillas; cámara apaisada 1,5:1 con la misma Y, dentro de los límites del w3i.
Uso: puntos_zandalari_v26m.py WPM_V26M ZANDALARI_JSON SALIDA_JSON
"""
import json
import math
import sys
from collections import deque
from pathlib import Path

wpm = Path(sys.argv[1]).read_bytes()
datos = json.loads(Path(sys.argv[2]).read_text())
W, H = 352 * 4, 448 * 4
OX, OY = -15360., -31744.
CAM = (-12928., -29568., 27904., 24064.)
assert len(wpm) == 16 + W * H
paso = lambda i, j: 0 <= i < W and 0 <= j < H and not wpm[16 + j * W + i] & 2
R = 12                                    # 3 casillas en subcasillas
disco = [(a, b) for a in range(-R, R + 1) for b in range(-R, R + 1) if a * a + b * b <= R * R]
salida = {}
for esc, nombre in ((7, 'selva'), (8, 'templo')):
    x0, y0, x1, y1 = datos[nombre]['jugable']
    i0, j0, i1, j1 = int((x0 - OX) // 32), int((y0 - OY) // 32), int((x1 - OX) // 32), int((y1 - OY) // 32)
    # zona conexa mayor dentro de la región
    vistos, mayor = set(), set()
    for j in range(j0, j1):
        for i in range(i0, i1):
            if (i, j) in vistos or not paso(i, j):
                continue
            comp, q = {(i, j)}, deque([(i, j)])
            vistos.add((i, j))
            while q:
                a, b = q.popleft()
                for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if i0 <= c < i1 and j0 <= d < j1 and (c, d) not in vistos and paso(c, d):
                        vistos.add((c, d))
                        comp.add((c, d))
                        q.append((c, d))
            if len(comp) > len(mayor):
                mayor = comp
    validos = [(i, j) for (i, j) in mayor if i % 4 == 2 and j % 4 == 2
               and all((i + a, j + b) in mayor for a, b in disco)]
    mundo = lambda p: (OX + p[0] * 32 + 16., OY + p[1] * 32 + 16.)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    centro = min(validos, key=lambda p: (math.dist(mundo(p), (cx, cy)), p))
    C = mundo(centro)
    starts = [(round(C[0] + 208 * math.cos(k * math.pi / 4)), round(C[1] + 208 * math.sin(k * math.pi / 4)))
              for k in range(8)]
    for x, y in starts:
        assert paso(int((x - OX) // 32), int((y - OY) // 32)), (nombre, x, y)

    def reparte(n, ya):
        out = []
        for _ in range(n):
            p = max(validos, key=lambda q: (min(math.dist(mundo(q), r) for r in ya + out), q))
            out.append(mundo(p))
        return out
    wave = reparte(16, [C])
    shop = reparte(4, [C] + wave)
    ammo = reparte(8, [C] + wave + shop)
    vis = [math.floor(x0 / 128) * 128., math.floor(y0 / 128) * 128., math.ceil(x1 / 128) * 128., math.ceil(y1 / 128) * 128.]
    ancho = 1.5 * (vis[3] - vis[1])
    mx = (vis[0] + vis[2]) / 2
    cam = [mx - ancho / 2, vis[1], mx + ancho / 2, vis[3]]
    if cam[2] > CAM[2]:
        cam = [CAM[2] - ancho, cam[1], CAM[2], cam[3]]
    if cam[0] < CAM[0]:
        cam = [CAM[0], cam[1], CAM[0] + ancho, cam[3]]
    assert CAM[0] <= cam[0] and cam[2] <= CAM[2] and abs((cam[2] - cam[0]) / (cam[3] - cam[1]) - 1.5) < 1e-6
    salida[str(esc)] = {
        'center': list(C), 'starts': [list(map(float, s)) for s in starts], 'wave': [list(p) for p in wave],
        'shop': [[x, y, math.degrees(math.atan2(C[1] - y, C[0] - x)) % 360] for x, y in shop],
        'ammo': [list(p) for p in ammo], 'vis': vis, 'cam': cam}
    print(nombre, 'zona conexa', len(mayor), 'subcasillas;', len(validos), 'puntos válidos; centro', C, 'cámara', cam)
Path(sys.argv[3]).write_text(json.dumps(salida, indent=1))
