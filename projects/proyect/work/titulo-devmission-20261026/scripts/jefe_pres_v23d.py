#!/usr/bin/env python3
"""v23d (23/11/2026): presentación, icono de barra y nombre de los jefes de pattack (v23c).

Leon, tras v23c ("¿Sigo con la presentación del jefe en v23d?"): "Sí, sigue".
Mismo método que v17h-v17k; sólo cambian los modelos y los nombres:
- PresJefe2..10.mdx: el modelo del jefe de cada ronda girado hacia la cámara de juego (jefe_modelos_v17h.girar, giro 35)
  y las medidas en pantalla (limites.json) para JefePres_Medidas, con la fórmula de v17i.
- JefeNombre2..10.blp: el nombre, como recursos_v17k (Friz Quadrata, colores del HUD).
- JefeIcono2..A.mdx: el icono de la barra del jefe; el de la base con la ruta del icono nuevo (objetos_v14g).
Uso (python con numpy y Pillow): jefe_pres_v23d.py DIR_MODELOS DIR_ICONOS_BASE SALIDA_DIR
  DIR_MODELOS: los 9 MDX por su nombre de MODELOS; DIR_ICONOS_BASE: JefeIcono2..A.mdx del mapa v23c.
"""
from pathlib import Path
import json, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, '/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts')
import jefe_modelos_v17h as jm
from grid import blp

# Ronda 2..10: (modelo, nombre, icono).
JEFES = [('Ghoul', 'El Caníbal', 'BTNGhoul'),
         ('ChaosWarlock', 'Warlock', 'BTNChaosWarlock'),
         ('PeruanoTanque', 'Peruano Tanque', 'BTNOneHeadedOgre'),
         ('Necromancer', 'Negromancer', 'BTNNecromancer'),
         ('PeruanaSidosa', 'Peruana Sidosa', 'BTNNagaSummoner'),
         ('SpiderBlack', 'Black Spider', 'BTNSpiderBlack'),
         ('Matias', 'Matias', 'BTNVillagerKid2'),
         ('Maxmaso', 'Maxmaso', 'BTNOneHeadedOgre'),
         ('MountainGiant', 'Peruano de la Montaña', 'BTNMountainGiant')]
LETRA = '23456789A'
GIRO = 35.
F_NOMBRE = '/home/snz/Documentos/ChatGPT/Proyect/work/tienda-mejoras-20261105/FRIZQT__.ttf'
# v17i: proyección de la presentación.
KH, KV = 0.544 / 718.18930543, 0.302 / 387.73819261
D_JEFE = 260.
ALTO, ANCHO, CY = 560., 560., 430.

ent, iconos, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)

# --- modelos y medidas ---
m = jm.matriz(GIRO)
medidas = {}
for k, (mdx, nombre, _) in enumerate(JEFES):
    b, v, roots, capas = jm.girar((ent / f'{mdx}.mdx').read_bytes(), m)
    w = v @ m.T
    sx, sy = w @ jm.R, w @ jm.U
    lim = {'alto': float(sy.max() - sy.min()), 'abajo': float(sy.min()), 'izq': float(sx.min()), 'der': float(sx.max())}
    s = min(ALTO * KV * D_JEFE / lim['alto'], ANCHO * KH * D_JEFE / (lim['der'] - lim['izq']))
    ox = -(lim['izq'] + lim['der']) / 2 * s / (KH * D_JEFE)
    alto_px = lim['alto'] * s / (KV * D_JEFE)
    oy = CY + alto_px / 2 + lim['abajo'] * s / (KV * D_JEFE)
    medidas[k + 2] = {'modelo': mdx, 'escala': round(s, 4), 'ox': round(ox, 1), 'oy': round(oy, 1),
                      **{a: round(x, 1) for a, x in lim.items()}, 'raices': roots, 'capas': capas}
    (out / f'PresJefe{k + 2}.mdx').write_bytes(b)
(out / 'medidas.json').write_text(json.dumps(medidas, indent=1, ensure_ascii=False))

# --- iconos de la barra ---
for k, (_, _, ico) in enumerate(JEFES):
    c = LETRA[k]
    b = (iconos / f'JefeIcono{c}.mdx').read_bytes()
    viejos = re.findall(rb'ReplaceableTextures\\CommandButtons\\BTN[^\0]*\.blp', b)
    assert len(viejos) == 1, (c, viejos)
    i = b.index(viejos[0])
    assert b[i + len(viejos[0]):i + 260] == bytes(260 - len(viejos[0]))
    nuevo = f'ReplaceableTextures\\CommandButtons\\{ico}.blp'.encode()
    (out / f'JefeIcono{c}.mdx').write_bytes(b[:i] + nuevo.ljust(260, b'\0') + b[i + 260:])

# --- nombres (recursos_v17k) ---
K = 4
grad = np.linspace(0, 1, 64 * K)[:, None]
for k, (_, nombre, _) in enumerate(JEFES):
    f = ImageFont.truetype(F_NOMBRE, 50 * K)
    bb = f.getbbox(nombre)
    W = max(512 * K, bb[2] - bb[0] + 42 * K)
    tx, ty = 16 * K - bb[0], (64 * K - (f.getbbox('Mg')[3] - f.getbbox('Mg')[1])) // 2 - f.getbbox('Mg')[1]
    im = Image.new('RGBA', (W, 64 * K), (0, 0, 0, 0))
    halo = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).text((tx, ty), nombre, font=f, fill=(40, 140, 255, 230), stroke_width=6 * K,
                              stroke_fill=(40, 140, 255, 230))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(4 * K)))
    borde = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(borde).text((tx, ty), nombre, font=f, fill=(8, 24, 64, 255), stroke_width=int(2.5 * K),
                               stroke_fill=(8, 24, 64, 255))
    im.alpha_composite(borde)
    mascara = Image.new('L', im.size, 0)
    ImageDraw.Draw(mascara).text((tx, ty), nombre, font=f, fill=255, stroke_width=int(1.0 * K), stroke_fill=255)
    color = (np.array((255, 255, 255)) * (1 - grad[..., None]) + np.array((199, 247, 255)) * grad[..., None])
    relleno = np.zeros((64 * K, W, 4), 'uint8')
    relleno[..., :3] = np.broadcast_to(color, (64 * K, W, 3)).round().astype('uint8')
    relleno[..., 3] = np.asarray(mascara)
    im.alpha_composite(Image.fromarray(relleno, 'RGBA'))
    im = im.resize((512, 64), Image.LANCZOS)
    im.save(out / f'JefeNombre{k + 2}.png')
    blp(im, out / f'JefeNombre{k + 2}.blp')
print(json.dumps({r: (d['modelo'], d['escala'], d['ox'], d['oy']) for r, d in medidas.items()}, ensure_ascii=False))
