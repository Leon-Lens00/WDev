#!/usr/bin/env python3
"""v32n (06/12/2026): como v32i sin los 5 rayos (Leon: "quitemos los rayos del modelo"): 31 geosets, 5
texturas, 4 materiales. La ráfaga JefeRafaga baja a 256x32 en archivos_v32n.py (misma forma, mismas UV).

v32i (05/12/2026): como jefe_fondo_v26t.py, con el WARNING arriba al centro (961, 110) y la franja quieta abajo
(961, 655), detrás de los nombres en texto de los dos jefes (Leon: "el warning ira arriba al centro ... y debajo en
textag sus nombres").

v26t (27/11/2026): fondo de la presentación del jefe en un solo modelo (JefePresFondo.mdl).

Leon: "las rafagas y fondo y otros detalles debe ser un solo modelo unidad en lugar de estar compuesto de varias,
unidades en las letras y modelo de boss que eso si diferentes unidades ya que cambia en cada presentacion".
Hasta v26s eran 36 unidades por jugador animadas desde JefePres_Poner. Aquí son 36 geosets de un modelo con la misma
animación grabada en su única secuencia "Stand" (0..3400 ms; el código la quita a los 3,35 s):
- fondo JefeOscuro 2000×900 en (961, 432), Blend, alfa 205/255 con la entrada/salida de 0,15 s (0..0,15 y 3,18..3,33);
- 28 ráfagas JefeRafaga (L × L/10), Additive, hacia la derecha a velocidad fija y vuelta por la izquierda
  (x = (x0 + v·t) mod 2920 − 500), brillo b/255 con la misma entrada/salida; L, x0, y, v y b sorteados aquí con semilla
  fija (antes en cada presentación, en los mismos rangos);
- franja JefeBarra 1210×110, Additive 0,85 entre 0,50 y 3,28 s, con el recorrido del nombre (+50 px);
- 5 rayos JefeRayo1..5 420×840 en (895, 432), Additive, cuadro a cuadro como antes;
- WARNING JefeAviso 848×106 en (636, 283), Blend, entra en 0,10 s y sale con el resto.
Orden de dibujo dentro del modelo por PriorityPlane: fondo, ráfagas, franja, rayos, WARNING.
Espacio del billboard (como TitleDummy*.mdl): x hacia la cámara, y derecha, z arriba. 1 unidad = 1 px horizontal; en
vertical ×(0,302/387,73819261)/(0,544/718,18930543) (las proporciones de JefePres_Foto). En el juego la unidad va con
escala 0,544/718,18930543 × 380 en (961, 432,323669) a profundidad 380 (HealthBars__Place).
Uso: jefe_fondo_v26t.py SALIDA.mdl
"""
import random
import sys
from pathlib import Path

KV = (0.302 / 387.73819261) / (0.544 / 718.18930543)
CX, CY = 961., 432.323669
FIN = 3400


def sy(px):
    return px - CX


def sz(py):
    return (CY - py) * KV


def frena(u):
    u = 1. - min(1., max(0., u))
    return 1. - u * u * u


def acelera(u):
    u = min(1., max(0., u))
    return u * u


def vis(t):
    fin = max(0., min(1., (3.33 - t) / 0.15))
    return min(min(1., t / 0.15), fin)


def f(x):
    s = '%.4f' % x
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


TEX = ['JefeOscuro', 'JefeRafaga', 'JefeBarra', 'JefeAviso']
# material: (textura, filtro, prioridad)
MAT = [(0, 'Blend', 0), (1, 'Additive', 1), (2, 'Additive', 2), (3, 'Blend', 4)]

rnd = random.Random(2611)
RAF = []
for k in range(28):
    RAF.append(dict(L=rnd.uniform(300., 1000.), x0=rnd.uniform(0., 2920.), y=rnd.uniform(10., 850.),
                    v=rnd.uniform(2800., 4800.), b=rnd.uniform(110., 230.)))


def tramo_vis(escala):
    return [(0, 0.), (150, escala), (3180, escala), (3330, 0.), (FIN, 0.)]


def rafaga_tras(r):
    keys = []
    t = 0.
    x = (r['x0']) % 2920.
    keys.append((0, x - 500.))
    while True:
        dt = (2920. - x) / r['v']           # hasta salir por la derecha
        if t + dt >= FIN / 1000.:
            keys.append((FIN, x + r['v'] * (FIN / 1000. - t) - 500.))
            break
        t += dt
        ms = t * 1000.
        keys.append((ms - 1., 2420.))
        keys.append((ms, -500.))
        x = 0.
    return [(int(round(ms)), (0., sy(px), sz(r['y']))) for ms, px in keys]


def nombre_x(t):
    if t < 2.98:
        return -560. + 1074. * frena((t - 0.50) / 0.15) + 25. * max(0., t - 0.65)
    return 572.25 - 1132.25 * acelera((t - 2.98) / 0.30)


def franja_tras():
    # v32i: quieta en el centro, a la altura de los nombres.
    return [(0, (0., sy(961.), sz(655.))), (FIN, (0., sy(961.), sz(655.)))]


def rayo_alfa(k):
    # r = 1..5 como en JefePres_Poner; el 5 aparece dos veces (1,033..1,10 y 1,30..1,50 apagándose).
    tramos = {1: [(700, 800)], 2: [(800, 900)], 3: [(900, 1033)], 4: [(1200, 1300)], 5: [(1033, 1100)]}[k]
    keys = [(0, 0.)]
    for a, b in tramos:
        keys += [(a - 1, 0.), (a, 1.), (b - 1, 1.), (b, 0.)]
    if k == 5:
        keys += [(1299, 0.), (1300, 1.), (1500, 0.)]
    keys.append((FIN, 0.))
    return keys


def aviso_alfa():
    return [(0, 0.), (100, 1.), (3180, 1.), (3330, 0.), (FIN, 0.)]


def franja_alfa():
    return [(0, 0.), (499, 0.), (500, 0.85), (3279, 0.85), (3280, 0.), (FIN, 0.)]


# geosets: (material, bone, ancho px, alto px, centro y, centro z, alfa, color)
G = []
G.append((0, 0, 2000., 900., sy(961.), sz(432.), tramo_vis(205. / 255.), False))
for i, r in enumerate(RAF):
    G.append((1, 1 + i, r['L'], r['L'] / 10., 0., 0., tramo_vis(r['b'] / 255.), True))
G.append((2, 29, 1210., 110., 0., 0., franja_alfa(), True))
G.append((3, 0, 848., 106., sy(961.), sz(110.), aviso_alfa(), False))
assert len(G) == 31

YMAX = max(2420. + 500. - CX, CX + 500.) + 600.
ZMAX = 900. * KV
R = (YMAX ** 2 + ZMAX ** 2) ** 0.5
EXT = '\tMinimumExtent { -1, %s, %s },\n\tMaximumExtent { 1, %s, %s },\n\tBoundsRadius %s,\n' % (
    f(-YMAX), f(-ZMAX), f(YMAX), f(ZMAX), f(R))

o = ['// Dev Mission v32n: fondo de la presentacion del jefe (scripts/jefe_fondo_v32n.py).\n',
     'Version {\n\tFormatVersion 800,\n}\n',
     'Model "JefePresFondo" {\n\tNumGeosets %d,\n\tNumGeosetAnims %d,\n\tNumBones 30,\n\tBlendTime 0,\n' % (len(G), len(G)),
     EXT, '}\n',
     'Sequences 1 {\n\tAnim "Stand" {\n\t\tInterval { 0, %d },\n\t\tNonLooping,\n' % FIN,
     EXT.replace('\t', '\t\t', 3).replace('\n\t', '\n\t\t'), '\t}\n}\n']
o.append('Textures %d {\n' % len(TEX))
for t in TEX:
    o.append('\tBitmap {\n\t\tImage "war3mapImported\\%s.blp",\n\t}\n' % t)
o.append('}\nMaterials %d {\n' % len(MAT))
for tex, fm, pr in MAT:
    o.append('\tMaterial {\n\t\tPriorityPlane %d,\n\t\tLayer {\n\t\t\tFilterMode %s,\n\t\t\tUnshaded,\n'
             '\t\t\tUnfogged,\n\t\t\tstatic TextureID %d,\n\t\t}\n\t}\n' % (pr, fm, tex))
o.append('}\n')
for m, b, w, h, cy, cz, _, _ in G:
    hw, hh = w / 2., h * KV / 2.
    v = [(cy - hw, cz + hh), (cy - hw, cz - hh), (cy + hw, cz - hh), (cy + hw, cz + hh)]
    o.append('Geoset {\n\tVertices 4 {\n' + ''.join('\t\t{ 0, %s, %s },\n' % (f(a), f(c)) for a, c in v) + '\t}\n')
    o.append('\tNormals 4 {\n' + '\t\t{ 1, 0, 0 },\n' * 4 + '\t}\n')
    o.append('\tTVertices 4 {\n\t\t{ 0, 0 },\n\t\t{ 0, 1 },\n\t\t{ 1, 1 },\n\t\t{ 1, 0 },\n\t}\n')
    o.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
    o.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 3, 0, 1, 1, 2, 3 },\n\t\t}\n\t}\n')
    o.append('\tGroups 1 1 {\n\t\tMatrices { %d },\n\t}\n' % b)
    lo_y, hi_y = (-YMAX, YMAX) if b else (min(p[0] for p in v), max(p[0] for p in v))
    lo_z, hi_z = (-ZMAX, ZMAX) if b else (min(p[1] for p in v), max(p[1] for p in v))
    br = (max(abs(lo_y), abs(hi_y)) ** 2 + max(abs(lo_z), abs(hi_z)) ** 2) ** 0.5
    ge = '\tMinimumExtent { 0, %s, %s },\n\tMaximumExtent { 0, %s, %s },\n\tBoundsRadius %s,\n' % (
        f(lo_y), f(lo_z), f(hi_y), f(hi_z), f(br))
    o.append(ge + '\tAnim {\n' + ge.replace('\t', '\t\t') + '\t}\n')
    o.append('\tMaterialID %d,\n\tSelectionGroup 0,\n}\n' % m)
for g, (_, _, _, _, _, _, al, col) in enumerate(G):
    o.append('GeosetAnim {\n\tAlpha %d {\n\t\tLinear,\n' % len(al))
    o += ['\t\t%s: %s,\n' % (f(t), f(a)) for t, a in al]
    o.append('\t}\n')
    if col:
        o.append('\tColor %d {\n\t\tLinear,\n' % len(al))
        o += ['\t\t%s: { %s, %s, %s },\n' % (f(t), f(a), f(a), f(a)) for t, a in al]
        o.append('\t}\n')
    o.append('\tGeosetId %d,\n}\n' % g)
gs_hueso = {}
for g, (_, b, *_r) in enumerate(G):
    gs_hueso.setdefault(b, []).append(g)
o.append('Bone "bone_root" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n\tBillboarded,\n}\n')
tras = [rafaga_tras(r) for r in RAF] + [franja_tras()]
for i, keys in enumerate(tras):
    b = i + 1
    o.append('Bone "%s" {\n\tObjectId %d,\n\tParent 0,\n\tGeosetId %d,\n\tGeosetAnimId None,\n\tTranslation %d {\n'
             '\t\tLinear,\n' % ('rafaga%d' % i if i < 28 else 'franja', b, gs_hueso[b][0], len(keys)))
    o += ['\t\t%s: { %s, %s, %s },\n' % (f(t), f(x), f(y), f(z)) for t, (x, y, z) in keys]
    o.append('\t}\n}\n')
o.append('PivotPoints 30 {\n' + '\t{ 0, 0, 0 },\n' * 30 + '}\n')
Path(sys.argv[1]).write_text(''.join(o), encoding='ascii', newline='\r\n')
print('JefePresFondo: %d geosets, 30 huesos' % len(G))
