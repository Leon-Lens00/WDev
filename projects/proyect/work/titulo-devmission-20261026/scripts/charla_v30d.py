#!/usr/bin/env python3
"""v30d (03/12/2026): textura del cuadro de charla tras los jefes ('DCH0', war3mapImported\\CharlaCaja.blp).
Leon: "sale un cuadro blanco con uno negro ... el cuadro negro ira el portrait y arriba ira el nombre del personaje".
Cuadro de 540 × 170 px de pantalla (dibujado a 1080 × 340 y llevado a 512 × 128; el quad lo estira a su medida):
fondo blanco con borde gris, franja del nombre arriba, hueco negro del retrato a la izquierda (x 18..148, y 34..158).
Uso (Pillow de plot-env): charla_v30d.py DIR_SALIDA
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw
OUT = Path(sys.argv[1])
sys.path.insert(0, "/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts")
sys.argv = [sys.argv[0], "texturas"]
from grid import blp
OUT.mkdir(exist_ok=True)
K = 2
W, H = 540, 170
img = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle([0, 0, W * K - 1, H * K - 1], radius=8 * K, fill=(246, 246, 242, 250), outline=(120, 120, 130, 255), width=2 * K)
d.rounded_rectangle([3 * K, 3 * K, W * K - 1 - 3 * K, H * K - 1 - 3 * K], radius=6 * K, outline=(205, 205, 210, 255), width=K)
# hueco del retrato
d.rectangle([18 * K, 34 * K, 148 * K, 158 * K], fill=(0, 0, 0, 255), outline=(60, 60, 70, 255), width=2 * K)
# línea bajo el nombre, a la derecha del retrato
d.line([160 * K, 34 * K, (W - 18) * K, 34 * K], fill=(200, 200, 205, 255), width=K)
img.resize((512, 128), Image.Resampling.LANCZOS).save(OUT / 'CharlaCaja.png')
blp(Image.open(OUT / 'CharlaCaja.png'), OUT / 'CharlaCaja.blp')
(OUT / 'etiquetas.json').write_text(json.dumps({'etiquetas': [{'id': 'DCH0', 'nombre': 'CharlaCaja'}]}, indent=1))
print('CharlaCaja 512 × 128')
