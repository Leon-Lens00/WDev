#!/usr/bin/env python3
"""v26g: vista del mapa de puntos del Caribe (wpm de v26f + puntos). Gris con paso, negro sin paso; rojo oleada,
amarillo tienda (raya hacia donde mira), cian munición, blanco el inicio.
Uso (Pillow de plot-env): vista_puntos_caribe_v26g.py WPM PUNTOS.json SALIDA.png  (PUNTOS como puntos-v26f.json)
"""
import json, math, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw
OX, OY = -15360., -31744.
X0, Y0, X1, Y1 = -13056., -29440., -2304., -10496.
b = Path(sys.argv[1]).read_bytes(); W, H = struct.unpack_from('<ii', b, 8); g = b[16:]
d = json.loads(Path(sys.argv[2]).read_text())
cx0, cy0, cx1, cy1 = int((X0 - OX) // 32), int((Y0 - OY) // 32), int((X1 - OX) // 32), int((Y1 - OY) // 32)
im = Image.new('RGB', (cx1 - cx0, cy1 - cy0)); px = im.load()
for y in range(cy0, cy1):
    for x in range(cx0, cx1):
        px[x - cx0, cy1 - 1 - y] = (20, 20, 20) if g[y * W + x] & 2 else (95, 95, 95)
K = 2
im = im.resize((im.width * K, im.height * K), Image.NEAREST); dr = ImageDraw.Draw(im)
P = lambda x, y: (((x - OX) / 32 - cx0) * K, (cy1 - (y - OY) / 32) * K)
def o(x, y, r, c):
    a, b2 = P(x, y); dr.ellipse([a - r, b2 - r, a + r, b2 + r], outline=c, width=3)
for x, y in d['wave']: o(x, y, 9, (230, 60, 60))
for x, y, f in d['shop']:
    o(x, y, 12, (240, 200, 40)); a, b2 = P(x, y)
    dr.line([a, b2, a + 30 * math.cos(math.radians(f)), b2 - 30 * math.sin(math.radians(f))], fill=(240, 200, 40), width=3)
for x, y in d['ammo']: o(x, y, 7, (60, 220, 230))
o(*d['center'], 16, (255, 255, 255))
im.save(sys.argv[3]); print(im.size)
