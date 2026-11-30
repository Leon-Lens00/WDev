#!/usr/bin/env python3
"""v27h (29/11/2026), sobre los objetos de v27g.

- hCpI: copia espiritual de Ivan que carga la R (copia de hCp1, la de Cairne, con Kael.mdl).
- AIq4: texto del botón de Twilight's Eve con la carga y el área doble.
Uso: objetos_v27h.py ENTRADA.w3u ENTRADA.w3a SALIDA.w3u SALIDA.w3a
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

u_in, a_in, u_out, a_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')
uver, utab = parse(Path(u_in).read_bytes())
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
U = {r[1]: r for r in utab[1]}

base, _, mods = U[b'hCp1']
assert b'hCpI' not in U
CAMBIO = {b'umdl': S('units\\human\\Kael\\Kael.mdl'), b'unam': S('Copia espiritual (Ivan)')}
assert {m[0] for m in mods} >= set(CAMBIO)
utab[1].append((base, b'hCpI', [(mid, ty, CAMBIO.get(mid, v), end) for mid, ty, v, end in mods]))

DESC = S('Una copia de Ivan la carga 3 s: el punto atrae a los enemigos cada vez más fuerte y desde más lejos. '
         'Luego estalla en un área doble: mucho daño (más el 4 % de la vida máxima) y frena 3 s a los que '
         'sobreviven.|n|n|cff808080Recarga 90 s, sin maná.|r')
n = 0
for fila in atab[1]:
    if fila[1] == b'AIq4':
        mods = fila[2]
        for k, (mid, ty, lvl, dat, v, end) in enumerate(mods):
            if mid == b'aub1':
                assert v.startswith(S('Definitiva rápida')), v[:40]
                mods[k] = (mid, ty, lvl, dat, DESC, end)
                n += 1
assert n == 1, n

us, As = encode(uver, utab), encode_w3a(aver, atab)
assert encode(*parse(us)) == us and encode_w3a(*parse_w3a(As)) == As
Path(u_out).write_bytes(us)
Path(a_out).write_bytes(As)
print('w3u +1 (hCpI), w3a AIq4 texto')
