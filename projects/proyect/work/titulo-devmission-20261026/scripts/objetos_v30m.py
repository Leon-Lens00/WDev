#!/usr/bin/env python3
"""v30m (04/12/2026): iconos de las cartas Evo de conducta (DMF0-DMF7) y de las mejoras del héroe (DMF8 StatUp, DMF9 Skillz), con texturas del propio juego (sin
imports), como los de misiones y maldiciones de v30i (copia de 'DC00' con otra textura).
Uso: objetos_v30m.py IN_W3B OUT_W3B
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

w3b_in, w3b_out = sys.argv[1:3]
# v30m: conducta 18-25 (las 26-40 usan los iconos de las mutaciones antiguas 'DY..') y las 4 mejoras del héroe.
ICONOS = [('DMF0', 'GoblinLandMine'), ('DMF1', 'TimberWolf'), ('DMF2', 'Heal'), ('DMF3', 'Grunt'),
          ('DMF4', 'Avatar'), ('DMF5', 'DivineIntervention'), ('DMF6', 'Huntress'), ('DMF7', 'Pillage'),
          ('DMF8', 'StatUp'), ('DMF9', 'Skillz')]
src = Path(w3b_in).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
usados = {r[1] for r in tab[1]}
plantilla = next(r for r in tab[1] if r[1] == b'DC00')
for rid, btn in ICONOS:
    nuevo = rid.encode()
    assert nuevo not in usados, rid
    mods = []
    for mid, ty, v, _ in plantilla[2]:
        if mid == b'btxf':
            v = f'ReplaceableTextures\\CommandButtons\\BTN{btn}.blp'.encode()
        elif mid == b'bnam':
            v = f'Evo {btn}'.encode()
        mods.append((mid, ty, v, nuevo))
    tab[1].append((b'ATtc', nuevo, mods))
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3b_out).write_bytes(B)
print('w3b:', len(ICONOS), 'iconos v30m')
