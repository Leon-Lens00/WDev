"""v32u (06/12/2026, ajustar6): pega el suelo de Torre AAA v1.9fL en el hueco del oeste del mapa de ajuste (donde
estaba Battlegrounds), para que Leon lo acomode a mano.

Piezas (cada una con su suelo; nada de salas, muros ni puertas, que AAA crea por script, ver
docs/planes/aaa-generador-v32u.md):
- los 4 suelos de escenario que el script pinta (Pueblo, Bosque, Santuario, Hielo; primera variante de GetRandomInt),
  leídos por scripts/aaa_terreno_script.py (JSON con tiles y alturas por fila), una celda = una casilla;
- el laberinto pintado del w3e (vértices x 4..59, y 133..187) y la plaza del centro con sus 25 doodads
  (vértices x 84..106, y 90..124), con su wpm.
Los tiles de AAA (tileset Dalaran) se pasan a los 16 del mapa por parecido (TILE). Las alturas se suman a la altura
de la casilla destino. El hueco es agua profunda (capa 0): lo pegado pasa a suelo de capa 2 (la de AAA), sin agua. El paso: celdas de lo pegado transitables (valor
más común de las transitables del mapa) salvo las que AAA tiene sin paso.
Uso: agregar_aaa_v32u.py DIR_AAA DIR_JSON DIR_MAPA SALIDA
"""
import collections
import json
import struct
import sys
from pathlib import Path

import numpy as np

AD, JD, MD, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
MENUS = (192, 296, 280, 336)
CAPA = 2
TILE = {'Xdrt': 'Zdrt', 'Jdtr': 'Zdtr', 'Bdrh': 'Vdrr', 'Zsan': 'Zsan', 'Xbtl': 'Ybtl', 'Xrtl': 'Yrtl',
        'Xhdg': 'Yhdg', 'Xsqd': 'Ysqd', 'Xwmb': 'Ysqd', 'Xblm': 'Zbks', 'Ksqt': 'Zbks', 'cGc1': 'Ysqd',
        'cBc1': 'Vgrt', 'cBc2': 'Zsan', 'cWc1': 'Zsan', 'cOc1': 'Adrt'}
# pieza: (fuente, x0, y0 en vértices de la fuente o None, destino x, y en casillas del mapa)
PIEZAS = [('Pueblo', 2, 98), ('Bosque', 62, 98), ('Santuario', 122, 98),
          ('Hielo', 2, 160), ('Laberinto', 64, 160), ('Centro', 124, 160)]
CAJA_W3E = {'Laberinto': (4, 133, 59, 187), 'Centro': (84, 90, 106, 124)}


def malla(d):
    b = (d / 'war3map.w3e').read_bytes()
    nt = struct.unpack_from('<I', b, 13)[0]
    tiles = [b[17 + 4 * i:21 + 4 * i].decode() for i in range(nt)]
    o = 17 + 4 * nt
    o += 4 + 4 * struct.unpack_from('<I', b, o)[0]
    w, h = struct.unpack_from('<II', b, o)
    ox, oy = struct.unpack_from('<ff', b, o + 8)
    v = np.frombuffer(b, np.uint8, 7 * w * h, o + 16).reshape(h, w, 7).copy()
    assert o + 16 + 7 * w * h == len(b)
    return b[:o + 16], tiles, w, h, ox, oy, v


def wpm(d):
    b = (d / 'war3map.wpm').read_bytes()
    W, H = struct.unpack_from('<II', b, 8)
    return b[:16], np.frombuffer(b, np.uint8, W * H, 16).reshape(H, W).copy()


def lee_doo(d):
    b = (d / 'war3map.doo').read_bytes()
    assert b[:4] == b'W3do' and struct.unpack_from('<II', b, 4) == (8, 11)
    n = struct.unpack_from('<I', b, 12)[0]
    o, R_ = 16, []
    for _ in range(n):
        s = o
        k = struct.unpack_from('<I', b, o + 42)[0]
        o += 46
        for _ in range(k):
            o += 4 + 8 * struct.unpack_from('<I', b, o)[0]
        o += 4
        R_.append(bytearray(b[s:o]))
    ve, ne = struct.unpack_from('<ii', b, o)
    assert len(b) == o + 8 + 16 * ne
    return b[:16], R_, ve, [bytearray(b[o + 8 + 16 * i:o + 24 + 16 * i]) for i in range(ne)]


cabM, tilesM, wm, hm, oxm, oym, VM = malla(MD)
cabP, PM = wpm(MD)
cabD, RM, veM, espM = lee_doo(MD)
_, tilesA, wa, ha, oxa, oya, VA = malla(AD)
_, PA = wpm(AD)
_, RA, _, _ = lee_doo(AD)
idx = {t: tilesM.index(TILE[t]) for t in TILE}

transitable = ((PM & 2) == 0)
occ = transitable.reshape(hm - 1, 4, wm - 1, 4).any(axis=(1, 3))
for r in RM:
    x, y = struct.unpack_from('<ff', r, 8)
    occ[int((y - oym) // 128), int((x - oxm) // 128)] = True
PASO = collections.Counter(PM[transitable].tolist()).most_common(1)[0][0]
alt = VM[:, :, 0].astype(np.int32) | (VM[:, :, 1].astype(np.int32) << 8)

sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
usado = np.zeros_like(occ)
ids = collections.Counter()
for nombre, dx0, dy0 in PIEZAS:
    if nombre in CAJA_W3E:
        x0, y0, x1, y1 = CAJA_W3E[nombre]
        w, h = x1 - x0 + 1, y1 - y0 + 1
        tex = [[tilesA[VA[y0 + y, x0 + x, 4] & 15] for x in range(w)] for y in range(h)]
        hz = [[((int(VA[y0 + y, x0 + x, 0]) | int(VA[y0 + y, x0 + x, 1]) << 8) - 8192) // 4 for x in range(w)]
              for y in range(h)]
        bloq = PA[4 * y0:4 * y1, 4 * x0:4 * x1]
    else:
        j = json.loads((JD / f'{nombre}-0.json').read_text())
        w, h = j['ancho'], j['alto']
        tex = [[j['leyenda'][c] for c in fila] for fila in j['filas_sur_a_norte']]
        hz = j['alturas']['filas_sur_a_norte'] if 'alturas' in j else [[0] * w for _ in range(h)]
        bloq = None
    # casillas que ocupa: (w-1) x (h-1); vértices w x h
    Xs, Ys = slice(dx0, dx0 + w - 1), slice(dy0, dy0 + h - 1)
    assert dx0 >= 1 and dy0 >= 1 and dx0 + w < wm - 1 and dy0 + h < hm - 1, nombre
    assert not occ[Ys, Xs].any(), nombre + ' pisa algo ocupado'
    assert not usado[dy0 - 1:dy0 + h, dx0 - 1:dx0 + w].any(), nombre + ' toca otra pieza'
    assert dx0 + w - 1 < MENUS[0] or dy0 + h - 1 < MENUS[1], nombre + ' en los menús'
    assert not (VM[dy0:dy0 + h, dx0:dx0 + w, 4] & 0x80).any(), nombre + ' sobre borde del mapa'
    usado[Ys, Xs] = True
    for y in range(h):
        for x in range(w):
            v = VM[dy0 + y, dx0 + x]
            v[4] = (v[4] & 0xA0) | idx[tex[y][x]]   # fuera agua (0x40) y rampa (0x10)
            v[6] = (v[6] & 0xF0) | CAPA
            a = alt[dy0 + y, dx0 + x] + 4 * int(hz[min(y, len(hz) - 1)][min(x, len(hz[0]) - 1)])
            v[0], v[1] = a & 255, (a >> 8) & 255
    zona = PM[4 * dy0:4 * (dy0 + h - 1), 4 * dx0:4 * (dx0 + w - 1)]
    zona[:] = PASO
    if bloq is not None:
        zona[(bloq & 2) != 0] = bloq[(bloq & 2) != 0]
    n = 0
    if nombre in CAJA_W3E:
        DXw, DYw = oxm - oxa + 128 * (dx0 - x0), oym - oya + 128 * (dy0 - y0)
        for r in RA:
            x, y = struct.unpack_from('<ff', r, 8)
            cx, cy = int((x - oxa) // 128), int((y - oya) // 128)
            if x0 <= cx < x1 and y0 <= cy < y1:
                e = bytearray(r)
                struct.pack_into('<ff', e, 8, x + DXw, y + DYw)
                assert (int((x + DXw - oxm) // 128), int((y + DYw - oym) // 128)) == (cx - x0 + dx0, cy - y0 + dy0)
                if e[:4] == b'ara5':   # AAA: YSll sólo con nombre propio («Farol en extremo de pared Rosa»)
                    e[:4] = b'YSll'
                struct.pack_into('<i', e, len(e) - 4, sig)
                sig += 1
                RM.append(e)
                ids[e[:4].decode()] += 1
                n += 1
    print(nombre, 'casillas x', dx0, dx0 + w - 2, 'y', dy0, dy0 + h - 2, 'doodads', n,
          'tiles', collections.Counter(TILE[t] for f in tex for t in f).most_common(4))

(OUT / 'war3map.w3e').write_bytes(cabM + VM.tobytes())
(OUT / 'war3map.wpm').write_bytes(cabP + PM.tobytes())
(OUT / 'war3map.doo').write_bytes(cabD[:12] + struct.pack('<I', len(RM)) + b''.join(RM) +
                                  struct.pack('<ii', veM, len(espM)) + b''.join(espM))
print('paso', PASO, 'doodads', dict(ids), 'total doo', len(RM))
