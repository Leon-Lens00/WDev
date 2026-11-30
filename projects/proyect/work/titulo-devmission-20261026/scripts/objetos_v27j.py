#!/usr/bin/env python3
"""v27j (29/11/2026), sobre los objetos de v27i: recargas de Ivan como Cairne/Tauren (se copian los bytes de acdn de
ACb1, ACb5 y ACb4: Q 9,75, W 14,62, R 27) y textos de AIq1, AIq2 y AIq4. AIq3 queda sin usar (el escudo es pasivo).
Uso: objetos_v27j.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}


def campo(fila, mid):
    v = [m for m in fila[2] if m[0] == mid]
    assert len(v) == 1, (fila[1], mid)
    return v[0][4]


T = {
    b'AIq1': (b'ACb1', 'Lanza una copia de Ivan al punto (hasta 1200). Al caer suelta un rayo al enemigo más cercano que '
             'salta entre enemigos: 4 en T1 y uno más por tier (10 en T7). Cada salto daña al enemigo y a los de su lado.'),
    b'AIq2': (b'ACb5', 'Lanza una copia de Ivan al punto (hasta 900). Al caer suelta 5 novas de hielo seguidas, cada una '
             'más grande (más aún con el tier): dañan y frenan 3 s; la última congela 1 s a los del centro.'),
    b'AIq4': (b'ACb4', 'Una copia de Ivan la carga 10 s: el punto atrae a los enemigos cada vez más fuerte y desde más '
             'lejos, y la Q y la W de Ivan saltan dentro del área. Luego estalla en un área doble y frena 3 s a los '
             'que sobreviven.'),
}
for bid, (de, desc) in T.items():
    cd = campo(A[de], b'acdn')
    fila = A[bid]
    n = 0
    for k, (mid, ty, lvl, dat, v, end) in enumerate(fila[2]):
        if mid == b'acdn':
            fila[2][k] = (mid, ty, lvl, dat, cd, end)
            n += 1
        elif mid == b'aub1':
            fila[2][k] = (mid, ty, lvl, dat, S(desc + '|n|n|cff808080Recarga %s s, sin maná.|r'
                                                % ('%g' % struct.unpack('<f', cd)[0]).replace('.', ',')[:5]), end)
            n += 1
    assert n == 2, bid
    print(bid.decode(), 'recarga', round(struct.unpack('<f', cd)[0], 2))
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
