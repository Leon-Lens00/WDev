#!/usr/bin/env python3
"""v26n (27/11/2026): puntos de Leon para la selva (7) y el templo (8) Zandalari (guardado-zandalari-1408).

De su puntos.json (leído del war3mapUnits.doo de su guardado): centro (sloc), oleada (nPto), tienda (nPtA, mirando
como el 'hpea' más cercano, a menos de 250; en v26i 200) y munición (nPtB). Inicios: octógono de radio 208 alrededor
del centro, como puntos_zandalari_v26m.py, comprobado con el wpm del mapa. Visión y cámara, las de puntos-v26m.json.
Los pocos puntos que caen en el borde sin paso de la plantilla (fuera de su región jugable, p. ej. X 25216 en la
selva, cuyo borde es 25120) se acercan al punto con paso más próximo dentro de la región, con 64 de margen y paso a 32
alrededor; se listan.
Uso: puntos_zandalari_v26n.py WPM_V26M ZANDALARI_JSON PUNTOS_LEON_JSON PUNTOS_V26M_JSON SALIDA_JSON
"""
import json
import math
import sys
from pathlib import Path

wpm = Path(sys.argv[1]).read_bytes()
zona = json.loads(Path(sys.argv[2]).read_text())
leon = json.loads(Path(sys.argv[3]).read_text())
viejo = json.loads(Path(sys.argv[4]).read_text())
W, H = 352 * 4, 448 * 4
OX, OY = -15360., -31744.
assert len(wpm) == 16 + W * H
paso = lambda x, y: (lambda i, j: 0 <= i < W and 0 <= j < H and not wpm[16 + j * W + i] & 2)(
    int((x - OX) // 32), int((y - OY) // 32))
out = {}


def acerca(e, que, x, y, jug):
    dentro = lambda x, y, m: jug[0] + m <= x <= jug[2] - m and jug[1] + m <= y <= jug[3] - m and paso(x, y)
    if dentro(x, y, 0):
        return [x, y]
    # destino: con paso en él y a 32 alrededor (8 direcciones), dentro de la región con 64 de margen.
    libre = lambda x, y: dentro(x, y, 64) and all(paso(x + 32 * math.cos(a * math.pi / 4), y + 32 * math.sin(a * math.pi / 4))
                                                   for a in range(8))
    for r in range(16, 401, 16):
        for a in range(32):
            nx, ny = float(round(x + r * math.cos(a * math.pi / 16))), float(round(y + r * math.sin(a * math.pi / 16)))
            if libre(nx, ny):
                print(e, que, 'movido', [x, y], '->', [nx, ny], 'a', r)
                return [nx, ny]
    raise AssertionError((e, que, x, y))


for e in ('7', '8'):
    d = dict(leon[e])
    jug = zona['selva' if e == '7' else 'templo']['jugable']
    d['wave'] = [acerca(e, 'oleada', x, y, jug) for x, y in d['wave']]
    d['ammo'] = [acerca(e, 'munición', x, y, jug) for x, y in d['ammo']]
    C = d['center']
    starts = [[float(round(C[0] + 208 * math.cos(k * math.pi / 4))), float(round(C[1] + 208 * math.sin(k * math.pi / 4)))]
              for k in range(8)]
    for x, y in starts:
        assert paso(x, y), (e, x, y)
    libres = list(d['hpea'])
    assert len(libres) == len(d['shop'])
    shop = []
    for x, y in d['shop']:
        h = min(libres, key=lambda h: (h[0] - x) ** 2 + (h[1] - y) ** 2)
        assert math.hypot(h[0] - x, h[1] - y) < 250, (e, x, y)
        libres.remove(h)
        shop.append(acerca(e, 'tienda', x, y, jug) + [h[2]])
    for x, y in d['wave'] + d['ammo'] + [s[:2] for s in shop]:
        assert paso(x, y), (e, 'sin paso', x, y)
    assert len(d['wave']) <= 100 and len(d['ammo']) <= 100 and len(shop) <= 14
    v = viejo[e]
    for x, y in d['wave'] + d['ammo'] + starts:
        assert v['vis'][0] <= x <= v['vis'][2] and v['vis'][1] <= y <= v['vis'][3], (e, 'fuera de la visión', x, y)
    out[e] = {'center': C, 'starts': starts, 'wave': d['wave'], 'shop': shop, 'ammo': d['ammo'],
              'vis': v['vis'], 'cam': v['cam']}
    print(e, 'oleada', len(d['wave']), 'tienda', len(shop), 'munición', len(d['ammo']))
Path(sys.argv[5]).write_text(json.dumps(out, indent=1))
