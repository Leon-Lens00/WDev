#!/usr/bin/env python3
"""Resumen de memmix.csv (wfe_mix/memmix.c): memoria viva de game.dll por archivo .cpp y línea.
Muestra el total al principio y al final, y los lugares que más crecieron entre el primer volcado tras SEG_INICIO
(por defecto 60 s, ya cargado el mapa) y el último. Uso: memmix_resumen.py memmix.csv [SEG_INICIO]"""
import collections
import sys

ini = int(sys.argv[2]) if len(sys.argv) > 2 else 60
v = collections.defaultdict(dict)   # seg -> {(archivo, línea): (bytes, bloques)}
tot = {}
for l in open(sys.argv[1], encoding='latin-1'):
    p = l.rstrip('\r\n').split(';')
    if len(p) != 5:
        continue
    s, b, n = int(p[0]), int(p[1]), int(p[2])
    if p[3] == 'TOTAL':
        tot[s] = (b, n, int(p[4]))
    else:
        v[s][(p[3], int(p[4]))] = (b, n)
seg = sorted(tot)
a = next((s for s in seg if s >= ini), seg[0]); z = seg[-1]
MB = 1 / 1048576
print(f'volcados {len(seg)}; de {a} s a {z} s')
print(f'total contado: {tot[a][0]*MB:.1f} MB ({tot[a][1]} bloques) -> {tot[z][0]*MB:.1f} MB ({tot[z][1]} bloques); '
      f'perdidos {tot[z][2]}')
print('\nmás memoria al final:')
for k, (b, n) in sorted(v[z].items(), key=lambda x: -x[1][0])[:15]:
    print(f'  {b*MB:8.1f} MB {n:8d} bloques  {k[0]}:{k[1]}')
print(f'\nlo que más creció de {a} s a {z} s (sólo lugares entre los 60 mayores en ambos volcados):')
dif = [(v[z][k][0] - v[a][k][0], v[z][k][1] - v[a][k][1], k) for k in v[z] if k in v[a]]
dif += [(v[z][k][0], v[z][k][1], k) for k in v[z] if k not in v[a]]
for d, n, k in sorted(dif, reverse=True)[:15]:
    print(f'  {d*MB:+8.1f} MB {n:+8d} bloques  {k[0]}:{k[1]}' + ('' if k in v[a] else '  (nuevo entre los 60)'))
