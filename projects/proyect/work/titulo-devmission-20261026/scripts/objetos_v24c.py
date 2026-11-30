#!/usr/bin/env python3
"""v24c (25/11/2026): iconos provisionales de los escenarios en war3map.w3b (texturas del juego, sin importar nada).

La pantalla de escenario pone cada icono con UserInterface.ApplySkin (Title_Skin), que lee el btxf de un destructable
'ATtc' como D000 (ver w3b_titulo.py). Iconos BTN comprobados en las MPQ de 1.27b (war3.mpq / War3x.mpq).
Uso: objetos_v24c.py IN_W3B OUT_W3B
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

ICONOS = [('DX00', 'EscSwamped', 'ReplaceableTextures\\CommandButtons\\BTNTempleOfTides.blp'),
          ('DX01', 'EscCiudad', 'ReplaceableTextures\\CommandButtons\\BTNTownHall.blp'),
          ('DX02', 'EscGoldPort', 'ReplaceableTextures\\CommandButtons\\BTNHumanShipyard.blp')]

src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
usados = {new for _, new, _ in tables[0] + tables[1]}
plantilla = next(r for r in tables[1] if r[1] == b'D000')
for rid, nombre, tex in ICONOS:
    new = rid.encode()
    assert new not in usados, rid
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = tex.encode()
        elif mid == b'bnam':
            v = nombre.encode()
        mods.append((mid, ty, v, new))
    tables[1].append((b'ATtc', new, mods))
out = encode(version, tables)
assert encode(*parse(out)) == out
Path(sys.argv[2]).write_bytes(out)
print('w3b:', ', '.join(r for r, _, _ in ICONOS), '; propios', len(tables[1]))
