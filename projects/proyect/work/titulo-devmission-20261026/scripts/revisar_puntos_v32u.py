#!/usr/bin/env python3
"""v32u (06/12/2026): revisa con war3map.wpm (y el origen del w3e) los puntos de cada escenario del j.

Para cada escenario: oleada (DevWave_MarcadoresN), tienda y munición (DevTienda_DatosN), centro y salidas (Esc_CX/CY,
Esc_SX/SY) y, en VP, Tramo_*. Cuenta los que caen en celda sin paso o con menos de 64 libres alrededor, y comprueba que
los rect de visión y cámara (Esc_Vis, Esc_Cam) queden dentro de los límites del mapa.
Los tramos (VP, Pandaren y Torre) se miran todos: sus Tramo_SX/SY y Tramo_Vis; oleada/tienda/munición de cada\ntramo salen de las ramas «if Tramo == k» de cada función.\nUso: revisar_puntos_v32u.py W3E WPM WAR3MAP_J [ESCENARIOS separados por coma]
"""
import re
import struct
import sys

b = open(sys.argv[1], 'rb').read()
n = struct.unpack_from('<I', b, 13)[0]
p = 17 + 4 * n
c = struct.unpack_from('<I', b, p)[0]
p += 4 + 4 * c
VW, VH = struct.unpack_from('<II', b, p)
OX, OY = struct.unpack_from('<ff', b, p + 8)
w = open(sys.argv[2], 'rb').read()
W, H = struct.unpack_from('<ii', w, 8)
g = w[16:]
L = open(sys.argv[3], encoding='latin-1').read().split('\n')
ESC = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(range(14))
MAXX, MAXY = OX + (VW - 1) * 128, OY + (VH - 1) * 128
LIM = (-27136., -31488., 29184., 25344.)    # límites de cámara del w3i de v32u (sin márgenes)


def paso(x, y):
    cx, cy = int((x - OX) // 32), int((y - OY) // 32)
    return 0 <= cx < W and 0 <= cy < H and not g[cy * W + cx] & 2


def libre(x, y, r=64):
    return all(paso(x + dx, y + dy) for dx in (-r, 0, r) for dy in (-r, 0, r))


def cuerpo(nombre):
    try:
        i = next(k for k, l in enumerate(L) if re.match(r'\s*function %s takes' % nombre, l))
    except StopIteration:
        return []
    j = next(k for k in range(i, len(L)) if L[k].strip() == 'endfunction')
    return L[i:j]


def pares(lineas, ax, ay):
    d = {}
    for l in lineas:
        m = re.match(r'\s*(?:else)?if Tramo == (\d)', l)
        if m:
            t = int(m.group(1))
        elif l.strip() == 'else' and 't' in locals():
            t += 1
        m = re.match(r'\s*set (%s|%s)\[(\d+)\] ?= ?(-?[\d.]+)' % (ax, ay), l)
        if m:
            d.setdefault((locals().get('t'), int(m.group(2))), {})['x' if m.group(1) == ax else 'y'] = float(m.group(3))
    return [(k, v['x'], v['y']) for k, v in d.items() if 'x' in v and 'y' in v]


esc = cuerpo('Esc_Datos') + cuerpo('Esc_DatosV32u')
datos = {}
for l in esc:
    m = re.match(r'\s*set (Esc_\w+|Tramo_\w+)\[(\d+)\] ?= ?(-?[\d.]+)\s*$', l)
    if m:
        datos[(m.group(1), int(m.group(2)))] = float(m.group(3))
malos = 0
for e in ESC:
    grupos = {
        'oleada': pares(cuerpo('DevWave_Marcadores%d' % e), 'DevWave_MarcaX', 'DevWave_MarcaY'),
        'tienda': pares(cuerpo('DevTienda_Datos%d' % e), 'DevTienda_X', 'DevTienda_Y'),
        'municion': pares(cuerpo('DevTienda_Datos%d' % e), 'Recarga_X', 'Recarga_Y'),
        'salidas': [(k, datos.get(('Esc_SX', e * 8 + k)), datos.get(('Esc_SY', e * 8 + k))) for k in range(8)],
        'centro': [(0, datos.get(('Esc_CX', e)), datos.get(('Esc_CY', e)))],
    }
    TB = {3: (0, 3), 10: (3, 2), 13: (5, 3)}     # tramo 0 en Tramo_* y número de tramos (v32u)
    if e in TB:
        b, n = TB[e]
        grupos['tramos'] = [(k, datos.get(('Tramo_SX', k)), datos.get(('Tramo_SY', k))) for k in range(b * 8, (b + n) * 8)]
        for t in range(b, b + n):
            r = [datos.get(('Tramo_Vis', t * 4 + k)) for k in range(4)]
            if None in r or not (LIM[0] <= r[0] < r[2] <= LIM[2] and LIM[1] <= r[1] < r[3] <= LIM[3]):
                print(f'escenario {e}: Tramo_Vis {t} FUERA o falta {r}')
                malos += 1
    if all(not v or v[0][1] is None for v in grupos.values()):
        continue
    res = []
    for nom, pts in grupos.items():
        pts = [q for q in pts if q[1] is not None]
        sin = [q for q in pts if not paso(q[1], q[2])]
        justo = [q for q in pts if paso(q[1], q[2]) and not libre(q[1], q[2])]
        malos += len(sin)
        lim = [q for q in pts if not (LIM[0] <= q[1] <= LIM[2] and LIM[1] <= q[2] <= LIM[3])]
        malos += len(lim)
        if lim:
            res.append(f'{nom} FUERA DE LIMITES {len(lim)}')
        res.append(f'{nom} {len(pts)}' + (f' SIN PASO {len(sin)} {[(round(x), round(y)) for _, x, y in sin[:4]]}' if sin else '')
                   + (f' justos {len(justo)}' if justo else ''))
    for a in ('Esc_Vis', 'Esc_Cam'):
        r = [datos.get((a, e * 4 + k)) for k in range(4)]
        if None in r or not (LIM[0] <= r[0] < r[2] <= LIM[2] and LIM[1] <= r[1] < r[3] <= LIM[3]):
            res.append(f'{a} FUERA {r}')
            malos += 1
    print(f'escenario {e}: ' + '; '.join(res))
print('mapa', OX, OY, MAXX, MAXY, 'puntos sin paso o rect fuera:', malos)
