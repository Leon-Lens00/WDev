#!/usr/bin/env python3
"""v28n (30/11/2026): texto de la R de Ivan (AIq4) con el planeta, sobre los objetos de v28m.
Uso: objetos_v28n.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
CAMBIOS = {
    b'AIq4': [('el área crece desde el punto y frena al 50 % a los enemigos que están dentro, y la Q',
               'su planeta vuelve sobre el punto y crece con el área entre explosiones, frena al 50 % a los enemigos '
               'que están dentro, y la Q'),
              ('Luego estalla en un área doble', 'Al final el planeta estalla en un área doble')],
}
for bid, pares in CAMBIOS.items():
    base, nid, mods = A[bid]
    nuevos = []
    for mid, ty, lvl, dat, v, end in mods:
        if mid == b'aub1':
            for viejo, nuevo in pares:
                assert v.count(S(viejo)) == 1, (bid, viejo)
                v = v.replace(S(viejo), S(nuevo))
        nuevos.append((mid, ty, lvl, dat, v, end))
    atab[1][atab[1].index(A[bid])] = (base, nid, nuevos)
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: texto de AIq4')
