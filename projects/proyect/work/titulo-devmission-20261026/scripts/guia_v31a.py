#!/usr/bin/env python3
"""v31a (04/12/2026): como v30z, con una marca de alfa por secuencia en cada página (en v30z «Siguiente» enseñaba la 7).
v30z (04/12/2026): guía como un solo modelo por página (idea del HD Loading Screen de Softmints: varias
superficies, cada una con su textura y su recorte exacto) y páginas con marco.
- Página 1024x512: fondo azul noche con degradado, marco dorado doble con adornos en las esquinas y a media
  altura, y el contenido de guia-v30u/png (filas 0-462, sin la franja vacía) reducido a 968 px de ancho dentro
  del marco. Se cierra la línea de arriba del panel azul (en la imagen original tocaba el borde).
- Texturas Guia<p>_<k>.blp (k 0-3, cuartos de 512x256), sin repetición (sin WrapWidth/WrapHeight: sin línea en
  las uniones).
- GuiaPagina.mdl/.mdx: 28 superficies planas (horizontales, cara a la cámara cenital) en 7 secuencias
  «Pagina 1».. «Pagina 7» (sin «Stand», para que el juego no las sortee en reposo); cada secuencia enseña sólo su página (GeosetAnim alfa sin interpolar). Opaco
  (FilterMode None), sin sombreado ni niebla. Malla: X (pantalla vertical, +X hacia abajo) ±50, Y (pantalla
  horizontal) ±96.451 (pantalla 2:1 con la cámara del título, medida en v30x).
- w3u: 'uidq' = copia de 'uidm' con el modelo war3mapImported\\GuiaPagina.mdl.
Uso: guia_v30z.py IN_W3U OUT_W3U
"""
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from blp_jpeg import blp_jpeg

W = Path(__file__).resolve().parent.parent
O = W / 'guia-v31a'
XH, YH = 50.0, 96.451
ORO, ORO2, ORO3 = (214, 172, 82), (140, 104, 44), (255, 226, 150)


def fondo():
    im = Image.new('RGB', (1024, 512))
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 511
        d.line([(0, y), (1023, y)], fill=(int(8 + 6 * t), int(11 + 7 * t), int(24 + 12 * t)))
    return im


def rombo(d, x, y, r, c, c2):
    d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=c, outline=c2)
    d.polygon([(x, y - r // 2), (x + r // 2, y), (x, y + r // 2), (x - r // 2, y)], fill=ORO3)


def marco(im):
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 1020, 508], outline=ORO2, width=2)
    d.rectangle([7, 7, 1016, 504], outline=ORO, width=3)
    d.rectangle([13, 13, 1010, 498], outline=ORO2, width=1)
    d.rectangle([10, 10, 1013, 501], outline=ORO3, width=1)
    for x, y in ((9, 9), (1014, 9), (9, 502), (1014, 502)):
        rombo(d, x, y, 9, ORO, ORO2)
    for x, y in ((512, 8), (512, 503), (8, 256), (1015, 256)):
        rombo(d, x, y, 6, ORO, ORO2)


def pagina(p):
    pag = Image.new('RGB', (1024, 512))
    for k in range(4):
        pag.paste(Image.open(W / 'guia-v30u' / 'png' / f'Guia{p}_{k}.png').convert('RGB'), ((k % 2) * 512, (k // 2) * 256))
    px = pag.load()
    c = px[101, 200]
    ImageDraw.Draw(pag).line([(101, 1), (921, 1)], fill=c, width=2)
    cont = pag.crop((0, 0, 1024, 462)).resize((968, 437), Image.LANCZOS)
    im = fondo()
    # El contenido tiene fondo casi negro: se funde con el degradado sustituyendo ese tono.
    m = Image.eval(cont.convert('L'), lambda v: 255 if v > 14 else 0)
    base = im.crop((28, 37, 996, 474))
    base.paste(cont, (0, 0), m)
    im.paste(base, (28, 37))
    marco(im)
    return im


def mdl():
    t = []
    t.append('Version {\n\tFormatVersion 800,\n}\n')
    t.append(f'Model "GuiaPagina" {{\n\tNumGeosets 28,\n\tNumGeosetAnims 28,\n\tNumBones 1,\n\tBlendTime 0,\n'
             f'\tMinimumExtent {{ -{XH}, -{YH}, -1 }},\n\tMaximumExtent {{ {XH}, {YH}, 1 }},\n\tBoundsRadius 110,\n}}\n')
    t.append('Sequences 7 {\n')
    for p in range(1, 8):
        t.append(f'\tAnim "Pagina {p}" {{\n\t\tInterval {{ {(p - 1) * 1000}, {(p - 1) * 1000 + 800} }},\n'
                 f'\t\tMinimumExtent {{ -{XH}, -{YH}, -1 }},\n\t\tMaximumExtent {{ {XH}, {YH}, 1 }},\n\t\tBoundsRadius 110,\n\t}}\n')
    t.append('}\n')
    t.append('Textures 28 {\n')
    for p in range(1, 8):
        for k in range(4):
            t.append(f'\tBitmap {{\n\t\tImage "war3mapImported\\Guia{p}_{k}.blp",\n\t}}\n')
    t.append('}\n')
    t.append('Materials 28 {\n')
    for i in range(28):
        t.append(f'\tMaterial {{\n\t\tLayer {{\n\t\t\tFilterMode None,\n\t\t\tUnshaded,\n\t\t\tUnfogged,\n\t\t\tTwoSided,\n'
                 f'\t\t\tstatic TextureID {i},\n\t\t}}\n\t}}\n')
    t.append('}\n')
    for i in range(28):
        k = i % 4
        c, r = k % 2, k // 2
        x0, x1 = -XH + r * XH, r * XH
        y0, y1 = -YH + c * YH, c * YH
        # u crece con Y (derecha), v crece con X (abajo).
        vs = [(x0, y0, 0, 0), (x0, y1, 1, 0), (x1, y1, 1, 1), (x1, y0, 0, 1)]
        t.append('Geoset {\n\tVertices 4 {\n' + ''.join(f'\t\t{{ {x}, {y}, 0 }},\n' for x, y, _, _ in vs) + '\t}\n')
        t.append('\tNormals 4 {\n' + '\t\t{ 0, 0, 1 },\n' * 4 + '\t}\n')
        t.append('\tTVertices 4 {\n' + ''.join(f'\t\t{{ {u}, {v} }},\n' for _, _, u, v in vs) + '\t}\n')
        t.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
        t.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 0, 1, 2, 0, 2, 3 },\n\t\t}\n\t}\n')
        t.append('\tGroups 1 1 {\n\t\tMatrices { 0 },\n\t}\n')
        t.append(f'\tMinimumExtent {{ {x0}, {y0}, 0 }},\n\tMaximumExtent {{ {x1}, {y1}, 0 }},\n\tBoundsRadius 110,\n')
        t.append(f'\tMaterialID {i},\n\tSelectionGroup 0,\n}}\n')
    for i in range(28):
        p = i // 4 + 1
        # v31a: una marca al principio de cada secuencia (sin marcas en su intervalo el juego la daba por visible).
        keys = [(q * 1000, 1 if q == p - 1 else 0) for q in range(7)]
        t.append(f'GeosetAnim {{\n\tAlpha {len(keys)} {{\n\t\tDontInterp,\n'
                 + ''.join(f'\t\t{a}: {b},\n' for a, b in keys) + f'\t}}\n\tGeosetId {i},\n}}\n')
    t.append('Bone "Raiz" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n}\n')
    t.append('PivotPoints 1 {\n\t{ 0, 0, 0 },\n}\n')
    return ''.join(t)


for p in range(1, 8):
    im = pagina(p)
    if p == 1:
        im.save(O / 'muestra1.png')
    for k in range(4):
        tile = im.crop(((k % 2) * 512, (k // 2) * 256, (k % 2) * 512 + 512, (k // 2) * 256 + 256))
        (O / 'blp' / f'Guia{p}_{k}.blp').write_bytes(blp_jpeg(tile, 88))
(O / 'GuiaPagina.mdl').write_text(mdl(), encoding='latin-1')
r = subprocess.run(['node', str(W / 'scripts' / 'mdl_a_mdx.cjs'), str(O / 'GuiaPagina.mdl'), str(O / 'GuiaPagina.mdx')],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stderr
print(r.stdout.strip()[:300])

src = Path(sys.argv[1]).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
assert all(n != b'uidq' for t in tab for _, n, _ in t)
base, _, mods = next(r for r in tab[1] if r[1] == b'uidm')
new = [(mid, ty, b'war3mapImported\\GuiaPagina.mdl' if mid == b'umdl' else v, end) for mid, ty, v, end in mods]
assert sum(m[0] == b'umdl' for m in new) == 1
tab[1].append((base, b'uidq', new))
Path(sys.argv[2]).write_bytes(encode(ver, tab))
print('w3u: uidq')
