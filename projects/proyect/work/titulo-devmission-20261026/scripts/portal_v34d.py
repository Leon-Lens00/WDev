#!/usr/bin/env python3
"""v34d (07/12/2026): del BlueShimmeringPortal.mdx original (sólo lectura) salen dos modelos:
- SelPortal.mdx: los 10 emisores de partículas (PRE2) con ModelSpace (0x80000), así las partículas se mueven con el
  portal y no dejan rastro al subir.
- SelPortalQ.mdx: igual y además las 6 cintas (RIBB, los rayos; en WC3 no tienen modo de espacio del modelo y viven
  0,4-0,6 s) con emisión 0. Lo usa la unidad 'usG1' sólo durante el vuelo.
Uso: portal_v34d.py ORIGINAL.mdx SALIDA_DIR
"""
import struct, sys
from pathlib import Path

b = bytearray(Path(sys.argv[1]).read_bytes())
assert b[:4] == b'MDLX'
pre2, ribb = [], []
i = 4
while i < len(b):
    tag = bytes(b[i:i + 4]); n = struct.unpack_from('<I', b, i + 4)[0]
    if tag in (b'PRE2', b'RIBB'):
        o, end = i + 8, i + 8 + n
        while o < end:
            incl, nincl = struct.unpack_from('<II', b, o)
            (pre2 if tag == b'PRE2' else ribb).append((o, nincl))
            o += incl
        assert o == end
    i += 8 + n
assert i == len(b) and len(pre2) == 10 and len(ribb) == 6, (len(pre2), len(ribb))
for o, _ in pre2:
    fl = struct.unpack_from('<I', b, o + 96)[0]
    assert fl & 0x1000 and not fl & 0x80000, hex(fl)
    struct.pack_into('<I', b, o + 96, fl | 0x80000)
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
(out / 'SelPortal.mdx').write_bytes(bytes(b))
for o, nincl in ribb:
    d = o + 4 + nincl
    assert struct.unpack_from('<I', b, d + 32)[0] == 30
    struct.pack_into('<I', b, d + 32, 0)
(out / 'SelPortalQ.mdx').write_bytes(bytes(b))
print('SelPortal.mdx (10 PRE2 ModelSpace), SelPortalQ.mdx (y 6 RIBB sin emisión)')
