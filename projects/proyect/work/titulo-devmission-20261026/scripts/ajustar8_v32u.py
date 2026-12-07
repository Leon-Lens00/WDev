"""v32u (06/12/2026, ajustar8): parte del terreno que Leon acomodó en ajustar7-sin-deco (guardado 16:37) y le devuelve
el decorado de ajustar7b, siguiendo cada pieza a su sitio nuevo:
- ESD +(33, 83) casillas (y, x); Sanctuary calles +(-62, 3); el resto en su sitio (comprobado con piezas.py y por
  doodad con su entorno de 10x10 vértices);
- Centro de la Torre y la entrada de Sanctuary ya no están en el terreno de Leon: sus doodads se quitan;
- Panda Wars: las 4 copias de Leon (no salieron bien) se cambian por un mosaico 2x2 en espejo de 64x64 casillas que
  hace una X con los ríos: abajo-izquierda original, abajo-derecha volteado en X, arriba-izquierda volteado en Y,
  arriba-derecha girado 180°. Cada costura repite la misma fila/columna, así que casa exacto. Doodads espejados igual.
- Quita de la lista de tiles el que el editor añadió (Zbkl, sin usar): el motor admite 16.
Uso: ajustar8_v32u.py DIR_LEON DIR_7B DIR_PW SALIDA
"""
import collections
import math
import struct
import sys
from pathlib import Path

import numpy as np

LEON, A7B, PW, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
MUEVE = {'ESD': ((319, 2, 413, 162), (33, 83)), 'Sanctuary': ((162, 152, 278, 294), (-62, 3))}   # (y0,x0,y1,x1), (dy,dx)
QUITA = [(160, 124, 195, 147), (228, 8, 257, 45), (228, 52, 261, 85)]       # Centro, entrada SS, Panda Wars viejo
COPIAS = (121, 62, 192, 133)          # zona de las 4 copias de Leon (vértices y0,x0,y1,x1)
DEST = (123, 64)                      # esquina inferior izquierda del mosaico (vértice y, x)
TILE = {'Agrs': 'Agrs', 'Adrg': 'Adrg', 'Adrt': 'Adrt', 'Adrd': 'Zdtr', 'Agrd': 'Zgrs', 'Alvd': 'Zvin',
        'Arck': 'Zbks', 'Avin': 'Vgrt'}


def malla(d):
    b = (d / 'war3map.w3e').read_bytes()
    nt = struct.unpack_from('<I', b, 13)[0]
    tiles = [b[17 + 4 * i:21 + 4 * i].decode() for i in range(nt)]
    o = 17 + 4 * nt
    o += 4 + 4 * struct.unpack_from('<I', b, o)[0]
    w, h = struct.unpack_from('<II', b, o)
    ox, oy = struct.unpack_from('<ff', b, o + 8)
    v = np.frombuffer(b, np.uint8, 7 * w * h, o + 16).reshape(h, w, 7).copy()
    return b[:o + 16], tiles, w, h, ox, oy, v


def wpm(d):
    b = (d / 'war3map.wpm').read_bytes()
    W, H = struct.unpack_from('<II', b, 8)
    return b[:16], np.frombuffer(b, np.uint8, W * H, 16).reshape(H, W).copy()


def lee_doo(d):
    b = (d / 'war3map.doo').read_bytes()
    assert b[:4] == b'W3do' and struct.unpack_from('<II', b, 4) == (8, 11)
    n = struct.unpack_from('<I', b, 12)[0]
    o, R = 16, []
    for _ in range(n):
        s = o
        k = struct.unpack_from('<I', b, o + 42)[0]
        o += 46
        for _ in range(k):
            o += 4 + 8 * struct.unpack_from('<I', b, o)[0]
        o += 4
        R.append(bytearray(b[s:o]))
    return b[:16], R, b[o:]


cab, tiles, w, h, ox, oy, V = malla(LEON)
_, P = wpm(LEON)
cabP, _ = wpm(LEON)
# tiles: quitar los que no usa ningún vértice al final de la lista (Zbkl)
usados = set(np.unique(V[:, :, 4] & 15))
while len(tiles) > 16:
    assert len(tiles) - 1 not in usados, 'tile 17 en uso'
    tiles.pop()
nt0 = struct.unpack_from('<I', cab, 13)[0]
cab = cab[:13] + struct.pack('<I', len(tiles)) + b''.join(t.encode() for t in tiles) + cab[17 + 4 * nt0:]


def tierra(v):
    return ~(((v[:, :, 6] & 15) == 0) & ((v[:, :, 4] & 0x40) > 0))


libre_v = collections.Counter(map(bytes, V[~tierra(V)])).most_common(1)[0][0]
libre_c = collections.Counter(P[P.shape[0] // 2 - 200:P.shape[0] // 2 - 100, 40:200].ravel()).most_common(1)[0][0]
# la zona de las copias sólo puede tener tierra de las copias: su contorno de 2 vértices fuera tiene que estar libre
y0, x0, y1, x1 = COPIAS
anillo = tierra(V)[y0 - 2:y1 + 3, x0 - 2:x1 + 3].copy()
anillo[2:-2, 2:-2] = False
assert not anillo.any(), 'hay otra pieza tocando la zona de las copias'
V[y0:y1 + 1, x0:x1 + 1] = np.frombuffer(libre_v, np.uint8)
P[4 * y0:4 * y1, 4 * x0:4 * x1] = libre_c

# mosaico de Panda Wars
_, tp, wp, hp, oxp, oyp, VP = malla(PW)
_, PP = wpm(PW)
idx = np.array([tiles.index(TILE[t]) for t in tp], np.uint8)
VP[:, :, 4] = (VP[:, :, 4] & 0x70) | idx[VP[:, :, 4] & 15]
VP[:, :, 6] &= 0x0F
n = wp - 1                     # 32 casillas
assert wp == hp == 33
CUAD = {(0, 0): (False, False), (0, 1): (True, False), (1, 0): (False, True), (1, 1): (True, True)}  # (fila, col): (espejo X, espejo Y)
dy0, dx0 = DEST
for (fy, fx), (mx, my) in CUAD.items():
    sub, cel = VP, PP
    if mx:
        sub, cel = sub[:, ::-1], cel[:, ::-1]
    if my:
        sub, cel = sub[::-1], cel[::-1]
    yy, xx = dy0 + fy * n, dx0 + fx * n
    if (fy, fx) != (0, 0):      # la costura ya puesta tiene que coincidir
        if fx:
            assert (V[yy:yy + n + 1, xx] == sub[:, 0]).all() or fy, 'costura vertical'
        if fy:
            assert (V[yy, xx:xx + n + 1] == sub[0]).all() or fx, 'costura horizontal'
    V[yy:yy + n + 1, xx:xx + n + 1] = sub
    P[4 * yy:4 * (yy + n), 4 * xx:4 * (xx + n)] = cel

(OUT / 'war3map.w3e').write_bytes(cab + V.tobytes())
(OUT / 'war3map.wpm').write_bytes(cabP + P.tobytes())

# doodads
cabD, R7, _ = lee_doo(A7B)
_, RL, colaL = lee_doo(LEON)
assert not RL, 'el guardado de Leon no debía tener doodads'
_, RPW, _ = lee_doo(PW)
cuenta = collections.Counter()
nuevos = []


def casilla(r):
    x, y = struct.unpack_from('<ff', r, 8)
    return int((y - oy) // 128), int((x - ox) // 128)


tipos_pw = {}
for r in R7:
    cy, cx = casilla(r)
    if any(a <= cy < c and b <= cx < d for a, b, c, d in QUITA):
        if QUITA.index(next(q for q in QUITA if q[0] <= cy < q[2] and q[1] <= cx < q[3])) == 2:
            tipos_pw[len(tipos_pw)] = bytes(r[:4])     # mismo orden que en la fuente (agregar_pw_ss)
        cuenta['quitado'] += 1
        continue
    e = bytearray(r)
    for nombre, ((a, b, c, d), (my_, mx_)) in MUEVE.items():
        if a <= cy < c and b <= cx < d:
            x, y = struct.unpack_from('<ff', e, 8)
            struct.pack_into('<ff', e, 8, x + 128 * mx_, y + 128 * my_)
            cuenta[nombre] += 1
            break
    else:
        cuenta['en su sitio'] += 1
    nuevos.append(e)
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in R7) + 1
L = 128 * n
for (fy, fx), (mx, my) in CUAD.items():
    assert len(tipos_pw) == len(RPW), (len(tipos_pw), len(RPW))
    for i, r in enumerate(RPW):
        e = bytearray(r)
        x, y = struct.unpack_from('<ff', e, 8)
        lx, ly = x - oxp, y - oyp
        assert tipos_pw[i] == r[:4] or tipos_pw[i][:2] in (b'Dp', b'Bp'), (i, r[:4], tipos_pw[i])
        e[:4] = tipos_pw[i]
        a = struct.unpack_from('<f', e, 20)[0]
        if mx:
            lx, a = L - lx, math.pi - a
        if my:
            ly, a = L - ly, -a
        struct.pack_into('<ff', e, 8, ox + 128 * (dx0 + fx * n) + lx, oy + 128 * (dy0 + fy * n) + ly)
        struct.pack_into('<f', e, 20, a % (2 * math.pi))
        struct.pack_into('<i', e, len(e) - 4, sig)
        sig += 1
        nuevos.append(e)
        cuenta['Panda Wars mosaico'] += 1
(OUT / 'war3map.doo').write_bytes(cabD[:12] + struct.pack('<I', len(nuevos)) + b''.join(nuevos) + colaL)
print('tiles', len(tiles), 'libre', libre_v.hex(), libre_c)
print('mosaico casillas x', dx0, dx0 + 2 * n - 1, 'y', dy0, dy0 + 2 * n - 1)
print(dict(cuenta), 'total', len(nuevos), 'especiales de Leon', struct.unpack_from('<i', colaL, 4)[0])
