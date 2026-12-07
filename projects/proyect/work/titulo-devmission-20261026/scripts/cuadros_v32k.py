#!/usr/bin/env python3
"""v32k (05/12/2026): como v32g con los cuadros pequeños arriba (Leon: «la misiones y madiciones deberian ir arriba
a la ezquina derecha ... la animacion de los cuadros de armas ya lo mandarian arriba a la ezquina izquierda»): misiones
en y 75 / 147 (x 1740), maldiciones desde y 215 cada 62, armas en columna desde y 64 cada 44 (x 150).
v32g (05/12/2026): cuadros de misión y de armas MVP en un modelo cada uno, con sus animaciones dentro.

Leon: "los cuadros de mision ahora seran una sola unidad de textura, tendra dentro su animacion cuando se hacen grandes
... y regresaran a su posicion ... en el mismo cuadro modelo ... un poco debajo los cuadros de maldicion"; "con las armas
ahora, tambien sera una unidad ... los 3 cuadros, tanto al mostrarse en linea recta y otra animacion al apilarse en una
columna a ir a la izquierda, sin unidad icono de arma".
Hasta v32f: 3 cuadros + 2 iconos de misión, 6 cuadros + 6 iconos de maldición, 3 cuadros + 6 iconos de armas por jugador
(26 unidades), movidos y escalados desde Mis_Hud cada paso. Aquí 2 unidades fijas en el centro de la pantalla; el
recorrido (0,6 s, curva 3e²-2e³ como MisC_F/ArmK_F) va grabado en los huesos.

Espacio del billboard (como JefePresFondo): x hacia la cámara, y derecha, z arriba; 1 unidad = 1 px horizontal, en
vertical ×KV. En el juego: escala 0,544/718,18930543 × 412 en (961, 432,323669) a profundidad 412.

MisCuadro.mdl, secuencias (índice = SetUnitAnimationByIndex):
  0-5   grande, pose p (0 arriba-centro y 335, 1 con premio y 120) × color c de la wave (0 amarilla, 1 cumplida, 2 fracasada)
  6-11  grande -> pequeño (6 + 3p + c)      12-17 pequeño -> grande (12 + 3p + c)   (0,6 s y se queda quieto hasta 1 s)
  18-38 pequeño con n maldiciones (18 + 7c + n, n 0..6)
ArmCuadro.mdl: 0-1 en fila (2 o 3 cuadros), 2-3 fila -> columna, 4-5 columna -> fila, 6-7 columna (índice + 1 con 3).
Uso: cuadros_v32g.py DIR_SALIDA
"""
import sys
from pathlib import Path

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


def suave(u):
    u = min(1., max(0., u))
    return u * u * (3. - 2. * u)


def bgr(r, g, b):
    return (b / 255., g / 255., r / 255.)


YMAX, ZMAX = 1100., 600.
R = (YMAX ** 2 + ZMAX ** 2) ** 0.5
EXT = '\tMinimumExtent { -1, %s, %s },\n\tMaximumExtent { 1, %s, %s },\n\tBoundsRadius %s,\n' % (
    f(-YMAX), f(-ZMAX), f(YMAX), f(ZMAX), f(R))
PASO = 2000          # cada secuencia empieza en i * PASO
QUIETA = 100         # largo de las secuencias quietas (en bucle)
MUEVE, LARGO = 600, 1000


def modelo(nombre, texturas, materiales, geos, huesos, secs):
    """geos: (material, hueso, ancho, alto, centro_y, centro_z, color o None, alfa(i_sec) -> 0/1)
    huesos: (pivote_y, pivote_z, pose(i_sec, t_ms) -> (dy, dz, escala)) — hijos del billboard.
    secs: (nombre, móvil)"""
    o = ['// Dev Mission v32k: %s (scripts/cuadros_v32k.py).\n' % nombre,
         'Version {\n\tFormatVersion 800,\n}\n',
         'Model "%s" {\n\tNumGeosets %d,\n\tNumGeosetAnims %d,\n\tNumBones %d,\n\tBlendTime 0,\n' % (
             nombre, len(geos), len(geos), len(huesos) + 1), EXT, '}\n',
         'Sequences %d {\n' % len(secs)]
    for i, (sn, mov) in enumerate(secs):
        fin = i * PASO + (LARGO if mov else QUIETA)
        o.append('\tAnim "%s" {\n\t\tInterval { %d, %d },\n' % (sn, i * PASO, fin))
        if mov:
            o.append('\t\tNonLooping,\n')
        o.append(EXT.replace('\t', '\t\t'))
        o.append('\t}\n')
    o.append('}\nTextures %d {\n' % len(texturas))
    for t in texturas:
        if t is None:
            o.append('\tBitmap {\n\t\tImage "",\n\t\tReplaceableId 31,\n\t}\n')
        else:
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
        for i in range(len(secs)):
            a = alfa(i)
            keys += [(i * PASO, a), (i * PASO + LARGO, a)]
        o.append('GeosetAnim {\n\tAlpha %d {\n\t\tDontInterp,\n' % len(keys))
        o += ['\t\t%d: %s,\n' % (t, f(a)) for t, a in keys]
        o.append('\t}\n')
        if col:
            o.append('\tstatic Color { %s, %s, %s },\n' % tuple(f(c) for c in col))
        o.append('\tGeosetId %d,\n}\n' % g)
    o.append('Bone "bone_root" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n\tBillboarded,\n}\n')
    for k, (py, pz, pose) in enumerate(huesos):
        tr, es = [], []
        for i, (_, mov) in enumerate(secs):
            ts = list(range(0, MUEVE + 1, 50)) + [LARGO] if mov else [0, QUIETA]
            for t in ts:
                dy, dz, e = pose(i, min(t, MUEVE))
                tr.append((i * PASO + t, (0., dy, dz)))
                es.append((i * PASO + t, (e, e, e)))
        o.append('Bone "cuadro%d" {\n\tObjectId %d,\n\tParent 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n'
                 % (k, k + 1))
        o.append('\tTranslation %d {\n\t\tLinear,\n' % len(tr))
        o += ['\t\t%d: { %s, %s, %s },\n' % (t, f(x), f(y), f(z)) for t, (x, y, z) in tr]
        o.append('\t}\n\tScaling %d {\n\t\tLinear,\n' % len(es))
        o += ['\t\t%d: { %s, %s, %s },\n' % (t, f(x), f(y), f(z)) for t, (x, y, z) in es]
        o.append('\t}\n}\n')
    o.append('PivotPoints %d {\n\t{ 0, 0, 0 },\n' % (len(huesos) + 1))
    o += ['\t{ 0, %s, %s },\n' % (f(py), f(pz)) for py, pz, _ in huesos]
    o.append('}\n')
    (OUT / (nombre + '.mdl')).write_text(''.join(o), encoding='ascii', newline='\r\n')
    print('%s: %d geosets, %d secuencias' % (nombre, len(geos), len(secs)))


CAJA = 'war3mapImported\\SupCaja.blp'

# ---------------- misiones ----------------
SECS_M = []
for p in range(2):
    for c in range(3):
        SECS_M.append(('grande%d%d' % (p, c), False))
for p in range(2):
    for c in range(3):
        SECS_M.append(('achica%d%d' % (p, c), True))
for p in range(2):
    for c in range(3):
        SECS_M.append(('agranda%d%d' % (p, c), True))
for c in range(3):
    for n in range(7):
        SECS_M.append(('chico%d%d' % (c, n), False))
assert len(SECS_M) == 39


def sec_m(i):
    """-> (tipo, pose, color, maldiciones)"""
    if i < 6:
        return 'grande', i // 3, i % 3, 0
    if i < 12:
        return 'achica', (i - 6) // 3, (i - 6) % 3, 0
    if i < 18:
        return 'agranda', (i - 12) // 3, (i - 12) % 3, 0
    return 'chico', 0, (i - 18) // 7, (i - 18) % 7


def pose_m(k):
    bx = 640. if k == 0 else 1280.
    sx, sy_ = 1740., 75. + 72. * k

    def pose(i, t):
        tipo, p, _, _ = sec_m(i)
        by = 120. if p == 1 else 335.
        e = {'grande': 0., 'chico': 1., 'achica': suave(t / MUEVE), 'agranda': 1. - suave(t / MUEVE)}[tipo]
        cx, cy = bx + (sx - bx) * e, by + (sy_ - by) * e
        return sy(cx) - sy(bx), sz(cy) - sz(335.), 1. - 0.5 * e
    return sy(bx), sz(335.), pose


siempre = lambda i: 1.
G = [(0, 1, 600., 130., sy(640.), sz(335.), bgr(140, 200, 255), siempre),
     (1, 1, 64., 64., sy(640. - 255.), sz(335.), None, siempre)]
for c, col in enumerate([(255, 215, 120), (130, 255, 130), (255, 100, 100)]):
    G.append((0, 2, 600., 130., sy(1280.), sz(335.), bgr(*col), lambda i, c=c: 1. if sec_m(i)[2] == c else 0.))
G.append((2, 2, 64., 64., sy(1280. - 255.), sz(335.), None, siempre))
for n in range(6):
    y = 215. + 62. * n
    ver = lambda i, n=n: 1. if sec_m(i)[0] == 'chico' and sec_m(i)[3] > n else 0.
    G.append((0, 0, 270., 58.5, sy(1740.), sz(y), bgr(255, 120, 120), ver))
    G.append((3, 0, 40., 40., sy(1740. - 112.), sz(y), None, ver))
OUT.mkdir(parents=True, exist_ok=True)
modelo('MisCuadro', [CAJA, 'ReplaceableTextures\\CommandButtons\\BTNEnchantedGemstone.blp', None,
                     'ReplaceableTextures\\CommandButtons\\BTNCurse.blp'],
       [(0, 0), (1, 1), (2, 1), (3, 1)], G, [pose_m(0), pose_m(1)], SECS_M)

# ---------------- armas MVP ----------------
SECS_A = [('fila2', False), ('fila3', False), ('apila2', True), ('apila3', True), ('desapila2', True),
          ('desapila3', True), ('columna2', False), ('columna3', False)]


def pose_a(k):
    def fila_x(tres):
        return 960. + (k - 1) * 380. if tres else 960. + (k - 0.5) * 380.
    px0 = fila_x(True)

    def pose(i, t):
        tipo, tres = i // 2, i % 2 == 1
        e = [0., suave(t / MUEVE), 1. - suave(t / MUEVE), 1.][tipo]
        bx = fila_x(tres)
        cx, cy = bx + (150. - bx) * e, 480. + (64. + 44. * k - 480.) * e
        return sy(cx) - sy(px0), sz(cy) - sz(480.), 1. - 0.3 * e
    return sy(px0), sz(480.), pose


GA = []
for k, col in enumerate([(255, 205, 80), (230, 230, 230), (150, 150, 150)]):
    GA.append((0, 1 + k, 360., 60., sy(960. + (k - 1) * 380.), sz(480.), bgr(*col),
               (lambda i: 1. if i % 2 == 1 else 0.) if k == 2 else siempre))
modelo('ArmCuadro', [CAJA], [(0, 0)], GA, [pose_a(k) for k in range(3)], SECS_A)
