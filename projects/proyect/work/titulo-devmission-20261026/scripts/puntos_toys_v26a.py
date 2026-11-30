#!/usr/bin/env python3
"""v26a (27/11/2026): puntos de los escenarios 4 (campo de Toys) y 5 (base de Yetix) desde el pathing pegado.

Leon no ha marcado puntos en Toys: se generan aquí, como haría revisar_puntos_v25y.py al corregir, con holgura sobre
war3map.wpm (bit 2 = sin paso; incluye los doodads) y sin los destructibles del .doo (árboles, bloqueadores, tanque),
que el wpm no lleva. Para cada zona (componente conexa mayor de la franja X):
- inicio: el sitio más despejado cerca del centro de la zona (radio libre ≥ 320), con los 8 puestos de siempre;
- oleada: 20 puntos repartidos (muestreo del más lejano) a 1100 o más del inicio, holgura 128;
- tienda: 4 puntos con holgura 224, mirando al inicio; munición: 10 con holgura 128;
- visión: la caja de la zona + 256; cámara: caja de Toys entera ajustada a 1,5:1 (minimapa sin estirar).
Uso: puntos_toys_v26a.py WPM DOO DESTRUCTABLEDATA.SLK SALIDA.json [IMAGEN.png]
"""
import json
import math
import struct
import sys
from pathlib import Path

OX, OY = -15360., -31744.                      # origen de la malla grande (w3e de v25z)
ZONAS = {4: (12544., 19840.), 5: (20096., 27520.)}   # franjas X: campo (Toys x 43..96) y base (x 101..156)
Y0, Y1 = -7936., 4352.
NOLA, NTIENDA, NREC = 20, 4, 10

b = Path(sys.argv[1]).read_bytes()
assert b[:4] == b'MP3W'
W, H = struct.unpack_from('<ii', b, 8)
g = bytearray(b[16:16 + W * H])
assert len(g) == W * H

# Destructibles: ids de DestructableData.slk (columna 1 de las filas C;X1;K"id").
dest = set()
for l in Path(sys.argv[3]).read_text('latin-1').splitlines():
    if l.startswith('C;X1;') and ';K"' in l:
        dest.add(l.split(';K"')[1].rstrip('"'))
d = Path(sys.argv[2]).read_bytes()
ver, sub, n = struct.unpack_from('<iii', d, 4)
o, quitados = 16, 0
for _ in range(n):
    i = o
    o += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
    ns = struct.unpack_from('<i', d, o)[0]
    o += 4
    for _ in range(ns):
        o += 4 + struct.unpack_from('<i', d, o)[0] * 8
    o += 4
    t = d[i:i + 4].decode('latin-1')
    x, y = struct.unpack_from('<ff', d, i + 8)
    if t in dest and ZONAS[4][0] - 256 <= x <= ZONAS[5][1] + 256 and Y0 - 256 <= y <= Y1 + 256:
        cx, cy = int((x - OX) // 32), int((y - OY) // 32)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                if dx * dx + dy * dy <= 25 and 0 <= cx + dx < W and 0 <= cy + dy < H:
                    g[(cy + dy) * W + cx + dx] |= 2
        quitados += 1

paso = lambda x, y: 0 <= x < W and 0 <= y < H and not g[y * W + x] & 2
DISCO = {}


def libre(cx, cy, k):
    if k not in DISCO:
        DISCO[k] = [(dx, dy) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if dx * dx + dy * dy <= k * k]
    return all(paso(cx + dx, cy + dy) for dx, dy in DISCO[k])


mundo = lambda c: (OX + c[0] * 32 + 16, OY + c[1] * 32 + 16)
cel = lambda x, y: (int((x - OX) // 32), int((y - OY) // 32))
salida, dibujo = {}, {}
for e, (xa, xb) in ZONAS.items():
    (x0, y0), (x1, y1) = cel(xa, Y0), cel(xb, Y1)
    ok = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if libre(x, y, 2)}
    lab, tam = {}, []
    for s in sorted(ok):
        if s in lab:
            continue
        c = len(tam)
        lab[s], q, k = c, [s], 0
        while q:
            x, y = q.pop()
            k += 1
            for nb in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nb in ok and nb not in lab:
                    lab[nb] = c
                    q.append(nb)
        tam.append(k)
    main = max(range(len(tam)), key=lambda c: tam[c])
    zona = sorted(s for s in ok if lab[s] == main)
    mx = sum(s[0] for s in zona) / len(zona)
    my = sum(s[1] for s in zona) / len(zona)
    # Inicio: el más cercano al centro con radio libre 10 (320).
    ini = min((s for s in zona if libre(s[0], s[1], 10)), key=lambda s: (s[0] - mx) ** 2 + (s[1] - my) ** 2)
    cx, cy = mundo(ini)

    def reparte(cands, cuantos, fijos):
        elegidos = []
        dist = {s: min([(s[0] - f[0]) ** 2 + (s[1] - f[1]) ** 2 for f in fijos] or [1e18]) for s in cands}
        for _ in range(cuantos):
            s = max(cands, key=lambda s: (dist[s], -s[0], -s[1]))
            elegidos.append(s)
            for t in cands:
                dist[t] = min(dist[t], (t[0] - s[0]) ** 2 + (t[1] - s[1]) ** 2)
        return elegidos

    lejos = lambda s, r: (s[0] - ini[0]) ** 2 + (s[1] - ini[1]) ** 2 >= (r / 32) ** 2
    ola = reparte([s for s in zona if lejos(s, 1100) and libre(s[0], s[1], 4)], NOLA, [ini])
    tienda = reparte([s for s in zona if lejos(s, 700) and libre(s[0], s[1], 7)], NTIENDA, [ini])
    rec = reparte([s for s in zona if lejos(s, 400) and libre(s[0], s[1], 4)], NREC, [ini] + tienda)
    xs = [mundo(s)[0] for s in zona]
    ys = [mundo(s)[1] for s in zona]
    vis = [max(xa, min(xs) - 256), min(ys) - 256, min(xb, max(xs) + 256), max(ys) + 256]
    vis = [float(round(v / 128) * 128) for v in vis]
    salida[e] = {
        'centro': [cx, cy],
        'inicio': [[round(cx + a), round(cy + b)] for a, b in
                   ((203, 84), (84, 203), (-84, 203), (-203, 84), (-203, -84), (-84, -203), (84, -203), (203, -84))],
        'oleada': [list(mundo(s)) for s in ola],
        'tienda': [list(mundo(s)) + [float(round(math.degrees(math.atan2(cy - mundo(s)[1], cx - mundo(s)[0])) % 360))]
                   for s in tienda],
        'municion': [list(mundo(s)) for s in rec],
        'vision': vis,
        'celdas': len(zona), 'componentes': len(tam),
    }
    dibujo[e] = (zona, ini, ola, tienda, rec)
    # Cada inicio con paso y holgura 1 (los 8 puestos quedan dentro del radio libre 320).
    for p in salida[e]['inicio']:
        assert libre(*cel(*p), 1), (e, p)
# Cámara de los dos: la caja de Toys (X 12544..27520, Y -7936..4352) a 1,5:1, centrada.
cxm, cym, alto = (12544 + 27520) / 2, (-7936 + 4352) / 2, 4352 + 7936
ancho = max(27520 - 12544, alto * 1.5)
alto = ancho / 1.5
cam = [cxm - ancho / 2, cym - alto / 2, cxm + ancho / 2, cym + alto / 2]
cam = [float(round(v / 32) * 32) for v in cam]
assert -15360 <= cam[0] and cam[2] <= OX + (W // 4) * 128 and OY <= cam[1] and cam[3] <= OY + (H // 4) * 128, cam
for e in salida:
    salida[e]['camara'] = cam
salida['destructibles'] = quitados
Path(sys.argv[4]).write_text(json.dumps(salida, indent=1))
for e in ZONAS:
    s = salida[e]
    print(f"esc {e}: celdas {s['celdas']} (componentes {s['componentes']}), centro {s['centro']}, visión {s['vision']}")
print('cámara', cam, 'destructibles', quitados)
if len(sys.argv) > 5:
    from PIL import Image, ImageDraw
    (x0, y0), (x1, y1) = cel(12544, Y0), cel(27520, Y1)
    im = Image.new('RGB', (x1 - x0, y1 - y0))
    px = im.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            px[x - x0, y1 - 1 - y] = (90, 90, 90) if paso(x, y) else (20, 20, 20)
    dr = ImageDraw.Draw(im)
    for e, (zona, ini, ola, tienda, rec) in dibujo.items():
        for s in zona:
            px[s[0] - x0, y1 - 1 - s[1]] = (60, 110, 60) if e == 4 else (60, 80, 130)
        P = lambda s: (s[0] - x0, y1 - 1 - s[1])
        for lst, col, r in ((ola, (230, 60, 60), 5), (tienda, (240, 200, 40), 7), (rec, (60, 220, 230), 4), ([ini], (255, 255, 255), 9)):
            for s in lst:
                x, y = P(s)
                dr.ellipse([x - r, y - r, x + r, y + r], outline=col, width=2)
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(sys.argv[5])
