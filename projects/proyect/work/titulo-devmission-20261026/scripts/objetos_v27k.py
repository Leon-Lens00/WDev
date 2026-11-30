#!/usr/bin/env python3
"""v27k (29/11/2026), sobre los objetos de v27j: E Fénix de Ivan.

- AIq5: copia de ACb3 (la E de Cairne: casilla, tecla E, punto a 1200... y recarga 14,62), «Ivan: Fénix».
- DL0K: carta con BTNMarkOfFire (copia de DL07).
Uso: objetos_v27k.py ENTRADA.w3a ENTRADA.w3b SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

a_in, b_in, a_out, b_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes() and encode(bver, btab) == Path(b_in).read_bytes()
A = {r[1]: r for r in atab[1]}
B = {r[1]: r for r in btab[1]}
assert b'AIq5' not in A and b'DL0K' not in B

CAMBIO = {b'anam': S('Ivan: Fénix'), b'aart': S(BTN + 'BTNMarkOfFire.blp'), b'atp1': S('Fénix (|cffffcc00E|r)'),
          b'aub1': S('Varios fénix vuelan al punto, se elevan mirando hacia arriba y caen en picado: cada uno estalla '
                     'en un área grande y empuja a los enemigos. 3 fénix en T1 y uno más cada 2 tiers (6 en T7).'
                     '|n|n|cff808080Recarga 14,62 s, sin maná.|r')}
base, _, mods = A[b'ACb3']
assert {m[0] for m in mods} >= set(CAMBIO)
assert [m[4] for m in mods if m[0] == b'Ncl2'] == [b'\x02\0\0\0']
atab[1].append((base, b'AIq5', [(mid, ty, lvl, dat, CAMBIO.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods]))

base, _, mods = B[b'DL07']
assert {m[0] for m in mods} >= {b'btxf', b'bnam'}
btab[1].append((base, b'DL0K', [(mid, ty, S(BTN + 'BTNMarkOfFire.blp') if mid == b'btxf' else S('Carta AIq5')
                                 if mid == b'bnam' else v, end) for mid, ty, v, end in mods]))

As, bs = encode_w3a(aver, atab), encode(bver, btab)
assert encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(bs)
print('w3a +1 (AIq5), w3b +1 (DL0K)')
