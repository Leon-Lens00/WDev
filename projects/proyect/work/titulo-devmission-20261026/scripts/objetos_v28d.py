#!/usr/bin/env python3
"""v28d (30/11/2026): texto de la E del Fénix (AFq3), sobre los objetos de v28c.
Uso: objetos_v28d.py ENTRADA.w3a SALIDA.w3a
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
base, nid, mods = A[b'AFq3']
assert [m[4] for m in mods if m[0] == b'aub1'][0].startswith(S('Elige un enemigo: dos copias'))
txt = S('Elige un enemigo: dos copias del Fénix vuelan hacia él y lo orbitan 5 s con su rayo, quemando la zona del '
        'blanco y golpeando a quien tocan. Al terminar, cada una le lanza un espíritu de fuego que estalla como la W. '
        'Si el blanco muere, pasan al enemigo más cercano.|n|n|cff808080Recarga 14,62 s, sin maná.|r')
fila = (base, nid, [(mid, ty, lvl, dat, txt if mid == b'aub1' else v, end) for mid, ty, lvl, dat, v, end in mods])
atab[1][atab[1].index(A[b'AFq3'])] = fila
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: texto de AFq3')
