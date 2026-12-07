#!/usr/bin/env python3
"""v30k (03/12/2026): tabla de resultados del Rush ('DSP6' PuntTablaRush 512 x 512), igual que PuntTabla de
puntos_v22m.py pero con MUESTRAS en lugar de BOLSAS (columna y casillas) y cristales de Evo en lugar de monedas.
Las cifras de la columna y de las casillas siguen siendo Punt_Soltadas/Perdidas: en el Rush cuentan cristales y
muestras. No genera PuntLado (sigue el de v22m).
Uso (Pillow de plot-env): puntos_v30k.py FRIZQT__.ttf DIR_SALIDA
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FUENTE, OUT = sys.argv[1], Path(sys.argv[2])
sys.path.insert(0, "/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts")
sys.argv = [sys.argv[0], "texturas"]
from grid import blp

OUT.mkdir(exist_ok=True)
K = 4
W, H = 720, 470
TAM_FILA = 0.019
PASO = 1095 * TAM_FILA                   # 20,8 px por fila
FILAS = [98 + PASO * k for k in range(8)]
# v22j: la columna de daño pasa de ~60 a ~110 px (cifras de 6-7 dígitos); el nombre cede ~25 px.
COLS = {'JUGADOR': 34, 'BAJAS': 272, 'ÉLITES': 326, 'DAÑO': 400, 'MUESTRAS': 512, 'CAÍDAS': 572, 'PUNTOS': 640}
CAJA_Y = (282, 452)
CASILLAS = [(20, 185), (194, 359), (367, 532), (540, 700)]
GRIS = (165, 170, 185)
BLANCO = (240, 238, 232)


def lienzo(w, h):
    img = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * K - 1, h * K - 1], radius=6 * K, fill=(6, 6, 12, 228))
    d.rounded_rectangle([K, K, w * K - 1 - K, h * K - 1 - K], radius=6 * K, outline=(70, 70, 90, 255), width=K)
    return img, d


def letras(d, texto, tam, xy, anchor, color=GRIS, esp=0.):
    f = ImageFont.truetype(FUENTE, round(tam * K))
    if not esp:
        d.text((xy[0] * K, xy[1] * K), texto, font=f, fill=color + (255,), anchor=anchor)
        return
    ancho = sum(f.getlength(c) for c in texto) + esp * K * (len(texto) - 1)
    x = xy[0] * K - (ancho / 2 if anchor[0] == 'm' else 0)
    for c in texto:
        d.text((x, xy[1] * K), c, font=f, fill=color + (255,), anchor='l' + anchor[1])
        x += f.getlength(c) + esp * K


def titulo(img, w, texto, y, tam):
    f = ImageFont.truetype(FUENTE, tam * K)
    sombra = Image.new('L', img.size, 0)
    ImageDraw.Draw(sombra).text((w / 2 * K + 2 * K, y * K + 2 * K), texto, font=f, fill=200, anchor='mm')
    img.paste(Image.new('RGBA', img.size, (0, 0, 0, 255)), (0, 0), sombra.filter(ImageFilter.GaussianBlur(2 * K)))
    d = ImageDraw.Draw(img)
    d.text((w / 2 * K, y * K), texto, font=f, fill=BLANCO + (255,), anchor='mm')
    return d


# --- tabla ---
img, d = lienzo(W, H)
d = titulo(img, W, 'PUNTUACIÓN DE LA RONDA', 36, 30)
for nombre, x in COLS.items():
    letras(d, nombre, 11, (x, 76), 'lm' if nombre == 'JUGADOR' else 'mm', esp=0. if nombre == 'MUESTRAS' else 1.)
for k, cy in enumerate(FILAS):
    c = (30, 28, 42, 245) if k % 2 == 0 else (20, 19, 30, 245)
    d.rectangle([20 * K, (cy - PASO / 2) * K, (W - 20) * K, (cy + PASO / 2) * K], fill=c)
d.line([(20 * K, 270 * K), ((W - 20) * K, 270 * K)], fill=(70, 70, 90, 255), width=K)
for x0, x1 in CASILLAS:
    d.rectangle([x0 * K, CAJA_Y[0] * K, x1 * K, CAJA_Y[1] * K], fill=(26, 24, 36, 235), outline=(52, 50, 66, 255),
                width=K)
ETIQ = [('MUESTRAS', 'RECOGIDAS'), ('MUESTRAS', 'PERDIDAS'), ('CAÍDAS', 'DEL EQUIPO'), ('NOTA', 'DE LA RONDA')]
for (x0, x1), (a, b) in zip(CASILLAS, ETIQ):
    cx = (x0 + x1) / 2
    letras(d, a, 11, (cx, 300), 'mm', esp=1.5)
    letras(d, b, 11, (cx, 315), 'mm', esp=1.5)


def monedas(cx, cy, oro):
    c1, c2, c3 = ((255, 205, 70), (190, 130, 20), (255, 240, 170)) if oro else ((150, 152, 160), (90, 92, 100),
                                                                             (205, 207, 215))
    for dx, base, n in [(-14, 10, 4), (0, 6, 6), (14, 12, 3)]:
        for i in range(n):
            y = cy + base - i * 5
            d.ellipse([(cx + dx - 11) * K, (y - 4) * K, (cx + dx + 11) * K, (y + 4) * K], fill=c2 + (255,))
            d.ellipse([(cx + dx - 11) * K, (y - 6) * K, (cx + dx + 11) * K, (y + 2) * K], fill=c1 + (255,),
                      outline=c2 + (255,), width=K)
        y = cy + base - (n - 1) * 5
        d.ellipse([(cx + dx - 6) * K, (y - 4) * K, (cx + dx + 2) * K, (y - 1) * K], fill=c3 + (200,))


def cristales(cx, cy, vivo):
    # Tres cristales de Evo (azul) o apagados (gris) para las perdidas.
    c1, c2, c3 = ((120, 190, 255), (40, 90, 170), (215, 240, 255)) if vivo else ((150, 152, 160), (90, 92, 100),
                                                                            (205, 207, 215))
    for dx, alto, ancho in [(-20, 40, 13), (0, 58, 17), (20, 36, 12)]:
        top, base = cy + 22 - alto, cy + 22
        mid = top + alto * 0.62
        pts = [(cx + dx, top), (cx + dx + ancho, mid), (cx + dx, base), (cx + dx - ancho, mid)]
        d.polygon([(x * K, y * K) for x, y in pts], fill=c1 + (255,), outline=c2 + (255,), width=2 * K)
        d.polygon([((cx + dx) * K, top * K), ((cx + dx) * K, base * K), ((cx + dx - ancho) * K, mid * K)],
                  fill=c2 + (150,))
        d.line([((cx + dx + 2) * K, (top + 6) * K), ((cx + dx + ancho * 0.5) * K, (mid - 2) * K)], fill=c3 + (220,),
               width=2 * K)


cristales(103, 360, True)
cristales(277, 360, False)
lx = 449
d.rounded_rectangle([(lx - 40) * K, 424 * K, (lx + 40) * K, 438 * K], radius=2 * K, fill=(95, 98, 108, 255))
d.rounded_rectangle([(lx - 32) * K, 354 * K, (lx + 32) * K, 428 * K], radius=4 * K, fill=(150, 154, 164, 255),
                    outline=(80, 82, 92, 255), width=2 * K)
d.pieslice([(lx - 32) * K, 334 * K, (lx + 32) * K, 382 * K], 180, 360, fill=(150, 154, 164, 255))
d.arc([(lx - 32) * K, 334 * K, (lx + 32) * K, 382 * K], 180, 360, fill=(80, 82, 92, 255), width=2 * K)
d.rounded_rectangle([(lx - 22) * K, 374 * K, (lx + 22) * K, 414 * K], radius=3 * K, fill=(110, 114, 124, 255))
img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT / 'PuntTablaRush.png')
blp(Image.open(OUT / 'PuntTablaRush.png'), OUT / 'PuntTablaRush.blp')
print('PuntTablaRush 512 x 512')
