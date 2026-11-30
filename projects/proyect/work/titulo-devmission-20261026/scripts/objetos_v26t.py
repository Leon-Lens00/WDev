#!/usr/bin/env python3
"""v26t (27/11/2026): unidad 'upjF', copia del dummy de imagen 'uidb' con el modelo war3mapImported\\JefePresFondo.mdx
(jefe_fondo_v26t.py), y su import en war3map.imp. Falla si el id o la ruta ya existen.
Uso: objetos_v26t.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

MODELO = 'war3mapImported\\JefePresFondo.mdx'
src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
assert not any(new == b'upjF' for t in tables for _, new, _ in t)
base, _, mods = next(r for r in tables[1] if r[1] == b'uidb')
assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
tables[1].append((base, b'upjF', [(mid, ty, MODELO.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(sys.argv[2]).write_bytes(encode(version, tables))
imp = Path(sys.argv[3]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp) and MODELO not in names
Path(sys.argv[4]).write_bytes(struct.pack('<II', iv, n + 1) + imp[8:] + bytes([13]) + MODELO.encode() + b'\0')
print('upjF', MODELO, 'imports', n + 1)
