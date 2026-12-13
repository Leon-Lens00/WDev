#!/usr/bin/env python3
"""v34j (08/12/2026): unidades 'usP1', 'usP2', 'usP3', copias de 'usP0' (SelPantalla) con el panel partido para
deslizarlo: SelPantI (cuadro del retrato), SelPantA (barra de personajes) y SelPantR (reloj y logo); destructibles de
piel 'XMbl' (MenHexBlanco.blp) y 'XMva' (MenHexVacio.blp), copias de 'DT33' como las de v33z; y el sonido de cada
aparición del menú (MenAparece.wav, del vídeo de Leon). Añade sus 8 imports a war3map.imp. Falla si un id o ruta ya
existe. Uso: objetos_v34j.py IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

UNID = [(b'usP1', 'war3mapImported\\SelPantI.mdx'), (b'usP2', 'war3mapImported\\SelPantA.mdx'),
        (b'usP3', 'war3mapImported\\SelPantR.mdx')]
PIEL = [(b'XMbl', 'war3mapImported\\MenHexBlanco.blp', 'MenHexBlanco'),
        (b'XMva', 'war3mapImported\\MenHexVacio.blp', 'MenHexVacio')]
IMPORTS = [r for _, r in UNID] + [t for _, t, _ in PIEL] + ['war3mapImported\\MenAparece.wav']


def nuevo(tables, rid):
    assert not any(new == rid for t in tables for _, new, _ in t), rid


src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'usP0')
assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
for rid, mdl in UNID:
    nuevo(tables, rid)
    tables[1].append((base, rid, [(mid, ty, mdl.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(sys.argv[2]).write_bytes(encode(version, tables))

src = Path(sys.argv[3]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'DT33')
assert sum(mid == b'btxf' for mid, _, _, _ in mods) == 1 and sum(mid == b'bnam' for mid, _, _, _ in mods) == 1
for rid, tex, nom in PIEL:
    nuevo(tables, rid)
    tables[1].append((base, rid, [(mid, ty, tex.encode() if mid == b'btxf' else nom.encode() if mid == b'bnam' else v,
                                   end) for mid, ty, v, end in mods]))
Path(sys.argv[4]).write_bytes(encode(version, tables))

imp = Path(sys.argv[5]).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8').lower())
    i = j + 1
assert i == len(imp)
assert 'war3mapimported\\selnebula.mdx' in names
extra = b''
for ruta in IMPORTS:
    assert ruta.lower() not in names, ruta
    extra += bytes([13]) + ruta.encode() + b'\0'
Path(sys.argv[6]).write_bytes(struct.pack('<II', iv, n + len(IMPORTS)) + imp[8:] + extra)
print('usP1-3, XMbl XMva, imports', n + len(IMPORTS))
