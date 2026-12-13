#!/usr/bin/env python3
"""v34z (09/12/2026), sobre los objetos de v34y: unidad 'utP2' (TndPanel2.mdx, pestaña ENEMIGOS), copia de 'uidb'; imports TndPanel2.mdx y TndHitE0/E1.mdx. (Base: v34y, utP1 e utI0)
(TndIcono.mdl, dummy de imagen opaco para los iconos de la tienda), copias de 'uidb'; imports TndPanel1.mdx,
TndIcono.mdl y TndHitP.mdx (TndPanel.mdx y TndBoton.mdx se reemplazan con el mismo nombre).
Uso: objetos_v34z.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402

u_in, u_out, i_in, i_out = sys.argv[1:5]
NUEVAS = [(b'utP2', 'war3mapImported\\TndPanel2.mdx')]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'uidb')
assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
for rid, mdl in NUEVAS:
    assert not any(new == rid for t in tables for _, new, _ in t), rid
    tables[1].append((base, rid, [(mid, ty, mdl.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(u_out).write_bytes(encode(version, tables))

IMPORTS = [m for _, m in NUEVAS] + ['war3mapImported\\TndHitE%d.mdx' % k for k in range(2)]
imp = Path(i_in).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
assert 'war3mapImported\\TndPanel.mdx' in names and 'war3mapImported\\TndBoton.mdx' in names
extra = b''
for ruta in IMPORTS:
    assert ruta.lower() not in {x.lower() for x in names}, ruta
    extra += bytes([13]) + ruta.encode() + b'\0'
Path(i_out).write_bytes(struct.pack('<II', iv, n + len(IMPORTS)) + imp[8:] + extra)
print('unidades', len(NUEVAS), 'imports', n + len(IMPORTS))
