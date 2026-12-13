#!/usr/bin/env python3
"""v33t (07/12/2026), sobre v33r: el panel sube por encima de la consola (que tapa desde ~828), el cuadro de la
izquierda pasa a nombre y retrato animado (con fondo oscuro; el marco va en el j) como el de Dark Carnival.
v33r: selección de personaje con la cámara horizontal (Leon, a partir de la selección de Dark Carnival:
iconos abajo, personajes en el escenario, logo a la derecha, cuadro de datos a la izquierda con el diseño de los
cuadros de misión). Genera los modelos y texturas de la pantalla:

- SelPantalla.mdl: toda la interfaz fija en un modelo con billboard, en píxeles de la maqueta 1920×1080 a 1 unidad =
  1 píxel con la escala (0.544 / 718.18930543) × 150 (la unidad va a 150 delante del ojo, centrada en 961, 432.323669):
  cuadro de datos a la izquierda, panel de abajo con las 10 celdas (9 personajes y Azar) y el botón LISTO, placa del
  reloj arriba y el logo de Dev Mission arriba a la derecha. Cajas con SupCaja.blp (la de los cuadros de misión).
- SelFondo.mdl: telón detrás de los personajes (billboard, a 1600; textura SelFondo.blp de pliegues).
- SelSuelo.mdl / SelPedestal.mdl: suelo oscuro del escenario y aro de luz bajo cada personaje (planos, mirando a +Z).
- SelHitCelda.mdl / SelHitListo.mdl: placas de clic verticales (plano XZ, mirando a -Y) con TitleHit.blp, la altura
  metida en el modelo (laboratorio LabCamara-vacio2: responden con la cámara horizontal).
Las posiciones de las celdas y del botón se repiten en el j (scripts/v33t.py: Sel_CeldaPX, 755, 1430).
Uso: seleccion_v33t.py DIR_SALIDA
"""
import math
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
KX = 0.544 / 718.18930543
KZ = 0.302 / 387.73819261
KV = KZ / KX
CX, CY = 961., 432.323669
R_UI = 150.
OJO = 117.            # altura del ojo sobre el suelo (ZOFFSET)
CELDA_PY, LISTO_PX = 755., 1430.
RET_PX, RET_PY = 215., 320.   # centro del retrato (en el j: Sel_Retrato)


def celda_px(k):
    return 447. + 92. * k


def f(x):
    s = '%.4f' % x
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def bgr(r, g, b):
    return (b / 255., g / 255., r / 255.)


def cabecera(nombre, ngeo, ext, nhuesos=1):
    return ['// Dev Mission v33t: %s (scripts/seleccion_v33t.py).\n' % nombre,
            'Version {\n\tFormatVersion 800,\n}\n',
            'Model "%s" {\n\tNumGeosets %d,\n\tNumGeosetAnims %d,\n\tNumBones %d,\n\tBlendTime 0,\n' % (
                nombre, ngeo, ngeo, nhuesos), ext, '}\n',
            'Sequences 1 {\n\tAnim "Stand" {\n\t\tInterval { 0, 1000 },\n' + ext.replace('\t', '\t\t') + '\t}\n}\n']


def extent(a, b, c):
    r = (a * a + b * b + c * c) ** 0.5
    return '\tMinimumExtent { %s, %s, %s },\n\tMaximumExtent { %s, %s, %s },\n\tBoundsRadius %s,\n' % (
        f(-a), f(-b), f(-c), f(a), f(b), f(c), f(r))


def modelo(nombre, texturas, materiales, quads, billboard, ext):
    """quads: (material, [4 vértices], normal, color o None). materiales: (textura, prioridad, filtro, dos caras)."""
    o = cabecera(nombre, len(quads), ext)
    o.append('Textures %d {\n' % len(texturas))
    o += ['\tBitmap {\n\t\tImage "%s",\n\t}\n' % t for t in texturas]
    o.append('}\nMaterials %d {\n' % len(materiales))
    for tex, pr, filtro, dos in materiales:
        o.append('\tMaterial {\n\t\tPriorityPlane %d,\n\t\tLayer {\n\t\t\tFilterMode %s,\n\t\t\tUnshaded,\n%s'
                 '\t\t\tUnfogged,\n\t\t\tstatic TextureID %d,\n\t\t}\n\t}\n' % (
                     pr, filtro, '\t\t\tTwoSided,\n' if dos else '', tex))
    o.append('}\n')
    for m, v, n, _ in quads:
        o.append('Geoset {\n\tVertices 4 {\n' + ''.join('\t\t{ %s, %s, %s },\n' % tuple(map(f, p)) for p in v) + '\t}\n')
        o.append('\tNormals 4 {\n' + ('\t\t{ %s, %s, %s },\n' % tuple(map(f, n))) * 4 + '\t}\n')
        o.append('\tTVertices 4 {\n\t\t{ 0, 0 },\n\t\t{ 0, 1 },\n\t\t{ 1, 1 },\n\t\t{ 1, 0 },\n\t}\n')
        o.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
        o.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 3, 0, 1, 1, 2, 3 },\n\t\t}\n\t}\n')
        o.append('\tGroups 1 1 {\n\t\tMatrices { 0 },\n\t}\n')
        o.append(ext + '\tAnim {\n' + ext.replace('\t', '\t\t') + '\t}\n')
        o.append('\tMaterialID %d,\n\tSelectionGroup 0,\n}\n' % m)
    for g, (_, _, _, col) in enumerate(quads):
        o.append('GeosetAnim {\n\tstatic Alpha 1,\n')
        if col:
            o.append('\tstatic Color { %s, %s, %s },\n' % tuple(f(c) for c in col))
        o.append('\tGeosetId %d,\n}\n' % g)
    o.append('Bone "bone_root" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n%s}\n' % (
        '\tBillboarded,\n' if billboard else ''))
    o.append('PivotPoints 1 {\n\t{ 0, 0, 0 },\n}\n')
    (OUT / (nombre + '.mdl')).write_text(''.join(o), encoding='ascii', newline='\r\n')
    print('%s: %d cuadros' % (nombre, len(quads)))


def pantalla(px, py, w, h):
    """Cuadro de pantalla (billboard: X hacia la cámara, Y a la derecha, Z arriba) en píxeles de la maqueta."""
    cy, cz, hw, hh = px - CX, (CY - py) * KV, w / 2., h * KV / 2.
    return [(0, cy - hw, cz + hh), (0, cy - hw, cz - hh), (0, cy + hw, cz - hh), (0, cy + hw, cz + hh)]


AZUL = bgr(140, 200, 255)
VERDE = bgr(120, 255, 150)
TEX = ['war3mapImported\\SupCaja.blp', 'war3mapImported\\CellFrame.blp', 'war3mapImported\\ModeLogo.blp',
       'ReplaceableTextures\\CommandButtons\\BTNTauren.blp',
       'ReplaceableTextures\\CommandButtons\\BTNHeroTaurenChieftain.blp',
       'ReplaceableTextures\\CommandButtons\\BTNHeroBloodElfPrince.blp',
       'ReplaceableTextures\\CommandButtons\\BTNMarkOfFire.blp', 'war3mapImported\\BTNInvoker.blp',
       'war3mapImported\\BTNSoldado.blp', 'ReplaceableTextures\\CommandButtons\\BTNDireWolf.blp',
       'ReplaceableTextures\\CommandButtons\\BTNPenguin.blp', 'ReplaceableTextures\\CommandButtons\\BTNBanshee.blp',
       'ReplaceableTextures\\CommandButtons\\BTNSelectHeroOn.blp', 'war3mapImported\\PortraitDark.blp']
MAT = [(0, 0, 'Blend', False), (1, 2, 'Blend', False), (2, 1, 'Blend', False)]
MAT += [(3 + k, 1, 'Blend', False) for k in range(10)]
MAT += [(13, 1, 'Blend', False)]
N = (1, 0, 0)
Q = [(0, pantalla(215., 330., 360., 420.), N, AZUL),          # cuadro del personaje
     (13, pantalla(RET_PX, RET_PY, 300., 226.), N, None),     # fondo del retrato
     (0, pantalla(961., 735., 1200., 150.), N, AZUL),         # panel de abajo
     (0, pantalla(961., 70., 220., 70.), N, AZUL),            # placa del reloj
     (0, pantalla(LISTO_PX, CELDA_PY, 170., 64.), N, VERDE),   # botón LISTO
     (2, pantalla(1700., 150., 420., 210.), N, None)]         # logo
for k in range(10):
    Q.append((3 + k, pantalla(celda_px(k), CELDA_PY, 64., 64.), N, None))
    Q.append((1, pantalla(celda_px(k), CELDA_PY, 80., 80.), N, None))
modelo('SelPantalla', TEX, MAT, Q, True, extent(1, 1100, 700))

# Telón: 2400 × 1400 px a 1600 (cubre la vista con holgura).
modelo('SelFondo', ['war3mapImported\\SelFondo.blp'], [(0, 0, 'None', False)],
       [(0, pantalla(CX, CY, 2400., 1400.), N, None)], True, extent(1, 1300, 800))

# Suelo: 2800 × 1600 (mundo) a 1 sobre el terreno; aro de luz de radio 95 a 2.
w, d = 1400., 800.
modelo('SelSuelo', ['war3mapImported\\SelSuelo.blp'], [(0, 0, 'None', False)],
       [(0, [(-w, d, 1), (-w, -d, 1), (w, -d, 1), (w, d, 1)], (0, 0, 1), None)], False, extent(w, d, 2))
r = 75.
modelo('SelPedestal', ['war3mapImported\\SelPedestal.blp'], [(0, 0, 'Additive', False)],
       [(0, [(-r, r, 2), (-r, -r, 2), (r, -r, 2), (r, r, 2)], (0, 0, 1), None)], False, extent(r, r, 3))


def placa(nombre, wpx, hpx, py):
    """Placa de clic vertical a R_UI delante del ojo: ancho/alto en píxeles, centro a la altura de py."""
    hw, hh = wpx * KX * R_UI / 2., hpx * KZ * R_UI / 2.
    zc = OJO + (CY - py) * KZ * R_UI
    v = [(-hw, 0, zc + hh), (-hw, 0, zc - hh), (hw, 0, zc - hh), (hw, 0, zc + hh)]
    modelo(nombre, ['war3mapImported\\TitleHit.blp'], [(0, 0, 'Blend', True)], [(0, v, (0, -1, 0), None)], False,
           extent(hw, 1, zc + hh))


placa('SelHitCelda', 84., 84., CELDA_PY)
placa('SelHitListo', 170., 64., CELDA_PY)


# Texturas (BLP1 JPEG con mipmaps).
def textura(nombre, tam, fn):
    im = Image.new('RGBA', (tam, tam))
    px = im.load()
    for y in range(tam):
        for x in range(tam):
            px[x, y] = tuple(max(0, min(255, int(round(c)))) for c in fn(x / (tam - 1.), y / (tam - 1.)))
    (OUT / (nombre + '.blp')).write_bytes(blp_jpeg(im, 90))
    im.save(OUT / (nombre + '.png'))
    print('%s.blp %d×%d' % (nombre, tam, tam))


def fondo(u, v):
    plieg = 0.5 + 0.5 * math.sin(2 * math.pi * 24 * u)
    luz = 0.45 + 0.55 * plieg ** 0.8
    alto = 0.35 + 0.65 * math.sin(math.pi * min(1., v * 1.15)) ** 0.6     # más oscuro arriba y abajo
    foco = 1. + 0.5 * max(0., 1. - abs(u - 0.5) / 0.35)                 # algo más de luz en el centro
    k = luz * alto * foco
    return (78 * k, 22 * k, 92 * k, 255)


def suelo(u, v):
    dx, dy = (u - 0.5) / 0.5, (v - 0.55) / 0.45
    k = max(0., 1. - (dx * dx * 0.6 + dy * dy)) ** 1.5
    return (14 + 30 * k, 8 + 12 * k, 22 + 40 * k, 255)


def pedestal(u, v):
    d = ((u - 0.5) ** 2 + (v - 0.5) ** 2) ** 0.5 / 0.5
    aro = math.exp(-((d - 0.82) / 0.07) ** 2)
    dentro = max(0., 1. - d) * 0.35
    k = min(1., aro + dentro) if d < 1. else 0.
    return (230 * k, 170 * k, 255 * k, 255)


textura('SelFondo', 256, fondo)
textura('SelSuelo', 128, suelo)
textura('SelPedestal', 128, pedestal)
