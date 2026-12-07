#!/usr/bin/env python3
"""v30h (03/12/2026): el Peruano de la Montaña de la Ciudadela pasa a ser el zombi «Peruano» de pattack.

Leon: "el enemigo final peruano de la montania reemplazalo por la unidad zombie que tiene el mapa original, lleva como
los otros textura personalizada, se llama peruano creo, su escala la ajustaria al tamanio que tenia el peruano de la
montania"; y después: "con el zombie haz el cambio entero, aplicando el modelo a los comunes y elites".

- Modelo: Zombie.mdx del juego copiado a war3mapImported\\PeruanoZombi.mdx con su textura cambiada a
  war3mapImported\\PeruanoZombi.blp, que es la textura de pattack (bloque 39, ZombieA.blp de pattack). Retrato:
  Zombie_Portrait.mdx con la misma textura junto al modelo. Así el zombi normal del juego no cambia.
- Unidades: común, élite y jefe de la raza 6 (zc69, ze69, zj69) y los de pattack (ntrd, ne09, nj0A). Nombre «Peruano»,
  icono BTNperuca, sonido Zombie. Escala para igualar la altura del Peruano de la Montaña (Stand: 98,9 frente a 231,6):
  común 2,34, élite ×1,6, jefe 858 / 98,9. Selección en la misma proporción (nzom: 1 / 1,15 por unidad de escala).
- Presentación del jefe de la raza 6 k 9: PresRaza69.mdx (el zombi girado, como jefe_pres_v25r), JefeIconoRaza69.mdx
  (JefeIcono2 con BTNperuca) y JefeNombreRaza69.blp («Peruano»); yp69, yi69 y YN69 pasan a usarlos. Las medidas de
  pantalla salen en medidas.json para JefePres_Medidas.
Uso (python con numpy y Pillow): peruano_v30h.py DIR_SLK DIR_MODELOS DIR_BASE_EXTRAIDA IN_W3U OUT_W3U IN_W3B OUT_W3B
     IN_IMP OUT_IMP DIR_SALIDA
"""
from pathlib import Path
import json
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, '/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts')
from w3b_titulo import parse, encode
from slk_v23c import leer_slk
from medir_mdx_v23c import stand
import mdx_v23e as mx
import jefe_modelos_v17h as jm
from grid import blp

SLK, MOD, BASE, W_IN, W_OUT, B_IN, B_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:11])
REC.mkdir(parents=True, exist_ok=True)
VIEJA = b'units\\Creeps\\Zombie\\ZombieA.blp'
TEX = 'war3mapImported\\PeruanoZombi.blp'
ICONO = 'ReplaceableTextures\\CommandButtons\\BTNperuca.blp'
NOMBRE = 'Peruano'
JEFE_TAM = 858.
ALTO_MONTANA = 231.5529773235321

# --- recursos ---
modelo = mx.retexturar((MOD / 'Zombie.mdx').read_bytes(), VIEJA, TEX.encode())
retrato = mx.retexturar((MOD / 'Zombie_Portrait.mdx').read_bytes(), VIEJA, TEX.encode())
assert mx.chunk(retrato, b'CAMS')[0] is not None
tex = (MOD / 'ZombieA-pattack.blp').read_bytes()
assert tex[:4] == b'BLP1' and struct.unpack_from('<II', tex, 12) == (256, 256)
(REC / 'PeruanoZombi.mdx').write_bytes(modelo)
(REC / 'PeruanoZombi_Portrait.mdx').write_bytes(retrato)
(REC / 'PeruanoZombi.blp').write_bytes(tex)
alto, ancho, largo = stand(MOD / 'Zombie.mdx')
assert abs(alto - 98.9) < 0.1 and max(alto, ancho, largo) == alto, (alto, ancho, largo)

# --- presentación (como jefe_pres_v25r) ---
GIRO = 35.
F_NOMBRE = '/home/snz/Documentos/ChatGPT/Proyect/work/tienda-mejoras-20261105/FRIZQT__.ttf'
KH, KV = 0.544 / 718.18930543, 0.302 / 387.73819261
D_JEFE = 260.
ALTO_P, ANCHO_P, CY = 560., 560., 430.
m = jm.matriz(GIRO)
b, _, roots, capas = jm.girar(modelo, m)
gs = mx.geosets(modelo)
v = np.array([p for g in mx.geosets_medibles(modelo) for p in gs[g][1]])
w = v @ m.T
sx, sy = w @ jm.R, w @ jm.U
lim = {'alto': float(sy.max() - sy.min()), 'abajo': float(sy.min()), 'izq': float(sx.min()), 'der': float(sx.max())}
s = min(ALTO_P * KV * D_JEFE / lim['alto'], ANCHO_P * KH * D_JEFE / (lim['der'] - lim['izq']))
ox = -(lim['izq'] + lim['der']) / 2 * s / (KH * D_JEFE)
oy = CY + lim['alto'] * s / (KV * D_JEFE) / 2 + lim['abajo'] * s / (KV * D_JEFE)
medidas = {'escala': round(s, 4), 'ox': round(ox, 1), 'oy': round(oy, 1), **{a: round(x, 1) for a, x in lim.items()},
           'raices': roots, 'capas': capas}
(REC / 'PresRaza69.mdx').write_bytes(b)
bi = (BASE / 'UI' / 'HealthBarsHorizontal' / 'JefeIcono2.mdx').read_bytes()
viejo = b'ReplaceableTextures\\CommandButtons\\BTN'
i = bi.index(viejo)
fin = bi.index(b'\0', i)
assert bi.count(viejo) == 1 and bi[fin:i + 260] == bytes(i + 260 - fin)
(REC / 'JefeIconoRaza69.mdx').write_bytes(bi[:i] + ICONO.encode().ljust(260, b'\0') + bi[i + 260:])
K = 4
grad = np.linspace(0, 1, 64 * K)[:, None]
f = ImageFont.truetype(F_NOMBRE, 50 * K)
bb = f.getbbox(NOMBRE)
W = max(512 * K, bb[2] - bb[0] + 42 * K)
tx, ty = 16 * K - bb[0], (64 * K - (f.getbbox('Mg')[3] - f.getbbox('Mg')[1])) // 2 - f.getbbox('Mg')[1]
im = Image.new('RGBA', (W, 64 * K), (0, 0, 0, 0))
halo = Image.new('RGBA', im.size, (0, 0, 0, 0))
ImageDraw.Draw(halo).text((tx, ty), NOMBRE, font=f, fill=(40, 140, 255, 230), stroke_width=6 * K,
                          stroke_fill=(40, 140, 255, 230))
im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(4 * K)))
borde = Image.new('RGBA', im.size, (0, 0, 0, 0))
ImageDraw.Draw(borde).text((tx, ty), NOMBRE, font=f, fill=(8, 24, 64, 255), stroke_width=int(2.5 * K),
                           stroke_fill=(8, 24, 64, 255))
im.alpha_composite(borde)
mascara = Image.new('L', im.size, 0)
ImageDraw.Draw(mascara).text((tx, ty), NOMBRE, font=f, fill=255, stroke_width=int(1.0 * K), stroke_fill=255)
color = (np.array((255, 255, 255)) * (1 - grad[..., None]) + np.array((199, 247, 255)) * grad[..., None])
relleno = np.zeros((64 * K, W, 4), 'uint8')
relleno[..., :3] = np.broadcast_to(color, (64 * K, W, 3)).round().astype('uint8')
relleno[..., 3] = np.asarray(mascara)
im.alpha_composite(Image.fromarray(relleno, 'RGBA'))
im = im.resize((512, 64), Image.LANCZOS)
im.save(REC / 'JefeNombreRaza69.png')
blp(im, REC / 'JefeNombreRaza69.blp')

# --- objetos ---
ui = leer_slk(SLK / 'unitUI.slk')
por_esc = float(ui['nzom']['scale']) / float(ui['nzom']['modelScale'])
comun = round(ALTO_MONTANA / alto, 2)
ESC = {'c': comun, 'e': round(comun * 1.6, 3), 'j': round(JEFE_TAM / alto, 2)}
TIPOS = {'zc69': ('c', NOMBRE), 'ntrd': ('c', NOMBRE), 'ze69': ('e', f'Élite: {NOMBRE}'), 'ne09': ('e', f'Élite: {NOMBRE}'),
         'zj69': ('j', f'Jefe: {NOMBRE}'), 'nj0A': ('j', f'Jefe: {NOMBRE}')}
MIN = {'c': 0, 'e': 80, 'j': 170}


def barra(e, minimo):
    return max(minimo, round(alto * e + 30 - 150))


def kodi(v):
    if isinstance(v, str):
        return 3, v.encode('utf-8')
    return 1, struct.pack('<f', v)


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
filas = {(r[1] if r[1].strip(b'\0') else r[0]).decode(): (t, i) for t, tab in enumerate(tables) for i, r in enumerate(tab)}


def poner(rid, cambios, mdl_viejo=None):
    t, i = filas[rid]
    base, new, mods = tables[t][i]
    fin = mods[0][3]
    if mdl_viejo is not None:
        actual = next(x[2] for x in mods if x[0] == b'umdl')
        assert actual == mdl_viejo.encode(), (rid, actual)
    resto = [x for x in mods if x[0].decode() not in cambios]
    for mid, val in cambios.items():
        k, v2 = kodi(val)
        resto.append((mid.encode(), k, v2, fin))
    tables[t][i] = (base, new, resto)


tam = {}
for rid, (cl, nom) in TIPOS.items():
    e = ESC[cl]
    sel = round(por_esc * e, 3)
    poner(rid, {'umdl': 'war3mapImported\\PeruanoZombi.mdl', 'unam': nom, 'uico': ICONO, 'usnd': 'Zombie',
                'usca': float(e), 'ussc': float(sel)}, 'units\\nightelf\\MountainGiant\\MountainGiant.mdl')
    tam[rid] = {'usca': e, 'ussc': sel, 'barra': barra(e, MIN[cl]), 'alto': round(alto * e, 1)}
poner('yp69', {'umdl': 'war3mapImported\\PresRaza69.mdx'}, 'war3mapImported\\PresJefe10.mdx')
poner('yi69', {'umdl': 'UI\\HealthBarsHorizontal\\JefeIconoRaza69.mdx'}, 'UI\\HealthBarsHorizontal\\JefeIconoA.mdx')
out = encode(version, tables)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

bsrc = B_IN.read_bytes()
bver, btab = parse(bsrc)
assert encode(bver, btab) == bsrc
hecho = 0
for t in btab:
    for n, (base, rid, mods) in enumerate(t):
        if rid == b'YN69':
            cam = {b'btxf': b'war3mapImported\\JefeNombreRaza69.blp', b'bnam': b'JefeNombreRaza69'}
            assert next(x[2] for x in mods if x[0] == b'btxf') == b'war3mapImported\\JefeNombre10.blp'
            t[n] = (base, rid, [(c, ty, cam.get(c, val), e) for c, ty, val, e in mods])
            hecho += 1
assert hecho == 1
bout = encode(bver, btab)
assert encode(*parse(bout)) == bout
B_OUT.write_bytes(bout)

imports = [('war3mapImported\\PeruanoZombi.mdx', 'PeruanoZombi.mdx'),
           ('war3mapImported\\PeruanoZombi_Portrait.mdx', 'PeruanoZombi_Portrait.mdx'),
           ('war3mapImported\\PeruanoZombi.blp', 'PeruanoZombi.blp'),
           ('war3mapImported\\PresRaza69.mdx', 'PresRaza69.mdx'),
           ('UI\\HealthBarsHorizontal\\JefeIconoRaza69.mdx', 'JefeIconoRaza69.mdx'),
           ('war3mapImported\\JefeNombreRaza69.blp', 'JefeNombreRaza69.blp')]
imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
for p, _ in imports:
    assert p not in nombres, p
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p, _ in imports)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(imports)) + imp[8:] + extra)
(REC / 'imports.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in imports))
(REC / 'peruano.json').write_text(json.dumps({'unidades': tam, 'pres': medidas}, indent=1, ensure_ascii=False))
print(json.dumps({'unidades': tam, 'pres': {k: medidas[k] for k in ('escala', 'ox', 'oy')}}, ensure_ascii=False))
