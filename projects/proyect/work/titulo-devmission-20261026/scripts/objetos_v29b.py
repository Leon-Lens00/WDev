#!/usr/bin/env python3
"""v29b (01/12/2026): objetos sobre los de v29a. ASq2 (W del Soldado): descripción con los 8 barriles explosivos.
Uso: objetos_v29b.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: k for k, r in enumerate(atab[1])}
VIEJA = 'Deja una torreta que dispara ráfagas a los enemigos cercanos durante 20 s.'.encode('utf-8')
NUEVA = ('Deja una torreta que dispara ráfagas a los enemigos cercanos durante 20 s, rodeada de 8 barriles explosivos: '
         'estallan si llega un enemigo, prenden a los de al lado y, al final, los que queden.').encode('utf-8')
base, rid, mods = atab[1][A[b'ASq2']]
assert sum(m[0] == b'aub1' and m[4].count(VIEJA) == 1 for m in mods) == 1
atab[1][A[b'ASq2']] = (base, rid, [(mid, ty, lvl, dat, v.replace(VIEJA, NUEVA) if mid == b'aub1' else v, end)
                                    for mid, ty, lvl, dat, v, end in mods])
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a ASq2 con barriles')
