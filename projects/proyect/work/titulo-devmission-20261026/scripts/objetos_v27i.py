#!/usr/bin/env python3
"""v27i (29/11/2026), sobre los objetos de v27h: texto del botón AIq4 (Twilight's Eve con carga de 10 s, Q y W dentro).
Uso: objetos_v27i.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
DESC = S('Una copia de Ivan la carga 10 s: el punto atrae a los enemigos cada vez más fuerte y desde más lejos, y '
         'la Q y la W de Ivan saltan dentro del área. Luego estalla en un área doble: mucho daño (más el 4 % de la '
         'vida máxima) y frena 3 s a los que sobreviven.|n|n|cff808080Recarga 90 s, sin maná.|r')
n = 0
for fila in atab[1]:
    if fila[1] == b'AIq4':
        for k, (mid, ty, lvl, dat, v, end) in enumerate(fila[2]):
            if mid == b'aub1':
                assert v.startswith(S('Una copia de Ivan la carga 3 s')), v[:40]
                fila[2][k] = (mid, ty, lvl, dat, DESC, end)
                n += 1
assert n == 1, n
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a AIq4 texto')
