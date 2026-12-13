#!/usr/bin/env python3
"""v34d (07/12/2026): unidad 'usG1' (war3mapImported\\SelPortalQ.mdx, el portal sin cintas para el vuelo: portal_v34d.py),
copia del dummy de imagen 'uidb', y su import en war3map.imp.
Falla si un id o ruta ya existe. Uso: objetos_v34d.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

NUEVAS = [(b'usG1', 'war3mapImported\\SelPortalQ.mdx')]
IMPORTS = [m for _, m in NUEVAS]
src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'uidb')
assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
for rid, mdl in NUEVAS:
    assert not any(new == rid for t in tables for _, new, _ in t), rid
    tables[1].append((base, rid, [(mid, ty, mdl.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(sys.argv[2]).write_bytes(encode(version, tables))
imp = Path(sys.argv[3]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
extra = b''
for ruta in IMPORTS:
    assert ruta.lower() not in {x.lower() for x in names}, ruta
    extra += bytes([13]) + ruta.encode() + b'\0'
Path(sys.argv[4]).write_bytes(struct.pack('<II', iv, n + len(IMPORTS)) + imp[8:] + extra)
print('usG1, imports', n + len(IMPORTS))
