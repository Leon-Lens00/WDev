#!/usr/bin/env python3
"""v32h (05/12/2026): baraja de fin de wave y cuadros de misión de los resultados en un modelo cada uno.

Leon: "el cuadro de recompensa y barajas sera un solo modelo ahora, recompensa sale de arriba y barajas de abajo, la de
recompensas tendra el icono fijo ... reduciras a solo 2, pero ahora daran el doble, los cuadros de baraja ahora tendran
fijo un icono de riesgo biologico en todas ... 4 que salen de abajo con 1 de cada tipo ... al terminar el tiempo ya no
iran a la izquierda baja, si no que se ocultaran"; "en las misiones de resultados tambien ya tendra una animacion que
haga mostrar los cuadros de abajo, a cambio del icono junto a la mision puede ir un escudo".

Baraja.mdl (unidad 'upmB'), 12 secuencias, índice = (variante * 2 + evo) * 3 + fase:
  variante 0 mejoras (cuadros blancos, StatUp / Skillz), 1 maldiciones (cuadros rojos, BTNCurse);
  evo 0 sin cartas Evo, 1 con las 4 (daño, parámetros, habilidades, conducta, cada una con su color y el símbolo);
  fase 0 entra (0,5 s, como Premio_T: 520 px con (1 - u)^3), 1 quieta, 2 sale (520 px con u^2).
  Premios 400 x 148 en x 750 / 1170, y 330 (desde arriba); Evo 375 x 70 en x 960 + (k - 1,5) * 390, y 560 (desde abajo).
Resultados.mdl (unidad 'upmR'), 54 secuencias, índice = e0 + 3 e1 + 9 e2 + 27 e3 (e 0 sin hacer, 1 cumplida,
  2 fracasada; la del mapa sólo 1 o 2 -> e3 = 1 si cumplida): 4 cuadros 172 x 118 en x 805 + (k - 1,5) * 178, y 690,
  escudo 48 x 48 a la izquierda; cada uno aparece a los 0,45 k s con un salto de escala (1,3 -> 1 en 0,15 s).
BioIco.blp 64 x 64: el símbolo de riesgo biológico de las barras (barras_v31m.py).
Espacio y escala como cuadros_v32g.py (1 unidad = 1 px a 412, en el centro de la pantalla).
Uso: cuadros_v32h.py DIR_SALIDA
"""
import math
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg

KV = (0.302 / 387.73819261) / (0.544 / 718.18930543)
CX, CY = 961., 432.323669
OUT = Path(sys.argv[1])


def sy(px):
    return px - CX


def sz(py):
    return (CY - py) * KV


def f(x):
    s = '%.4f' % x
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def bgr(r, g, b):
    return (b / 255., g / 255., r / 255.)


YMAX, ZMAX = 1100., 700.
R = (YMAX ** 2 + ZMAX ** 2) ** 0.5
EXT = '\tMinimumExtent { -1, %s, %s },\n\tMaximumExtent { 1, %s, %s },\n\tBoundsRadius %s,\n' % (
    f(-YMAX), f(-ZMAX), f(YMAX), f(ZMAX), f(R))


def modelo(nombre, texturas, materiales, geos, huesos, secs, paso):
    """secs: (nombre, largo_ms, bucle). geos: (material, hueso, ancho, alto, cy, cz, color, alfa(i) -> [(t, a)]).
    huesos: (pivote_y, pivote_z, claves(i) -> [(t, dy, dz, escala)]), hijos del billboard."""
    o = ['// Dev Mission v32h: %s (scripts/cuadros_v32h.py).\n' % nombre,
         'Version {\n\tFormatVersion 800,\n}\n',
         'Model "%s" {\n\tNumGeosets %d,\n\tNumGeosetAnims %d,\n\tNumBones %d,\n\tBlendTime 0,\n' % (
             nombre, len(geos), len(geos), len(huesos) + 1), EXT, '}\n',
         'Sequences %d {\n' % len(secs)]
    for i, (sn, largo, bucle) in enumerate(secs):
        o.append('\tAnim "%s" {\n\t\tInterval { %d, %d },\n' % (sn, i * paso, i * paso + largo))
        if not bucle:
            o.append('\t\tNonLooping,\n')
        o.append(EXT.replace('\t', '\t\t'))
        o.append('\t}\n')
    o.append('}\nTextures %d {\n' % len(texturas))
    for t in texturas:
        o.append('\tBitmap {\n\t\tImage "%s",\n\t}\n' % t)
    o.append('}\nMaterials %d {\n' % len(materiales))
    for tex, pr in materiales:
        o.append('\tMaterial {\n\t\tPriorityPlane %d,\n\t\tLayer {\n\t\t\tFilterMode Blend,\n\t\t\tUnshaded,\n'
                 '\t\t\tUnfogged,\n\t\t\tstatic TextureID %d,\n\t\t}\n\t}\n' % (pr, tex))
    o.append('}\n')
    for m, b, w, h, cy, cz, _, _ in geos:
        hw, hh = w / 2., h * KV / 2.
        v = [(cy - hw, cz + hh), (cy - hw, cz - hh), (cy + hw, cz - hh), (cy + hw, cz + hh)]
        o.append('Geoset {\n\tVertices 4 {\n' + ''.join('\t\t{ 0, %s, %s },\n' % (f(a), f(c)) for a, c in v) + '\t}\n')
        o.append('\tNormals 4 {\n' + '\t\t{ 1, 0, 0 },\n' * 4 + '\t}\n')
        o.append('\tTVertices 4 {\n\t\t{ 0, 0 },\n\t\t{ 0, 1 },\n\t\t{ 1, 1 },\n\t\t{ 1, 0 },\n\t}\n')
        o.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
        o.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 3, 0, 1, 1, 2, 3 },\n\t\t}\n\t}\n')
        o.append('\tGroups 1 1 {\n\t\tMatrices { %d },\n\t}\n' % b)
        ge = '\tMinimumExtent { 0, %s, %s },\n\tMaximumExtent { 0, %s, %s },\n\tBoundsRadius %s,\n' % (
            f(-YMAX), f(-ZMAX), f(YMAX), f(ZMAX), f(R))
        o.append(ge + '\tAnim {\n' + ge.replace('\t', '\t\t') + '\t}\n')
        o.append('\tMaterialID %d,\n\tSelectionGroup 0,\n}\n' % m)
    for g, (_, _, _, _, _, _, col, alfa) in enumerate(geos):
        keys = []
        for i, (_, largo, _) in enumerate(secs):
            ks = alfa(i)
            keys += [(i * paso + t, a) for t, a in ks]
            keys.append((i * paso + largo, ks[-1][1]))
        o.append('GeosetAnim {\n\tAlpha %d {\n\t\tDontInterp,\n' % len(keys))
        o += ['\t\t%d: %s,\n' % (t, f(a)) for t, a in keys]
        o.append('\t}\n')
        if col:
            o.append('\tstatic Color { %s, %s, %s },\n' % tuple(f(c) for c in col))
        o.append('\tGeosetId %d,\n}\n' % g)
    o.append('Bone "bone_root" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n\tBillboarded,\n}\n')
    for k, (py, pz, claves) in enumerate(huesos):
        tr, es = [], []
        for i, (_, largo, _) in enumerate(secs):
            ks = claves(i)
            for t, dy, dz, e in ks:
                tr.append((i * paso + t, dy, dz))
                es.append((i * paso + t, e))
            t, dy, dz, e = ks[-1]
            if t < largo:
                tr.append((i * paso + largo, dy, dz))
                es.append((i * paso + largo, e))
        o.append('Bone "cuadro%d" {\n\tObjectId %d,\n\tParent 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n'
                 % (k, k + 1))
        o.append('\tTranslation %d {\n\t\tLinear,\n' % len(tr))
        o += ['\t\t%d: { 0, %s, %s },\n' % (t, f(y), f(z)) for t, y, z in tr]
        o.append('\t}\n\tScaling %d {\n\t\tLinear,\n' % len(es))
        o += ['\t\t%d: { %s, %s, %s },\n' % (t, f(e), f(e), f(e)) for t, e in es]
        o.append('\t}\n}\n')
    o.append('PivotPoints %d {\n\t{ 0, 0, 0 },\n' % (len(huesos) + 1))
    o += ['\t{ 0, %s, %s },\n' % (f(py), f(pz)) for py, pz, _ in huesos]
    o.append('}\n')
    (OUT / (nombre + '.mdl')).write_text(''.join(o), encoding='ascii', newline='\r\n')
    print('%s: %d geosets, %d secuencias' % (nombre, len(geos), len(secs)))


OUT.mkdir(parents=True, exist_ok=True)

# ---------------- símbolo de riesgo biológico (barras_v31m.bio) ----------------
ROJO = (235, 40, 50)


def bio(size):
    S = size * 4; m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); c = S / 2; R_ = S * 0.5
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R_ * 0.30; y = c - math.sin(t) * R_ * 0.30; r = R_ * 0.46
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cut = Image.new('L', (S, S), 0); k = ImageDraw.Draw(cut)
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R_ * 0.42; y = c - math.sin(t) * R_ * 0.42; r = R_ * 0.30
        k.ellipse([x - r, y - r, x + r, y + r], fill=255)
    r = R_ * 0.13; k.ellipse([c - r, c - r, c + r, c + r], fill=255)
    m = ImageChops.subtract(m, cut)
    ring = Image.new('L', (S, S), 0); g = ImageDraw.Draw(ring); r = R_ * 0.36
    g.ellipse([c - r, c - r, c + r, c + r], outline=255, width=int(R_ * 0.08))
    gap = Image.new('L', (S, S), 0); gg = ImageDraw.Draw(gap)
    for a in (90, 210, 330):
        t = math.radians(a); x = c + math.cos(t) * R_ * 0.36; y = c - math.sin(t) * R_ * 0.36; r = R_ * 0.08
        gg.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = ImageChops.lighter(m, ImageChops.subtract(ring, gap)).resize((size - 12, size - 12), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse([1, 1, size - 2, size - 2], fill=(12, 6, 14, 215), outline=(90, 20, 30, 255), width=2)
    out.paste(Image.new('RGBA', (size - 12, size - 12), ROJO + (255,)), (6, 6), m)
    return out


im = bio(64)
im.save(OUT / 'BioIco.png')
(OUT / 'BioIco.blp').write_bytes(blp_jpeg(im, 92))

# ---------------- baraja ----------------
SECS_B = []
for v in range(2):
    for ev in range(2):
        SECS_B += [('entra%d%d' % (v, ev), 1000, False), ('quieta%d%d' % (v, ev), 100, True),
                   ('sale%d%d' % (v, ev), 1000, False)]
assert len(SECS_B) == 12


def sec_b(i):
    return i // 6, (i // 3) % 2, i % 3


def recorrido(fase):
    """[(t, px desplazados)]: entra 520 (1 - u)^3 -> 0; quieta 0; sale 0 -> 520 u^2 (u = t / 500)."""
    if fase == 1:
        return [(0, 0.)]
    out = []
    for t in range(0, 501, 25):
        u = t / 500.
        out.append((t, 520. * (1. - u) ** 3 if fase == 0 else 520. * u * u))
    return out


def hueso_b(signo, cy):
    # signo -1: hacia arriba (premios, la y de pantalla baja), +1 hacia abajo (Evo).
    def claves(i):
        return [(t, 0., sz(cy + signo * d) - sz(cy), 1.) for t, d in recorrido(sec_b(i)[2])]
    return 0., sz(cy), claves


def alfa_fijo(cond):
    return lambda i: [(0, 1. if cond(i) else 0.)]


GB = []
PX = [750., 1170.]
for k in range(2):
    for v, col in enumerate([(255, 255, 255), (255, 110, 110)]):
        GB.append((0, 1, 400., 148., sy(PX[k]), sz(330.), bgr(*col), alfa_fijo(lambda i, v=v: sec_b(i)[0] == v)))
    GB.append((2 + k, 1, 72., 72., sy(PX[k] - 112.), sz(330.), None, alfa_fijo(lambda i: sec_b(i)[0] == 0)))
    GB.append((4, 1, 72., 72., sy(PX[k] - 112.), sz(330.), None, alfa_fijo(lambda i: sec_b(i)[0] == 1)))
for k, col in enumerate([(255, 120, 110), (120, 190, 255), (200, 140, 255), (255, 200, 90)]):
    x = 960. + (k - 1.5) * 390.
    GB.append((1, 2, 375., 70., sy(x), sz(560.), bgr(*col), alfa_fijo(lambda i: sec_b(i)[1] == 1)))
    GB.append((5, 2, 52., 52., sy(x - 150.), sz(560.), None, alfa_fijo(lambda i: sec_b(i)[1] == 1)))
modelo('Baraja', ['war3mapImported\\CuaMutCarta.blp', 'war3mapImported\\SupCaja.blp',
                  'ReplaceableTextures\\CommandButtons\\BTNStatUp.blp', 'ReplaceableTextures\\CommandButtons\\BTNSkillz.blp',
                  'ReplaceableTextures\\CommandButtons\\BTNCurse.blp', 'war3mapImported\\BioIco.blp'],
       [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 1)], GB, [hueso_b(-1., 330.), hueso_b(1., 560.)], SECS_B, 2000)

# ---------------- resultados ----------------
COMBOS = []
for e3 in range(2):
    for e2 in range(3):
        for e1 in range(3):
            for e0 in range(3):
                COMBOS.append((e0, e1, e2, 1 + e3))
assert len(COMBOS) == 54
LARGO_R = 60000
SECS_R = [('res%d%d%d%d' % c, LARGO_R, False) for c in COMBOS]


def hueso_r(k):
    x = 805. + (k - 1.5) * 178.
    t0 = 450 * k

    def claves(i):
        ks = [(0, 0., 0., 1.3)]
        if t0 > 0:
            ks.append((t0, 0., 0., 1.3))
        return ks + [(t0 + 150, 0., 0., 1.)]
    return sy(x), sz(690.), claves


GR = []
for k in range(4):
    x = 805. + (k - 1.5) * 178.
    t0 = 450 * k
    for e, col in enumerate([(255, 255, 255), (150, 255, 150), (255, 120, 120)]):
        def al(i, k=k, e=e, t0=t0):
            on = 1. if COMBOS[i][k] == e else 0.
            return [(0, 0.), (t0, on)] if t0 > 0 else [(0, on)]
        GR.append((0, 1 + k, 172., 118., sy(x), sz(690.), bgr(*col), al))
    GR.append((1, 1 + k, 48., 48., sy(x - 50.), sz(690.), None,
               (lambda i, t0=t0: [(0, 0.), (t0, 1.)] if t0 > 0 else [(0, 1.)])))
modelo('Resultados', ['war3mapImported\\SupCaja.blp', 'ReplaceableTextures\\CommandButtons\\BTNDefend.blp'],
       [(0, 0), (1, 1)], GR, [hueso_r(k) for k in range(4)], SECS_R, 62000)
