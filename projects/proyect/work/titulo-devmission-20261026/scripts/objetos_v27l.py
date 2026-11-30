#!/usr/bin/env python3
"""v27l (29/11/2026), sobre los objetos de v27k: la W de Ivan (AIq2) a punto, como su base ACb5 (Ncl2 2), y textos de
AIq2, AIq4 y AIqP. Uso: objetos_v27l.py ENTRADA.w3a SALIDA.w3a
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
    b'AIq2': {b'Ncl2': b'\x02\0\0\0', b'aub1': S(
        'Lanza una copia de Ivan al punto (hasta 900). Al caer suelta 5 novas de hielo, una por segundo y cada una más '
        'grande (más aún con el tier): dañan y frenan 3 s; la última congela 1 s a los del centro.'
        '|n|n|cff808080Recarga 14,62 s, sin maná.|r')},
    b'AIq4': {b'aub1': S(
        'Una copia de Ivan la carga 10 s: el punto atrae a los enemigos cada vez más fuerte y desde más lejos, y la Q, '
        'la W y los fénix de Ivan saltan dentro del área. Luego estalla en un área doble y frena 3 s a los que '
        'sobreviven.|n|n|cff808080Recarga 27 s, sin maná.|r')},
    b'AIqP': {b'aub1': S(
        'Al acertar con las armas, un rayo cae sobre el enemigo con más vida y daña en área; salta a 2 enemigos más y '
        'uno más cada 2 tiers. Además, como mucho cada 3 s, lanza su Q, W o E al 50 % sobre el blanco, y a veces la R '
        '(una cada 30 s).')},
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
print('w3a: AIq2 a punto; textos de AIq2, AIq4 y AIqP')
