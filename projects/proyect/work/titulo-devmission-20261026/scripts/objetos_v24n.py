#!/usr/bin/env python3
"""v24n (25/11/2026): pieza del aviso READY e imports nuevos.

- 'ubrd' = copia de 'uidn' (fondo nebulosa del título: float, Avul y Aeth) con war3mapImported\\ReadyNebula.mdx.
- war3map.imp: + ReadyNebula.mdx, las 11 BLP ReadyNebulaV4\\*.blp (efectos_v24n.py) y Ready.wav
  (sonido_ready_v24n.py).
Uso: objetos_v24n.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

W_IN, W_OUT, I_IN, I_OUT = (Path(a) for a in sys.argv[1:5])
BLP = ['BevelLight', 'EdgeGlow', 'Enamel', 'FaceSheen', 'Flash', 'LocalLight', 'RunePlate', 'Scan', 'Spark', 'Steel',
       'Trace']
IMPORTS = ['war3mapImported\\ReadyNebula.mdx', 'war3mapImported\\Ready.wav'] + [f'ReadyNebulaV4\\{n}.blp' for n in BLP]

version, tablas = parse(W_IN.read_bytes())
filas = {new: (base, new, mods) for base, new, mods in tablas[1]}


def copia(de, rid, cambios):
    assert rid not in filas and de in filas, (de, rid)
    base, _, mods = filas[de]
    campos = {c for c, *_ in mods}
    assert set(cambios) <= campos, set(cambios) - campos
    m = [(c, ty, cambios.get(c, v), rid) for c, ty, v, _ in mods]
    tablas[1].append((base, rid, m))
    filas[rid] = tablas[1][-1]


copia(b'uidn', b'ubrd', {b'umdl': b'war3mapImported\\ReadyNebula.mdx'})
out = encode(version, tablas)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
for p in IMPORTS:
    assert p not in nombres, p
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in IMPORTS)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(IMPORTS)) + imp[8:] + extra)
print(f'v24n: ubrd; imports {n} -> {n + len(IMPORTS)}')
