#!/usr/bin/env python3
"""v29i (01/12/2026): descripciones de los puentes de Yetix AYq2 (Rayo glacial con rayos que cargan).
Uso: objetos_v29i.py ENTRADA.w3a SALIDA.w3a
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
PUENTE = {
    b'AYq2': 'Rayo de 1000 que congela 2 s a lo que cruza, con muro de picos y 5 fragmentos al final. Mientras, 5 rayos en '
             'abanico crecen donde lo lanzaste; al estallar, toman impulso y salen el doble de rápidos (800, congelan 2 s).',
}
for bid, desc in PUENTE.items():
    base, _, mods = A[bid]
    cd = [struct.unpack('<f', m[4])[0] for m in mods if m[0] == b'acdn']
    assert len(cd) == 1 and sum(m[0] == b'aub1' for m in mods) == 1, bid
    v = S(desc + f'|n|n|cff808080Recarga {cd[0]:g} s, sin maná.|r')
    fila = (base, bid, [(mid, ty, lvl, dat, v if mid == b'aub1' else w, end) for mid, ty, lvl, dat, w, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    print(bid.decode())
b = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(b)) == b
Path(a_out).write_bytes(b)
print('w3a 1 descripción')
