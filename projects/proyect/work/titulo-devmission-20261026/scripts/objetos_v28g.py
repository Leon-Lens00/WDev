#!/usr/bin/env python3
"""v28g (30/11/2026): texto de la W del Fénix (AFq2) con el espíritu base, sobre los objetos de v28f.
Uso: objetos_v28g.py ENTRADA.w3a SALIDA.w3a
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
base, nid, mods = A[b'AFq2']
assert [m[4] for m in mods if m[0] == b'aub1'][0].startswith(S('Durante 5 s, cada enemigo'))
txt = S('Durante 5 s, cada enemigo que mates suelta un espíritu de fuego que viene a girar alrededor del Fénix (hasta '
        '10, repartidos en círculo), y encima va un espíritu base más grande. Al acabar, salen hacia enemigos al azar a 1500 y estallan como una bomba con rayo '
        'del cielo (el base, con el doble de daño y más área); si hay menos enemigos que espíritus, se reparten entre ellos. Sin enemigos, se apagan.|n|n'
        '|cff808080Recarga 14,62 s, sin maná.|r')
fila = (base, nid, [(mid, ty, lvl, dat, txt if mid == b'aub1' else v, end) for mid, ty, lvl, dat, v, end in mods])
atab[1][atab[1].index(A[b'AFq2'])] = fila
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: texto de AFq2')
