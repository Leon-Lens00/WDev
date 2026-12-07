#!/usr/bin/env python3
"""v31m (05/12/2026): dos modelos de 202 secuencias (SetUnitAnimationByIndex sólo llega a 255: con 404 el jefe y el héroe
se quedaban con un número viejo). BarraC.mdx: común (0-100) y élite (101-201), unidad 'ubrc'; BarraJ.mdx: jefe (0-100) y
héroe (101-201, sin símbolo), unidad 'ubrj'.
v31l (05/12/2026): como v31k, encima de todo (capas sin prueba de profundidad: los modelos grandes ya no las tapan) y
las cifras juntas (paso 0,62 del ancho de celda; en v31k «84» salía «8 4»).
v31k (05/12/2026): como v31j, más grande y gruesa (Leon: «se ve muy delgado y peque»): barra 170 x 20, relleno
12 de alto, números de 34, símbolo de 36 y rótulos de 14.
v31j (05/12/2026): barras de vida sobre las unidades como modelo (diseño C de Leon: fina, número encima, riesgo
biológico rojo a la izquierda, ÉLITE/JEFE encima, paleta nebula cian/morado/magenta).
- BarraC.blp 512x256 (atlas): fondo de la barra, 3 tiras de relleno (cian, morado, magenta-rojo), dígitos 0-9 en esos
  3 colores, símbolo de riesgo biológico, rótulos ÉLITE y JEFE.
- BarraC.mdl/.mdx: 404 secuencias «b<s>», s = clase * 101 + vida (clase 0 común, 1 élite, 2 jefe, 3 héroe sin símbolo).
  Relleno escalado en X desde su borde izquierdo (hueso «Relleno»), color de relleno y de cada dígito por animación de
  textura (traslación sin interpolar), cifras sobrantes, símbolo y rótulos por GeosetAnim alfa. Sin Billboarded: el
  plano mira a la cámara de juego (AoA 304, 56°: arriba de pantalla U = (0, 0,829, 0,559)); unidad con orientación 0.
- w3u: 'ubrc' = copia de 'uids' con este modelo.
Uso: barras_v31j.py IN_W3U OUT_W3U"""
import math
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from blp_jpeg import blp_jpeg

W = Path(__file__).resolve().parent.parent
O = W / 'barras-v31m'
FB = '/usr/share/fonts/noto/NotoSans-Bold.ttf'
AW, AH = 512, 256
COLS = [((70, 220, 255), (40, 120, 255)), ((170, 90, 255), (90, 40, 200)), ((255, 60, 200), (235, 40, 50))]
ROJO = (235, 40, 50)

# ---- atlas (rectángulos en píxeles: x, y, ancho, alto)
R_FONDO = (0, 0, 256, 32)
R_RELL = [(256, 0, 256, 16), (256, 16, 256, 16), (256, 32, 256, 16)]
DIG_W, DIG_H = 32, 40
R_DIG = lambda d, c: (d * DIG_W, 48 + c * DIG_H, DIG_W, DIG_H)
R_BIO = (336, 64, 64, 64)
R_ELI = (0, 176, 160, 32)
R_JEF = (176, 176, 128, 32)


def bio(size):
    S = size * 4; m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); c = S / 2; R = S * 0.5
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R * 0.30; y = c - math.sin(t) * R * 0.30; r = R * 0.46
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cut = Image.new('L', (S, S), 0); k = ImageDraw.Draw(cut)
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R * 0.42; y = c - math.sin(t) * R * 0.42; r = R * 0.30
        k.ellipse([x - r, y - r, x + r, y + r], fill=255)
    r = R * 0.13; k.ellipse([c - r, c - r, c + r, c + r], fill=255)
    m = ImageChops.subtract(m, cut)
    ring = Image.new('L', (S, S), 0); g = ImageDraw.Draw(ring); r = R * 0.36
    g.ellipse([c - r, c - r, c + r, c + r], outline=255, width=int(R * 0.08))
    gap = Image.new('L', (S, S), 0); gg = ImageDraw.Draw(gap)
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R * 0.36; y = c - math.sin(t) * R * 0.36; r = R * 0.08
        gg.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = ImageChops.lighter(m, ImageChops.subtract(ring, gap)).resize((size - 12, size - 12), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    # disco oscuro detrás para que se lea sobre cualquier suelo
    ImageDraw.Draw(out).ellipse([1, 1, size - 2, size - 2], fill=(12, 6, 14, 215), outline=(90, 20, 30, 255), width=2)
    out.paste(Image.new('RGBA', (size - 12, size - 12), ROJO + (255,)), (6, 6), m)
    return out


def atlas():
    im = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y, w, h = R_FONDO
    d.rounded_rectangle([x + 1, y + 1, x + w - 2, y + h - 2], radius=14, fill=(15, 10, 35, 235), outline=(160, 80, 255, 255), width=3)
    for c, (x, y, w, h) in enumerate(R_RELL):
        a, b = COLS[c]
        for i in range(w):
            t = i / (w - 1); col = tuple(int(b[k] * (1 - t) + a[k] * t) for k in range(3))
            d.line([(x + i, y + 1), (x + i, y + h - 2)], fill=col + (255,))
        d.line([(x, y + 2), (x + w - 1, y + 2)], fill=(255, 255, 255, 90))
    f = ImageFont.truetype(FB, 34)
    for c in range(3):
        for dg in range(10):
            x, y, w, h = R_DIG(dg, c)
            d.text((x + w / 2, y + h / 2), str(dg), font=f, fill=COLS[c][0] + (255,), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
    x, y, w, h = R_BIO
    im.alpha_composite(bio(w), (x, y))
    f2 = ImageFont.truetype(FB, 26)
    for (x, y, w, h), t, col in ((R_ELI, 'ÉLITE', (255, 150, 40)), (R_JEF, 'JEFE', (255, 50, 60))):
        d.text((x + 2, y + h / 2), t, font=f2, fill=col + (255,), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
    return im


# ---- geometría en el mundo: x a la derecha de la pantalla, y hacia arriba de la pantalla
UY, UZ = 0.829, 0.559
NY, NZ = -0.559, 0.829


def P(x, y):
    return (round(x, 3), round(UY * y, 3), round(UZ * y, 3))


def uv(r, ax, ay):
    x, y, w, h = r
    return ((x + ax * w) / AW, (y + ay * h) / AH)


BW, BH = 170.0, 20.0                 # barra
FX0, FX1, FY0, FY1 = -164.0 / 2, 164.0 / 2, 4.0, 16.0
DH = 34.0; DW = DH * DIG_W / DIG_H   # dígito
PASO = DW * 0.62                     # v31l: distancia entre cifras
BIOS = 36.0
LH = 14.0
QUADS = [  # nombre, x0, y0, x1, y1, rect, material, hueso
    ('fondo', -BW / 2, 0, BW / 2, BH, R_FONDO, 0, 0),
    ('relleno', FX0, FY0, FX1, FY1, R_RELL[0], 1, 1),
    ('d0', BW / 2 - DW, BH + 1, BW / 2, BH + 1 + DH, R_DIG(0, 0), 2, 0),
    ('d1', BW / 2 - DW - PASO, BH + 1, BW / 2 - PASO, BH + 1 + DH, R_DIG(0, 0), 3, 0),
    ('d2', BW / 2 - DW - 2 * PASO, BH + 1, BW / 2 - 2 * PASO, BH + 1 + DH, R_DIG(0, 0), 4, 0),
    ('bio', -BW / 2 - BIOS - 2, BH / 2 - BIOS / 2, -BW / 2 - 2, BH / 2 + BIOS / 2, R_BIO, 5, 0),
    ('elite', -BW / 2, BH + 2, -BW / 2 + LH * 5, BH + 2 + LH, R_ELI, 6, 0),
    ('jefe', -BW / 2, BH + 2, -BW / 2 + LH * 4, BH + 2 + LH, R_JEF, 7, 0),
]
NS = 202
CLASES = None   # (clase de la fila 0, clase de la fila 1): 0 común, 1 élite, 2 jefe, 3 héroe


def cifras(v):
    return [int(c) for c in str(v)][::-1]


def col(v):
    return 0 if v >= 70 else (1 if v >= 40 else 2)


def mdl(nombre):
    t = ['Version {\n\tFormatVersion 800,\n}\n']
    ext = '\tMinimumExtent { -140, -5, -5 },\n\tMaximumExtent { 100, 60, 40 },\n\tBoundsRadius 150,\n'
    t.append(f'Model "{nombre}" {{\n\tNumGeosets {len(QUADS)},\n\tNumGeosetAnims 5,\n\tNumBones 2,\n\tBlendTime 0,\n{ext}}}\n')
    t.append(f'Sequences {NS} {{\n')
    for s in range(NS):
        t.append(f'\tAnim "b{s}" {{\n\t\tInterval {{ {s * 10}, {s * 10 + 5} }},\n\t\tMinimumExtent {{ -140, -5, -5 }},\n'
                 f'\t\tMaximumExtent {{ 100, 60, 40 }},\n\t\tBoundsRadius 150,\n\t}}\n')
    t.append('}\n')
    t.append('Textures 1 {\n\tBitmap {\n\t\tImage "war3mapImported\\BarraC.blp",\n\t}\n}\n')
    # animaciones de textura: 0 relleno (fila de color), 1-3 dígitos (cifra y color)
    anims = []
    rel = [(s * 10, (0, R_RELL[col(s % 101)][1] / AH - R_RELL[0][1] / AH)) for s in range(NS)]
    anims.append(rel)
    for k in range(3):
        ks = []
        for s in range(NS):
            v = s % 101; cs = cifras(v); dg = cs[k] if k < len(cs) else 0
            ks.append((s * 10, (dg * DIG_W / AW, col(v) * DIG_H / AH)))
        anims.append(ks)
    t.append(f'TextureAnims {len(anims)} {{\n')
    for ks in anims:
        t.append(f'\tTVertexAnim {{\n\t\tTranslation {len(ks)} {{\n\t\t\tDontInterp,\n'
                 + ''.join(f'\t\t\t{f}: {{ {round(u, 6)}, {round(v, 6)}, 0 }},\n' for f, (u, v) in ks) + '\t\t}\n\t}\n')
    t.append('}\n')
    t.append(f'Materials {len(QUADS)} {{\n')
    tan = {1: 0, 2: 1, 3: 2, 4: 3}
    for i in range(len(QUADS)):
        ta = f'\t\t\tTVertexAnimId {tan[i]},\n' if i in tan else ''
        t.append(f'\tMaterial {{\n\t\tPriorityPlane {i},\n\t\tLayer {{\n\t\t\tFilterMode Blend,\n\t\t\tUnshaded,\n\t\t\tUnfogged,\n\t\t\tTwoSided,\n\t\t\tNoDepthTest,\n\t\t\tNoDepthSet,\n'
                 f'\t\t\tstatic TextureID 0,\n{ta}\t\t}}\n\t}}\n')
    t.append('}\n')
    for i, (n, x0, y0, x1, y1, r, m, b) in enumerate(QUADS):
        vs = [(P(x0, y1), uv(r, 0, 0)), (P(x1, y1), uv(r, 1, 0)), (P(x1, y0), uv(r, 1, 1)), (P(x0, y0), uv(r, 0, 1))]
        t.append('Geoset {\n\tVertices 4 {\n' + ''.join(f'\t\t{{ {p[0]}, {p[1]}, {p[2]} }},\n' for p, _ in vs) + '\t}\n')
        t.append('\tNormals 4 {\n' + f'\t\t{{ 0, {NY}, {NZ} }},\n' * 4 + '\t}\n')
        t.append('\tTVertices 4 {\n' + ''.join(f'\t\t{{ {round(u, 6)}, {round(v, 6)} }},\n' for _, (u, v) in vs) + '\t}\n')
        t.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
        t.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 0, 1, 2, 0, 2, 3 },\n\t\t}\n\t}\n')
        t.append(f'\tGroups 1 1 {{\n\t\tMatrices {{ {b} }},\n\t}}\n')
        t.append('\tMinimumExtent { -140, -5, -5 },\n\tMaximumExtent { 100, 60, 40 },\n\tBoundsRadius 150,\n')
        t.append(f'\tMaterialID {m},\n\tSelectionGroup 0,\n}}\n')
    # GeosetAnims: d1 (geoset 3), d2 (4), bio (5), elite (6), jefe (7)
    def vis(gi, s):
        f, v = divmod(s, 101)
        k = CLASES[f]
        if gi == 3: return 1 if v >= 10 else 0
        if gi == 4: return 1 if v >= 100 else 0
        if gi == 5: return 1 if k < 3 else 0
        if gi == 6: return 1 if k == 1 else 0
        if gi == 7: return 1 if k == 2 else 0
    for gi in (3, 4, 5, 6, 7):
        t.append(f'GeosetAnim {{\n\tAlpha {NS} {{\n\t\tDontInterp,\n' + ''.join(f'\t\t{s * 10}: {vis(gi, s)},\n' for s in range(NS))
                 + f'\t}}\n\tGeosetId {gi},\n}}\n')
    t.append('Bone "Raiz" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n}\n')
    t.append(f'Bone "Relleno" {{\n\tObjectId 1,\n\tGeosetId 1,\n\tGeosetAnimId None,\n\tScaling {NS} {{\n\t\tDontInterp,\n'
             + ''.join(f'\t\t{s * 10}: {{ {max(0.001, (s % 101) / 100):.3f}, 1, 1 }},\n' for s in range(NS)) + '\t}\n}\n')
    px, py, pz = P(FX0, (FY0 + FY1) / 2)
    t.append(f'PivotPoints 2 {{\n\t{{ 0, 0, 0 }},\n\t{{ {px}, {py}, {pz} }},\n}}\n')
    return ''.join(t)


O.mkdir(exist_ok=True)
im = atlas()
im.save(O / 'BarraC.png')
(O / 'BarraC.blp').write_bytes(blp_jpeg(im, 92))
for nombre, clases in (('BarraC', (0, 1)), ('BarraJ', (2, 3))):
    CLASES = clases
    (O / f'{nombre}.mdl').write_text(mdl(nombre), encoding='utf-8')
    r = subprocess.run(['node', str(W / 'scripts' / 'mdl_a_mdx.cjs'), str(O / f'{nombre}.mdl'), str(O / f'{nombre}.mdx')], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    print(nombre, r.stdout.strip()[:80])

src = Path(sys.argv[1]).read_bytes()
ver, tab = parse(src)
assert encode(ver, tab) == src
assert all(n not in (b'ubrc', b'ubrj') for t in tab for _, n, _ in t)
base, _, mods = next(r for r in tab[1] if r[1] == b'uids')
for rid, nombre in ((b'ubrc', b'BarraC'), (b'ubrj', b'BarraJ')):
    new = [(mid, ty, b'war3mapImported\\' + nombre + b'.mdl' if mid == b'umdl' else v, end) for mid, ty, v, end in mods]
    tab[1].append((base, rid, new))
Path(sys.argv[2]).write_bytes(encode(ver, tab))
print('w3u: ubrc ubrj')
