#!/usr/bin/env python3
"""v33z (07/12/2026): texturas del menú de escenarios como destructibles de piel (copias de 'DT33', sólo cambia la
textura y el nombre), para UserInterface_ApplySkin en las piezas 'uidb'/'uidg':
'XM0<e>' MenHex<e>.blp y 'XM1<e>' MenHexG<e>.blp (e en hexadecimal: 0-7, 9, A, B, C), 'XMbr' MenHexBrillo.blp.
Imports nuevos en war3map.imp: esas 25 texturas y las placas MenHitF0..6.mdx y MenHitC.mdx.
Falla si un id o ruta ya existe. Uso: objetos_v33z.py IN_W3B OUT_W3B IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

ESC = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12]
DIG = '0123456789ABC'
NUEVAS = []
for e in ESC:
    NUEVAS.append((('XM0' + DIG[e]).encode(), 'war3mapImported\\MenHex%d.blp' % e, 'MenHex%d' % e))
    NUEVAS.append((('XM1' + DIG[e]).encode(), 'war3mapImported\\MenHexG%d.blp' % e, 'MenHexG%d' % e))
NUEVAS.append((b'XMbr', 'war3mapImported\\MenHexBrillo.blp', 'MenHexBrillo'))
IMPORTS = [t for _, t, _ in NUEVAS] + ['war3mapImported\\MenHitF%d.mdx' % i for i in range(7)] + \
          ['war3mapImported\\MenHitC.mdx']

src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'DT33')
assert sum(mid == b'btxf' for mid, _, _, _ in mods) == 1 and sum(mid == b'bnam' for mid, _, _, _ in mods) == 1
for rid, tex, nom in NUEVAS:
    assert not any(new == rid for t in tables for _, new, _ in t), rid
    tables[1].append((base, rid, [(mid, ty, tex.encode() if mid == b'btxf' else nom.encode() if mid == b'bnam' else v,
                                   end) for mid, ty, v, end in mods]))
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
print('%d destructibles, imports %d' % (len(NUEVAS), n + len(IMPORTS)))
