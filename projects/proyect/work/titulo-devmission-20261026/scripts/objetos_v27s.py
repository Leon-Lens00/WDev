#!/usr/bin/env python3
"""v27s (30/11/2026), sobre los objetos de v27r. Vida y daño fijos por tipo (sin BonusMod) y vida de jefes por jugador.

- Comunes 'zc' r k: la vida que tenían en el mapa 1 de Rush (3,75 × Vida_Comun(k) del j de v27r).
- Élites 'ze' r k: 10 × la de su común (Leon), sin crecer por jugadores.
- Jefes 'zj' r k: la del mapa 1 de Rush, (2676 + 100 floor(k/2)) × 9,22 × 0,7; 'zj' r 0 nuevo (jefe de la wave 1, antes
  la élite 'ze' r 0): copia de su élite, escala 4, mejora 'Rdjv'.
- Daño medio por golpe (dado 1d3, base = media - 2; mismas cadencias): comunes 12/12/12/16/16/16/20/16/24/32,
  élites el doble, jefes 36 (k 0) y 40..73 (k 1-9), la tabla del plan (+50 % y +35 %).
- Los tipos antiguos sin raza 'ne0k'/'nj0k' con los mismos valores.
- Héroes 'Hmgd' de 90 de vida: 150 (Leon).
- w3q 'Rdjv': rhpo +35 % por nivel (base 0,35, mod 0,35), 7 niveles (8 jugadores).
Uso: objetos_v27s.py ENTRADA.w3u SALIDA.w3u ENTRADA.w3q SALIDA.w3q
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from objetos_v12k import encode_w3a, parse_w3a

u_in, u_out, q_in, q_out = sys.argv[1:5]
i32 = lambda v: struct.pack('<i', v)
f32 = lambda v: struct.pack('<f', v)

VC = [120., 110., 120., 180., 170., 210., 300., 200., 380., 480.]
COMUN = [int(3.75 * v + 0.5) for v in VC]
ELITE = [10 * v for v in COMUN]
JEFE = [int((2676 + 100 * (k // 2)) * 9.22 * 0.7 + 0.5) for k in range(10)]
D_COMUN = [12, 12, 12, 16, 16, 16, 20, 16, 24, 32]
D_ELITE = [2 * d for d in D_COMUN]
D_JEFE = [36, 40, 45, 49, 53, 57, 61, 65, 69, 73]

ver, tab = parse(Path(u_in).read_bytes())
assert encode(ver, tab) == Path(u_in).read_bytes()
filas = {r[1]: r for r in tab[1]}
usados = {r[1] for r in tab[1]} | {r[0] for r in tab[0]}


def pon(fila, mid, ty, v):
    base, new, mods = fila
    for k, (m, t, vv, end) in enumerate(mods):
        if m == mid:
            assert t == ty, (new, mid, t, ty)
            mods[k] = (m, t, v, end)
            return
    end = mods[0][3] if mods else b'\0\0\0\0'
    mods.append((mid, ty, v, end))


def ajusta(fila, vida, dano):
    pon(fila, b'uhpm', 0, i32(vida))
    pon(fila, b'ua1b', 0, i32(dano - 2))
    pon(fila, b'ua1d', 0, i32(1))
    pon(fila, b'ua1s', 0, i32(3))


n = {'zc': 0, 'ze': 0, 'zj': 0, 'nuevos': 0, 'heroes': 0, 'viejos': 0}
for r in range(9):
    for k in range(10):
        c = b'zc' + bytes([48 + r, 48 + k])
        e = b'ze' + bytes([48 + r, 48 + k])
        j = b'zj' + bytes([48 + r, 48 + k])
        ajusta(filas[c], COMUN[k], D_COMUN[k]); n['zc'] += 1
        ajusta(filas[e], ELITE[k], D_ELITE[k]); n['ze'] += 1
        if k == 0:
            assert j not in usados, j
            base, _, mods = filas[e]
            nueva = (base, j, [tuple(m) for m in mods])
            nom = dict((m[0], m[2]) for m in mods)[b'unam']
            assert nom.startswith('Élite: '.encode()), nom
            pon(nueva, b'unam', 3, 'Jefe: '.encode() + nom[len('Élite: '.encode()):])
            pon(nueva, b'usca', 1, f32(4.))
            pon(nueva, b'ussc', 1, f32(4.4))
            pon(nueva, b'udef', 0, i32(4))
            pon(nueva, b'upgr', 3, b'Rdjv')
            ajusta(nueva, JEFE[0], D_JEFE[0])
            tab[1].append(nueva); n['nuevos'] += 1
        else:
            assert dict((m[0], m[2]) for m in filas[j][2]).get(b'upgr') == b'Rdjv', j
            ajusta(filas[j], JEFE[k], D_JEFE[k]); n['zj'] += 1
for k in range(10):
    e = b'ne0' + bytes([48 + k])
    if e in filas:
        ajusta(filas[e], ELITE[k], D_ELITE[k]); n['viejos'] += 1
for k in range(1, 10):
    j = b'nj0' + (b'A' if k == 9 else bytes([49 + k]))
    if j in filas:
        ajusta(filas[j], JEFE[k], D_JEFE[k]); n['viejos'] += 1
for fila in tab[1]:
    d = dict((m[0], m[2]) for m in fila[2])
    if fila[0] == b'Hmgd' and d.get(b'uhpm') == i32(90):
        pon(fila, b'uhpm', 0, i32(150)); n['heroes'] += 1
assert n['heroes'] >= 3, n
U = encode(ver, tab)
assert encode(*parse(U)) == U
Path(u_out).write_bytes(U)

qv, qt = parse_w3a(Path(q_in).read_bytes())
assert encode_w3a(qv, qt) == Path(q_in).read_bytes()
fila = next(f for f in qt[1] if f[1] == b'Rdjv')
cam = {b'glvl': i32(7), b'gba1': f32(0.35), b'gmo1': f32(0.35),
       b'gnam': 'Vida de jefe por jugador (+35 %)'.encode()}
hechos = 0
for k, (mid, ty, lvl, dat, v, end) in enumerate(fila[2]):
    if mid in cam:
        fila[2][k] = (mid, ty, lvl, dat, cam[mid], end); hechos += 1
assert hechos == len(cam), hechos
Q = encode_w3a(qv, qt)
assert encode_w3a(*parse_w3a(Q)) == Q
Path(q_out).write_bytes(Q)
print('w3u:', n, 'comunes', COMUN, 'élites', ELITE, 'jefes', JEFE, '| w3q: Rdjv +35 % × 7')
