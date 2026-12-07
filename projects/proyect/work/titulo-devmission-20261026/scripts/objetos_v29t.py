#!/usr/bin/env python3
"""v29t (01/12/2026): textos de ALq3 (Nubes de sangre) y ALq4 (Luna de sangre), sobre v29s.
Uso: objetos_v29t.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
DESC = {
    b'ALq3': '5 nubes de sangre 8 s que se posan sobre los enemigos: cada 0,25 s lanzan un rayo de sangre que estalla en '
             'su blanco y lo hace sangrar; al matarlo buscan otro. Desatada: 7 nubes 10 s.',
    b'ALq4': 'Luna de sangre 10 s en 1750 con el aullido del anochecer: estampidas de lobos rojos gigantes desde el centro, '
             'lluvia de misiles de sangre, 3 nubes gigantes, copia que caza 12 presas y 4 lobos fantasma; al final, '
             'estallido de 4000. Desatada: 14 s, 16 presas y 4 nubes.',
}
for bid, desc in DESC.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1 and sum(m[0] == b'aub1' for m in mods) == 1, bid
    nuevo = S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')
    fila = (base, bid, [(mid, ty, lvl, dat, nuevo if mid == b'aub1' else v, end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    print(bid.decode())
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a 2 puentes')
