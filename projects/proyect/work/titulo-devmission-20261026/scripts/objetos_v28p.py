#!/usr/bin/env python3
"""v28p (30/11/2026): cartas (iconos del panel y de las cartas) de las pasivas nuevas, sobre los objetos de v28o.

- DL0P Plumas ardientes (Fénix, técnica 93): BTNImmolationOn.
- DL0Q Renacer (Fénix, técnica 94): BTNResurrection.
- DL0R Raising Heart (Ivan, técnica 104): BTNStarWand.
Copias de DL0L (carta del Fénix) con btxf y bnam cambiados. Las tres texturas están en los MPQ del juego.
Uso: objetos_v28p.py ENTRADA.w3b SALIDA.w3b
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse

b_in, b_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
bver, btab = parse(Path(b_in).read_bytes())
assert encode(bver, btab) == Path(b_in).read_bytes()
B = {r[1]: r for r in btab[1]}

for nid, tex, nom in [(b'DL0P', 'BTNImmolationOn.blp', 'Carta Plumas ardientes'),
                      (b'DL0Q', 'BTNResurrection.blp', 'Carta Renacer'),
                      (b'DL0R', 'BTNStarWand.blp', 'Carta Raising Heart')]:
    base, _, mods = B[b'DL0L']
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, S(BTN + tex) if mid == b'btxf' else S(nom) if mid == b'bnam' else v, end)
                        for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

bs = encode(bver, btab)
assert encode(*parse(bs)) == bs
Path(b_out).write_bytes(bs)
print('w3b +3 (DL0P, DL0Q, DL0R)')
