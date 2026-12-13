#!/usr/bin/env python3
"""v34u (09/12/2026), sobre el w3a de v34t: la R normal de 7 personajes dura la mitad; lo dice su descripción.
Uso: objetos_v34u.py IN_W3A OUT_W3A
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a  # noqa: E402

a_in, a_out = sys.argv[1:3]
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
R = ['ACb4', 'AIq4', 'AFq4', 'AVq4', 'ALq4', 'AYq4', 'AKq4']
V = ' Sin cargar hace el 40 % del daño.'
N = ' Sin cargar hace el 40 % del daño y dura la mitad.'
A = {r[1]: i for i, r in enumerate(atab[1])}
for a in R:
    i = A[a.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    k = [j for j, m in enumerate(mods) if m[0] == b'aub1']
    assert len(k) == 1
    m = mods[k[0]]
    t = m[4].decode('utf-8')
    assert t.count(V) == 1 and N not in t, a
    mods[k[0]] = (m[0], m[1], m[2], m[3], t.replace(V, N).encode('utf-8'), m[5])
    atab[1][i] = (base, rid, mods)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('R', len(R))
