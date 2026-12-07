#!/usr/bin/env python3
"""v27t (30/11/2026), sobre los objetos de v27s: élites con 6 × la vida de su común (antes 10) y jefes con un 35 % menos.
Leon: "elites su vida respecto al comun bajar de x10 a x6, vidas de jefe reducir un 35%".
Toca 'ze' r k (de 'zc' r k), 'zj' r k (k 0-9) y los antiguos 'ne0k' (×6 de los comunes por k) y 'nj0k'. w3q igual.
Uso: objetos_v27t.py ENTRADA.w3u SALIDA.w3u
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

u_in, u_out = sys.argv[1:3]
ver, tab = parse(Path(u_in).read_bytes())
assert encode(ver, tab) == Path(u_in).read_bytes()
filas = {r[1]: r for r in tab[1]}


def vida(f):
    return next(struct.unpack('<i', m[2])[0] for m in f[2] if m[0] == b'uhpm')


def pon(f, v):
    mods = f[2]
    k = next(k for k, m in enumerate(mods) if m[0] == b'uhpm')
    mods[k] = (b'uhpm', 0, struct.pack('<i', v), mods[k][3])


comun = {}
n = {'ze': 0, 'zj': 0, 'viejos': 0}
for r in range(9):
    for k in range(10):
        c, e, j = (p + bytes([48 + r, 48 + k]) for p in (b'zc', b'ze', b'zj'))
        comun[k] = vida(filas[c])
        assert vida(filas[e]) == 10 * comun[k], e
        pon(filas[e], 6 * comun[k]); n['ze'] += 1
        pon(filas[j], int(vida(filas[j]) * 0.65 + 0.5)); n['zj'] += 1
for k in range(10):
    e = b'ne0' + bytes([48 + k])
    if e in filas:
        pon(filas[e], 6 * comun[k]); n['viejos'] += 1
for k in range(1, 10):
    j = b'nj0' + (b'A' if k == 9 else bytes([49 + k]))
    if j in filas:
        pon(filas[j], int(vida(filas[j]) * 0.65 + 0.5)); n['viejos'] += 1
Uo = encode(ver, tab)
assert encode(*parse(Uo)) == Uo
Path(u_out).write_bytes(Uo)
print('w3u:', n, 'élites', [6 * comun[k] for k in range(10)],
      'jefes', [vida(filas[b'zj0' + bytes([48 + k])]) for k in range(10)])
