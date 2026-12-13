#!/usr/bin/env python3
"""v34e (07/12/2026): añade a war3map.imp las rutas que vuelven del v32m (modelos de elegir, sus texturas y el sonido).
Falla si alguna ya está. Uso: imports_v34e.py IN_IMP OUT_IMP RUTA...
"""
import struct, sys
from pathlib import Path
imp = Path(sys.argv[1]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8').lower())
    i = j + 1
assert i == len(imp)
extra = b''
for r in sys.argv[3:]:
    assert r.lower() not in names, r
    extra += bytes([13]) + r.encode() + b'\0'
Path(sys.argv[2]).write_bytes(struct.pack('<II', iv, n + len(sys.argv) - 3) + imp[8:] + extra)
print('imports', n + len(sys.argv) - 3)
