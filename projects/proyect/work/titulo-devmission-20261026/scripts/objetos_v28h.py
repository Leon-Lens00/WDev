#!/usr/bin/env python3
"""v28h (30/11/2026): texto de la R del Fénix (AFq4): el huevo puede lanzar un espíritu grande. Sobre los objetos de v28g.
Uso: objetos_v28h.py ENTRADA.w3a SALIDA.w3a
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
base, nid, mods = A[b'AFq4']
viejo = S('fénix (Q) y espíritus de fuego (W) que salen del huevo')
assert viejo in [m[4] for m in mods if m[0] == b'aub1'][0]
fila = (base, nid, [(mid, ty, lvl, dat, v.replace(viejo, S('fénix (Q) y espíritus de fuego (W, a veces uno grande) que '
                                                           'salen del huevo')) if mid == b'aub1' else v, end)
                    for mid, ty, lvl, dat, v, end in mods])
atab[1][atab[1].index(A[b'AFq4'])] = fila
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: texto de AFq4')
