#!/usr/bin/env python3
"""v24i (25/11/2026): lo mismo que jefe_pres_v23j.py para las 5 élites del tipo 0 que salen como jefe (objetos_v24i.py). v23j:
método de jefe_pres_v23e (Leon: "Debe estar junto a presentación de jefe, iconos en barra de vida y demás").

- PresRaza{r}{k}.mdx: el modelo del jefe girado hacia la cámara (jefe_modelos_v17h.girar, giro 35) y sus medidas en
  pantalla (medidas.json, para JefePres_Medidas) con el encuadre de lo visible (mdx_v23e.geosets_medibles).
- JefeIconoRaza{r}{k}.mdx y HealthJefeRaza{r}{k}.mdx: JefeIcono2/HealthJefe2 con la ruta del icono del juego.
- JefeNombreRaza{r}{k}.blp: el nombre en español, como recursos_v17k.
Uso (python con numpy y Pillow): jefe_pres_v23j.py RAZAS_JSON DIR_MODELOS DIR_SIN_BRILLO DIR_ICONOS_BASE SALIDA_DIR
"""
from pathlib import Path
import json, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, '/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts')
import jefe_modelos_v17h as jm
import mdx_v23e as mx
from grid import blp

GIRO = 35.
F_NOMBRE = '/home/snz/Documentos/ChatGPT/Proyect/work/tienda-mejoras-20261105/FRIZQT__.ttf'
KH, KV = 0.544 / 718.18930543, 0.302 / 387.73819261
D_JEFE = 260.
ALTO, ANCHO, CY = 560., 560., 430.
SIN_BRILLO = {'HeroBloodElf', 'Kael', 'SylvanusWindrunner'}

datos = json.loads(Path(sys.argv[1]).read_text())
mod, limpio, iconos, out = (Path(a) for a in sys.argv[2:6])
out.mkdir(parents=True, exist_ok=True)
jefes = datos['jefes']
assert len(jefes) == 5 and all(j["k"] == 0 for j in jefes)

m = jm.matriz(GIRO)
medidas = {}
for j in jefes:
    r, k, mdx = j['raza'], j['k'], j['modelo']
    src = ((limpio if mdx in SIN_BRILLO else mod) / f'{mdx}.mdx').read_bytes()
    b, _, roots, capas = jm.girar(src, m)
    gs = mx.geosets(src)
    v = np.array([p for g in mx.geosets_medibles(src) for p in gs[g][1]])
    w = v @ m.T
    sx, sy = w @ jm.R, w @ jm.U
    lim = {'alto': float(sy.max() - sy.min()), 'abajo': float(sy.min()), 'izq': float(sx.min()), 'der': float(sx.max())}
    s = min(ALTO * KV * D_JEFE / lim['alto'], ANCHO * KH * D_JEFE / (lim['der'] - lim['izq']))
    ox = -(lim['izq'] + lim['der']) / 2 * s / (KH * D_JEFE)
    alto_px = lim['alto'] * s / (KV * D_JEFE)
    oy = CY + alto_px / 2 + lim['abajo'] * s / (KV * D_JEFE)
    medidas[f'{r}{k}'] = {'raza': r, 'k': k, 'modelo': mdx, 'escala': round(s, 4), 'ox': round(ox, 1),
                          'oy': round(oy, 1), **{a: round(x, 1) for a, x in lim.items()}, 'raices': roots,
                          'capas': capas}
    (out / f'PresRaza{r}{k}.mdx').write_bytes(b)

    for base in ('JefeIcono', 'HealthJefe'):
        bi = (iconos / f'{base}2.mdx').read_bytes()
        viejos = re.findall(rb'ReplaceableTextures\\CommandButtons\\BTN[^\0]*\.blp', bi)
        assert len(viejos) == 1, (base, viejos)
        i = bi.index(viejos[0])
        assert bi[i + len(viejos[0]):i + 260] == bytes(260 - len(viejos[0]))
        nuevo = j['icono'].encode()
        assert nuevo.lower().startswith(b'replaceabletextures\\commandbuttons\\btn') and len(nuevo) < 260, nuevo
        (out / f'{base}Raza{r}{k}.mdx').write_bytes(bi[:i] + nuevo.ljust(260, b'\0') + bi[i + 260:])
(out / 'medidas.json').write_text(json.dumps(medidas, indent=1, ensure_ascii=False))

K = 4
grad = np.linspace(0, 1, 64 * K)[:, None]
for j in jefes:
    nombre = j['nombre']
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
    im.save(out / f'JefeNombreRaza{j["raza"]}{j["k"]}.png')
    blp(im, out / f'JefeNombreRaza{j["raza"]}{j["k"]}.blp')
print(json.dumps({n: (d['modelo'], d['escala'], d['ox'], d['oy']) for n, d in medidas.items()}, ensure_ascii=False))
