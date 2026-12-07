#!/usr/bin/env python3
"""v30y (04/12/2026): texturas de la guía en 9 piezas por página (Leon: corte en el centro y filas montadas).
En el juego cada pieza enseña ~1 % de más por cada lado repitiendo su propia textura; en piezas de 780 px son ~8 px de
basura en las uniones. Ahora:
- k 0-3: los 4 cuartos (512x256) con el borde de la unión oscurecido (8 columnas, 8 filas): lo que repiten hacia
  fuera es fondo.
- k 4-5: tiras horizontales 512x64 (y 224-288) que tapan la unión de las filas (8 columnas oscuras en su extremo
  del centro).
- k 6-7: tiras verticales 64x256 (x 480-544) que tapan la unión de las columnas (8 filas oscuras en su extremo).
- k 8: cruce 64x64 (480-544, 224-288), la pieza más cercana.
Piezas pequeñas: ~1 px de repetición, invisible. Página = guia-v30u/png (los 4 cuartos originales).
w3b: añade 'DU<p>4'..'DU<p>8' (copias de 'DC00') al w3b que ya trae 'DU<p>0'..'DU<p>3'.
Uso: guia_v30y.py IN_W3B OUT_W3B
"""
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from blp_jpeg import blp_jpeg

W = Path(__file__).resolve().parent.parent
O = W / 'guia-v30y' / 'blp'
OSC = (5, 7, 15)
w3b_in, w3b_out = sys.argv[1:3]
src = Path(w3b_in).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
usados = {r[1] for r in tab[1]}
plantilla = next(r for r in tab[1] if r[1] == b'DC00')


def oscuro(im, cols=(), rows=()):
    px = im.load()
    for x in cols:
        for y in range(im.size[1]):
            px[x, y] = OSC
    for y in rows:
        for x in range(im.size[0]):
            px[x, y] = OSC
    return im


n = 0
for p in range(1, 8):
    pag = Image.new('RGB', (1024, 512))
    for k in range(4):
        pag.paste(Image.open(W / 'guia-v30u' / 'png' / f'Guia{p}_{k}.png').convert('RGB'), ((k % 2) * 512, (k // 2) * 256))
    piezas = []
    for k in range(4):
        c, r = k % 2, k // 2
        im = pag.crop((c * 512, r * 256, c * 512 + 512, r * 256 + 256))
        piezas.append(oscuro(im, range(504, 512) if c == 0 else range(0, 8), range(248, 256) if r == 0 else range(0, 8)))
    piezas.append(oscuro(pag.crop((0, 224, 512, 288)), cols=range(504, 512)))
    piezas.append(oscuro(pag.crop((512, 224, 1024, 288)), cols=range(0, 8)))
    piezas.append(oscuro(pag.crop((480, 0, 544, 256)), rows=range(248, 256)))
    piezas.append(oscuro(pag.crop((480, 256, 544, 512)), rows=range(0, 8)))
    piezas.append(pag.crop((480, 224, 544, 288)))
    for k, im in enumerate(piezas):
        (O / f'Guia{p}_{k}.blp').write_bytes(blp_jpeg(im, 88))
        if k < 4:
            continue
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
print('w3b:', n, 'piezas nuevas; 63 texturas')
