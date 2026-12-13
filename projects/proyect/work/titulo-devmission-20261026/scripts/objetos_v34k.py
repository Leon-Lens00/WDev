#!/usr/bin/env python3
"""v34k (08/12/2026): destructible de piel 'XMgr' (MenHexHecho.blp, velo de escenario superado), copia de 'DT33' como
las de v33z, y su import en war3map.imp. Falla si el id o la ruta ya existen.
Uso: objetos_v34k.py IN_W3B OUT_W3B IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

RID, TEX, NOM = b'XMgr', 'war3mapImported\\MenHexHecho.blp', 'MenHexHecho'
src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
assert not any(new == RID for t in tables for _, new, _ in t)
base, _, mods = next(r for r in tables[1] if r[1] == b'DT33')
assert sum(mid == b'btxf' for mid, _, _, _ in mods) == 1 and sum(mid == b'bnam' for mid, _, _, _ in mods) == 1
tables[1].append((base, RID, [(mid, ty, TEX.encode() if mid == b'btxf' else NOM.encode() if mid == b'bnam' else v, end)
                              for mid, ty, v, end in mods]))
Path(sys.argv[2]).write_bytes(encode(version, tables))
imp = Path(sys.argv[3]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8').lower())
    i = j + 1
assert i == len(imp) and TEX.lower() not in names
Path(sys.argv[4]).write_bytes(struct.pack('<II', iv, n + 1) + imp[8:] + bytes([13]) + TEX.encode() + b'\0')
print('XMgr, imports', n + 1)
