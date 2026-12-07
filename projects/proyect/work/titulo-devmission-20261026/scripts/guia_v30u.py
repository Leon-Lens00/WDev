#!/usr/bin/env python3
"""v30u (04/12/2026): texturas y objetos de la guía del modo viaje.
- guia-v30u/png/Guia<p>_<k>.png (512x256, de guia-v30u/flujo.py) -> guia-v30u/blp/Guia<p>_<k>.blp (BLP1 JPEG, calidad 88).
- w3b: 'DU<p><k>' copias de 'DC00' con btxf war3mapImported\\Guia<p>_<k>.blp.
Uso: guia_v30u.py IN_W3B OUT_W3B
"""
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from blp_jpeg import blp_jpeg

R = Path(__file__).resolve().parent.parent / 'guia-v30u'
(R / 'blp').mkdir(exist_ok=True)
w3b_in, w3b_out = sys.argv[1:3]
src = Path(w3b_in).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
usados = {r[1] for r in tab[1]}
plantilla = next(r for r in tab[1] if r[1] == b'DC00')
n = 0
for p in range(1, 8):
    for k in range(4):
        im = Image.open(R / 'png' / f'Guia{p}_{k}.png')
        assert im.size == (512, 256), im.size
        (R / 'blp' / f'Guia{p}_{k}.blp').write_bytes(blp_jpeg(im, 88))
        nuevo = f'DU{p}{k}'.encode()
        assert nuevo not in usados, nuevo
        mods = []
        for mid, ty, v, _ in plantilla[2]:
            if mid == b'btxf':
                v = f'war3mapImported\\Guia{p}_{k}.blp'.encode()
            elif mid == b'bnam':
                v = f'Guia {p}_{k}'.encode()
            mods.append((mid, ty, v, nuevo))
        tab[1].append((b'ATtc', nuevo, mods))
        n += 1
B = encode(ver, tab)
assert encode(*parse(B)) == B
Path(w3b_out).write_bytes(B)
print('w3b:', n, 'piezas de guía')
