#!/usr/bin/env python3
"""v28c (30/11/2026): textos de la W y la R del Fénix, sobre los objetos de v28b (= v28a).

- AFq2: al acabarse los espíritus, W vuelve a invocar (en recarga desde la invocación).
- AFq4: el huevo lanza fénix (Q) y espíritus de W, y lo que lanza pega más por venir de la R.
Uso: objetos_v28c.py ENTRADA.w3a SALIDA.w3a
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


def cambia_a(bid, cambios):
    base, nid, mods = A[bid]
    assert {m[0] for m in mods} >= set(cambios), (bid, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, lvl, dat, cambios.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila


assert [m[4] for m in A[b'AFq2'][2] if m[0] == b'aub1'][0].startswith(S('Cuatro espíritus'))
assert [m[4] for m in A[b'AFq4'][2] if m[0] == b'aub1'][0].startswith(S('Dos copias hacen Icarus'))
cambia_a(b'AFq2', {b'aub1': S('Cuatro espíritus de fuego giran 20 s alrededor del Fénix. Mientras queden, W lanza uno '
                              'al punto; al acabarse, W vuelve a invocar.|n|n|cff808080Recarga 14,62 s desde la '
                              'invocación, sin maná.|r')})
cambia_a(b'AFq4', {b'aub1': S('Dos copias hacen Icarus en espejo hacia el punto, giran juntas y nace un huevo de 10 s: '
                              '4 rayos a enemigos distintos, fénix (Q) y espíritus de fuego (W) que salen del huevo y '
                              'pegan más por venir de la R. Al final estalla y aturde 1 s.|n|n|cff808080Recarga 27 s, '
                              'sin maná.|r')})
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: textos de AFq2 y AFq4')
