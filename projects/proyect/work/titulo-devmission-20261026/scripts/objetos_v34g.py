#!/usr/bin/env python3
"""v34g (08/12/2026): unidades 'usB1', 'usB2', 'usB3', copias de 'ubs1', 'ubs2', 'ubs3' (rayo, llamarada y chispas de la
antigua selección de jefes) con los modelos girados para la cámara horizontal (mdx_rotar_eje.py): SelRayo, SelLlama y
SelChispa. Añade sus tres imports a war3map.imp. Falla si un id o ruta ya existe.
Uso: objetos_v34g.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

NUEVAS = [(b'ubs1', b'usB1', 'war3mapImported\\SelRayo.mdx'), (b'ubs2', b'usB2', 'war3mapImported\\SelLlama.mdx'),
          (b'ubs3', b'usB3', 'war3mapImported\\SelChispa.mdx')]
src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
for viejo, rid, mdl in NUEVAS:
    assert not any(new == rid for t in tables for _, new, _ in t), rid
    base, _, mods = next(r for r in tables[1] if r[1] == viejo)
    assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
    tables[1].append((base, rid, [(mid, ty, mdl.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(sys.argv[2]).write_bytes(encode(version, tables))
imp = Path(sys.argv[3]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8').lower())
    i = j + 1
assert i == len(imp)
extra = b''
for _, _, ruta in NUEVAS:
    assert ruta.lower() not in names, ruta
    extra += bytes([13]) + ruta.encode() + b'\0'
Path(sys.argv[4]).write_bytes(struct.pack('<II', iv, n + len(NUEVAS)) + imp[8:] + extra)
print('usB1 usB2 usB3, imports', n + len(NUEVAS))
