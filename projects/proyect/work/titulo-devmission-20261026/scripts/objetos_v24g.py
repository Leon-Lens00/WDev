#!/usr/bin/env python3
"""v24g (25/11/2026): w3b 'DY00'.. (iconos_mut_v24g.py), una pieza ATtc por mutación copiada de 'DC00' con el BTN
nativo acorde a la mejora. El resto del w3b, igual.
Uso: objetos_v24g.py DIR_ENTRADA DIR_SALIDA (war3map.w3b)
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from iconos_mut_v24g import ICONOS, rid

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(exist_ok=True)
b = (src / 'war3map.w3b').read_bytes()
version, tablas = parse(b)
assert encode(version, tablas) == b
usados = {new for _, new, _ in tablas[0] + tablas[1]}
plantilla = next(r for r in tablas[1] if r[1] == b'DC00')
assert plantilla[0] == b'ATtc'
for i, (x, nom) in enumerate(ICONOS):
    new = rid(i).encode()
    assert new not in usados, new
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = b'ReplaceableTextures\\CommandButtons\\BTN%s.blp' % nom.encode()
        elif mid == b'bnam':
            v = b'Mutacion %d %s' % (x, nom.encode())
        mods.append((mid, ty, v, new))
    assert any(m[0] == b'btxf' for m in mods)
    tablas[1].append((b'ATtc', new, mods))
(dst / 'war3map.w3b').write_bytes(encode(version, tablas))
print('w3b: %s-%s' % (rid(0), rid(len(ICONOS) - 1)))
