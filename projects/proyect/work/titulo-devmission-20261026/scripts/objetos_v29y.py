#!/usr/bin/env python3
"""v29y (02/12/2026): maná de la R, sobre v29x.

- w3u: los 9 personajes (el controlador es otra instancia del mismo tipo, Hmgd con inteligencia 1 sin subida): maná
  base 85 (+15 de la inteligencia = 100), regeneración 0,45 (+0,05 = 0,5/s) y maná inicial 30 (el j lo fija igual).
- w3a: las 9 R (puentes ANcl del controlador) con coste 100 y recarga 20 s; el tooltip dice "Recarga 20 s, 100 de maná."
Uso: objetos_v29y.py ENTRADA.w3u ENTRADA.w3a SALIDA.w3u SALIDA.w3a
"""
from pathlib import Path
import re, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, u_out, a_out = sys.argv[1:5]
uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes() and encode_w3a(aver, atab) == Path(a_in).read_bytes()

HEROES = [b'h005', b'h006', b'hIvb', b'hFnx', b'hInv', b'hSld', b'hLob', b'hYtx', b'hShi']
NUEVO = {b'umpm': struct.pack('<i', 85), b'umpr': struct.pack('<f', 0.45), b'umpi': struct.pack('<i', 30)}
U = {r[1]: r for r in utab[1]}
for h in HEROES:
    base, _, mods = U[h]
    assert base == b'Hmgd', h
    v = {m[0]: m[2] for m in mods}
    assert v[b'uint'] == struct.pack('<i', 1) and v[b'uinp'] == struct.pack('<i', 0), h
    assert v[b'umpm'] == struct.pack('<i', 135) and v[b'umpi'] == struct.pack('<i', 150), h
    assert abs(struct.unpack('<f', v[b'umpr'])[0] - 0.95) < 1e-6, h
    fila = (base, h, [(mid, ty, NUEVO.get(mid, val), end) for mid, ty, val, end in mods])
    utab[1][utab[1].index(U[h])] = fila

RS = [b'ATb4', b'ACb4', b'AIq4', b'AFq4', b'AVq4', b'ASq4', b'ALq4', b'AYq4', b'AKq4']
A = {r[1]: r for r in atab[1]}
for r in RS:
    base, _, mods = A[r]
    assert base == b'ANcl', r
    nuevos = []
    hechos = set()
    for mid, ty, lvl, dat, val, end in mods:
        if mid == b'acdn':
            assert lvl == 1
            val = struct.pack('<f', 20.)
        elif mid == b'amcs':
            assert lvl == 1 and val == struct.pack('<i', 0)
            val = struct.pack('<i', 100)
        elif mid == b'aub1':
            t = val.decode('utf-8')
            t2, n = re.subn(r'Recarga [0-9]+(?:[.,][0-9]+)? s, sin maná\.', 'Recarga 20 s, 100 de maná.', t)
            assert n == 1, (r, t[-80:])
            val = t2.encode('utf-8')
        else:
            nuevos.append((mid, ty, lvl, dat, val, end))
            continue
        hechos.add(mid)
        nuevos.append((mid, ty, lvl, dat, val, end))
    assert hechos == {b'acdn', b'amcs', b'aub1'}, (r, hechos)
    atab[1][atab[1].index(A[r])] = (base, r, nuevos)
    print(r.decode(), 'coste 100, recarga 20')

Us, As = encode(uver, utab), encode_w3a(aver, atab)
assert encode(*parse(Us)) == Us and encode_w3a(*parse_w3a(As)) == As
Path(u_out).write_bytes(Us)
Path(a_out).write_bytes(As)
print('w3u 9 personajes (maná 100, 0,5/s, inicial 30), w3a 9 R')
