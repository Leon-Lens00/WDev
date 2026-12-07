#!/usr/bin/env python3
"""v28y (01/12/2026): objetos sobre los de v28x.

- ASq4 (R del Soldado): descripción de los 4 aviones (2 en cruz y luego 2 en X).
- Cartas DS46 Granadas (BTNgrenade de Toy Soldiers) y DS47 Apoyo por radio (BTNCallToArms), copias de DL0S.
Uso: objetos_v28y.py ENTRADA.w3a ENTRADA.w3b SALIDA.w3a SALIDA.w3b
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse
from objetos_v12k import encode_w3a, parse_w3a

a_in, b_in, a_out, b_out = sys.argv[1:5]
S = lambda v: v.encode('utf-8')
BTN = 'ReplaceableTextures\\CommandButtons\\'
IMP = 'war3mapImported\\'

aver, atab = parse_w3a(Path(a_in).read_bytes())
bver, btab = parse(Path(b_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes() and encode(bver, btab) == Path(b_in).read_bytes()
A = {r[1]: k for k, r in enumerate(atab[1])}
B = {r[1]: r for r in btab[1]}

base, rid, mods = atab[1][A[b'ASq4']]
cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
assert len(cd) == 1 and sum(m[0] == b'aub1' for m in mods) == 1
desc = S('Pasan 4 aviones por el punto: 2 en cruz y, 1,5 s después, otros 2 en X. Cada uno suelta 16 bombas en línea.'
         f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')
atab[1][A[b'ASq4']] = (base, rid, [(mid, ty, lvl, dat, desc if mid == b'aub1' else v, end) for mid, ty, lvl, dat, v, end in mods])

for nid, tex, nom in [(b'DS46', S(IMP + 'BTNgrenade.blp'), S('Carta Granadas')),
                      (b'DS47', S(BTN + 'BTNCallToArms.blp'), S('Carta Apoyo por radio'))]:
    base, _, mods = B[b'DL0S']
    assert nid not in B and {m[0] for m in mods} >= {b'btxf', b'bnam'}, nid
    fila = (base, nid, [(mid, ty, tex if mid == b'btxf' else nom if mid == b'bnam' else v, end) for mid, ty, v, end in mods])
    btab[1].append(fila)
    B[nid] = fila

As, bs = encode_w3a(aver, atab), encode(bver, btab)
assert encode_w3a(*parse_w3a(As)) == As and encode(*parse(bs)) == bs
Path(a_out).write_bytes(As)
Path(b_out).write_bytes(bs)
print('w3a ASq4 descripción, w3b +2 (recarga R %g)' % cd[0])
