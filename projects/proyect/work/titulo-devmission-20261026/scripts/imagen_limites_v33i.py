#!/usr/bin/env python3
"""v33i (07/12/2026): imagen del mapa con los límites en rojo y la posición del terreno.
Uso: imagen_limites_v33i.py W3E WPM J SALIDA.png
- Gris: relieve (altura + capa de cliff); verde oscuro: caminable; azul: agua.
- Rojo grueso: borde del mundo (malla). Rojo fino discontinuo: zona donde la interfaz tocaría el límite
  (1647 al sur, 374 a los lados). Naranja: área jugable del script. Amarillo: hueco que ocupaba el mapa antes de subir.
- Números: centro de cada escenario (Esc_CX/CY).
"""
import re, struct, sys
from PIL import Image, ImageDraw, ImageFont
W3E, WPM, J, OUT = sys.argv[1:5]
b = open(W3E, 'rb').read()
n = struct.unpack_from('<I', b, 13)[0]; p = 17 + 4 * n; c = struct.unpack_from('<I', b, p)[0]; q = p + 4 + 4 * c
W, H = struct.unpack_from('<II', b, q); OX, OY = struct.unpack_from('<ff', b, q + 8); v = q + 16
w = open(WPM, 'rb').read(); PW, PH = struct.unpack_from('<II', w, 8); g = w[16:]
S = 3  # píxeles por casilla de 128
img = Image.new('RGB', ((W - 1) * S, (H - 1) * S))
px = img.load()
for j in range(H - 1):
    for i in range(W - 1):
        k = v + 7 * (j * W + i)
        h = struct.unpack_from('<h', b, k)[0]; wf = struct.unpack_from('<h', b, k + 2)[0]
        capa = b[k + 6] & 0x0F
        alt = (h - 8192) / 4 + (capa - 2) * 128
        lv = max(0, min(255, int(110 + alt / 6)))
        agua = (wf & 0x4000 if False else (b[k + 3] & 0x40) and ((wf & 0x3FFF) - 8192) / 4 + 0 > (h - 8192) / 4)
        cam = sum(1 for a in range(4) for d in range(4) if not g[(j * 4 + d) * PW + i * 4 + a] & 2)
        if agua:
            col = (40, 70, 140)
        elif cam >= 8:
            col = (int(lv * .55), int(lv * .85), int(lv * .5))
        else:
            col = (lv // 3, lv // 3, lv // 3)
        for a in range(S):
            for d in range(S):
                px[i * S + a, (H - 2 - j) * S + d] = col
dr = ImageDraw.Draw(img)
def P(x, y):
    return ((x - OX) / 128 * S, (H - 1) * S - (y - OY) / 128 * S)
def rect(x0, y0, x1, y1, col, wd, disc=False):
    a, bb = P(x0, y1), P(x1, y0)
    if not disc:
        dr.rectangle([a, bb], outline=col, width=wd); return
    for (u0, u1) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        (ax, ay), (bx, by) = P(*u0), P(*u1); L = max(abs(bx - ax), abs(by - ay)); t = 0
        while t < L:
            e = min(t + 10, L)
            dr.line([(ax + (bx - ax) * t / L, ay + (by - ay) * t / L), (ax + (bx - ax) * e / L, ay + (by - ay) * e / L)], fill=col, width=wd)
            t += 18
mx0, my0, mx1, my1 = OX, OY, OX + (W - 1) * 128, OY + (H - 1) * 128
s = open(J, encoding='latin-1').read()
m = re.search(r'set bj_mapInitialPlayableArea = Rect\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)', s)
pa = [float(x) for x in m.groups()]
rect(mx0 + 64 + 374, my0 + 64 + 1647, mx1 - 64 - 374, my1 - 64, (255, 60, 60), 2, True)
rect(-27648, -31744, 29696, 25600, (240, 210, 40), 2, True)
rect(*pa, (255, 150, 0), 3)
rect(mx0, my0, mx1, my1, (230, 0, 0), 4)
cx = dict(re.findall(r'set Esc_CX\[(\d+)\]\s*=\s*(-?[\d.]+)', s)); cy = dict(re.findall(r'set Esc_CY\[(\d+)\]\s*=\s*(-?[\d.]+)', s))
try:
    f = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', 22); f2 = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', 15)
except OSError:
    f = f2 = ImageFont.load_default()
for e in sorted(cx, key=int):
    if e in cy:
        x, y = P(float(cx[e]), float(cy[e]))
        dr.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255), outline=(0, 0, 0))
        dr.text((x, y), e, fill=(0, 0, 0), font=f2, anchor='mm')
ley = ['Rojo grueso: borde del mundo  X %d..%d  Y %d..%d' % (mx0, mx1, my0, my1),
       'Rojo discontinuo: hasta aquí lo caminable sin que la interfaz toque el límite',
       'Naranja: área jugable  X %d..%d  Y %d..%d' % (pa[0], pa[2], pa[1], pa[3]),
       'Amarillo discontinuo: dónde estaba el mapa antes de subirlo 2048',
       'Verde: caminable · gris: sin paso · números: escenarios']
caja = Image.new('RGB', (img.width, 30 * len(ley) + 20), (20, 20, 20)); dc = ImageDraw.Draw(caja)
for k, t in enumerate(ley):
    dc.text((14, 10 + 30 * k), t, fill=(240, 240, 240), font=f)
fin = Image.new('RGB', (img.width, img.height + caja.height)); fin.paste(img, (0, 0)); fin.paste(caja, (0, img.height))
fin.save(OUT)
print(OUT, fin.size)
