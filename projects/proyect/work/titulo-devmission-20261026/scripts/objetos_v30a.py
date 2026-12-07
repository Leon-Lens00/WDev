#!/usr/bin/env python3
"""v30a (02/12/2026): maná de los 9 personajes, sobre v29z.

Leon: "los personajes estan con 85 de mana, eleji ivan y solo llegaba a 85". v29y contaba con +15 de maná y +0,05/s
de la inteligencia 1, pero los personajes no son héroes (id en minúscula: 'h005', 'hIvb'...), así que los atributos
no suman. Ahora el w3u da el valor entero: maná 100 y 0,5/s; el inicial sigue en 30.
Uso: objetos_v30a.py ENTRADA.w3u SALIDA.w3u
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse

u_in, u_out = sys.argv[1:3]
uver, utab = parse(Path(u_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
HEROES = [b'h005', b'h006', b'hIvb', b'hFnx', b'hInv', b'hSld', b'hLob', b'hYtx', b'hShi']
NUEVO = {b'umpm': struct.pack('<i', 100), b'umpr': struct.pack('<f', 0.5)}
U = {r[1]: r for r in utab[1]}
for h in HEROES:
    base, _, mods = U[h]
    assert h[:1].islower(), h          # no es héroe: los atributos no suman maná
    v = {m[0]: m[2] for m in mods}
    assert v[b'umpm'] == struct.pack('<i', 85) and v[b'umpi'] == struct.pack('<i', 30), h
    assert abs(struct.unpack('<f', v[b'umpr'])[0] - 0.45) < 1e-6, h
    utab[1][utab[1].index(U[h])] = (base, h, [(mid, ty, NUEVO.get(mid, val), end) for mid, ty, val, end in mods])
Us = encode(uver, utab)
assert encode(*parse(Us)) == Us
Path(u_out).write_bytes(Us)
print('w3u 9 personajes: maná 100, 0,5/s, inicial 30')
