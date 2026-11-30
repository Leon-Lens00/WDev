#!/usr/bin/env python3
"""v27q (29/11/2026), sobre los objetos de v27p: textos de la Q (AIq1, 5 rayos cada 0,5 s) y la W (AIq2, novas cada
0,5 s) de Ivan. Uso: objetos_v27q.py ENTRADA.w3a SALIDA.w3a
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
T = {
    b'AIq1': {b'aub1': S(
        'Lanza una copia de Ivan al punto (hasta 1200). Al caer canaliza 5 rayos, uno cada 0,5 s, al enemigo más '
        'cercano; cada uno salta entre enemigos: 4 en T1 y uno más por tier (10 en T7). Cada salto daña al enemigo y a '
        'los de su lado.|n|n|cff808080Recarga 9,75 s, sin maná.|r')},
    b'AIq2': {b'aub1': S(
        'Lanza una copia de Ivan al punto (hasta 900). Al caer suelta 5 novas de hielo, una cada 0,5 s y cada una más '
        'grande (más aún con el tier): dañan y frenan 3 s; la última congela 1 s a los del centro.'
        '|n|n|cff808080Recarga 14,62 s, sin maná.|r')},
}
for bid, cam in T.items():
    fila = A[bid]
    n = 0
    for k, (mid, ty, lvl, dat, v, end) in enumerate(fila[2]):
        if mid in cam:
            fila[2][k] = (mid, ty, lvl, dat, cam[mid], end)
            n += 1
    assert n == len(cam), bid
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: textos de AIq1 y AIq2')
