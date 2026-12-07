#!/usr/bin/env python3
"""v30e (03/12/2026): cuadro de charla con el diseño del panel del diálogo inicial ('DCH0', CharlaCaja.blp).
Leon: "el cuadro no debe ser la imagen, esa solo fue referencial, ponle un mejor cuadro que cubra bien, podrias tomar
el mismo cuadro del dialogo inicial, recortalo moverlo para que salga con su disenio en ese apartado".
De UI\\Dialogue\\FrameOpenBlue.blp (1024 × 512, sacado del mapa; su alfa viene a 0 y el modelo lo recorta): el bloque
azul del retrato (x 40..300, y 35..262) a la izquierda y el panel de rejilla (x 40..985, y 258..478) acortado a la
derecha (puntas enteras, el centro estrechado). Lienzo 1080 × 340 = 540 × 170 px de pantalla (×0,5): el bloque encima y el panel
empezando debajo de él; lo negro que toca el borde queda transparente, el hueco del retrato sigue negro y opaco. El
script imprime las medidas del hueco y del panel en px de pantalla.
Uso (Pillow de plot-env): charla_v30e.py FrameOpenBlue.blp DIR_SALIDA
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw
FR, OUT = Image.open(sys.argv[1]).convert('RGB'), Path(sys.argv[2])
sys.path.insert(0, "/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts")
sys.argv = [sys.argv[0], "texturas"]
from grid import blp
OUT.mkdir(exist_ok=True)
W, H = 1080, 340
from collections import deque


def alfa(im):
    """Negro casi puro conectado con el borde -> transparente."""
    im = im.convert('RGBA'); w, h = im.size; px = im.load(); vis = set()
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:
        x, y = q.popleft()
        if not (0 <= x < w and 0 <= y < h) or (x, y) in vis:
            continue
        vis.add((x, y))
        r, gg, b, _ = px[x, y]
        if r + gg + b > 24:
            continue
        px[x, y] = (0, 0, 0, 0)
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return im


# bloque del retrato: 260 × 227 -> alto 300, arriba a la izquierda (y 10)
blq = FR.crop((40, 35, 300, 262))
f = 300 / 227
blq = alfa(blq.resize((round(260 * f), 300), Image.Resampling.LANCZOS))
# panel: 945 × 220 -> alto 270 (y 64..334); puntas de 160 y centro estrechado; empieza bajo el bloque (x 250)
pan = FR.crop((40, 258, 985, 478))
g = 270 / 220
izq = pan.crop((0, 0, 160, 220)).resize((round(160 * g), 270), Image.Resampling.LANCZOS)
der = pan.crop((785, 0, 945, 220)).resize((round(160 * g), 270), Image.Resampling.LANCZOS)
x0, x1, y0 = 250, W, 64
mid_w = (x1 - x0) - izq.width - der.width
mid = pan.crop((160, 0, 785, 220)).resize((mid_w, 270), Image.Resampling.LANCZOS)
pn = Image.new('RGB', (x1 - x0, 270))
pn.paste(izq, (0, 0)); pn.paste(mid, (izq.width, 0)); pn.paste(der, (pn.width - der.width, 0))
rgba = Image.new('RGBA', (W, H), (0, 0, 0, 0))
rgba.alpha_composite(alfa(pn), (x0, y0))
rgba.alpha_composite(blq, (0, 10))
# medidas (en px de pantalla, la mitad del lienzo)
hx0, hy0 = (62 - 40) * f / 2, ((68 - 35) * f + 10) / 2
hx1, hy1 = (244 - 40) * f / 2, ((250 - 35) * f + 10) / 2
print('hueco', round(hx0), round(hy0), round(hx1), round(hy1), 'bloque hasta x', round(blq.width / 2),
      'panel y', y0 / 2, (y0 + 270) / 2)
rgba.save(OUT / 'CharlaVista.png')
rgba.resize((512, 128), Image.Resampling.LANCZOS).save(OUT / 'CharlaCaja.png')
blp(Image.open(OUT / 'CharlaCaja.png'), OUT / 'CharlaCaja.blp')
(OUT / 'etiquetas.json').write_text(json.dumps({'etiquetas': [{'id': 'DCH0', 'nombre': 'CharlaCaja'}]}, indent=1))
print('CharlaCaja 512 × 128 desde FrameOpenBlue')
