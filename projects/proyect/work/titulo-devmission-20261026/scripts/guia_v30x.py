#!/usr/bin/env python3
"""v30x (04/12/2026): texturas de la guía sin la línea oscura en las uniones.
El juego repite la textura en los bordes: el borde de cada pieza que da a otra pieza se mezclaba con el borde opuesto
(el marco oscuro de la página) y salía una línea. Se copia la fila/columna de la unión en el borde opuesto.
guia-v30u/png/Guia<p>_<k>.png -> guia-v30x/blp/Guia<p>_<k>.blp (BLP1 JPEG, calidad 88). k: 0 arriba izq., 1 arriba
der., 2 abajo izq., 3 abajo der.
Uso: guia_v30x.py
"""
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg

W = Path(__file__).resolve().parent.parent
for p in range(1, 8):
    for k in range(4):
        im = Image.open(W / 'guia-v30u' / 'png' / f'Guia{p}_{k}.png').convert('RGB')
        assert im.size == (512, 256), im.size
        px = im.load()
        col, row = k % 2, k // 2
        for y in range(256):
            if col == 0:
                px[0, y] = px[511, y]
            else:
                px[511, y] = px[0, y]
        for x in range(512):
            if row == 0:
                px[x, 0] = px[x, 255]
            else:
                px[x, 255] = px[x, 0]
        (W / 'guia-v30x' / 'blp' / f'Guia{p}_{k}.blp').write_bytes(blp_jpeg(im, 88))
print('28 texturas')
