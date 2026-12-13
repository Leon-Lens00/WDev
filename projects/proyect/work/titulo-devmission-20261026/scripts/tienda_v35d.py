#!/usr/bin/env python3
"""v35d (09/12/2026), sobre tienda_v35c.py: v35c (placas con alfa 0,02 de GeosetAnim) seguía sin clics fiables y con
parpadeo en PARÁMETROS/ENEMIGOS; en v35b-pistas (alfa 0,35, White.blp, también en las placas de los hexágonos) ni lo
uno ni lo otro. Hipótesis: el juego no cuenta como visible (ni para el clic ni para el orden) lo que tiene alfa 0 o
casi 0. Las placas vuelven a TitleHit.blp con alfa 1 en el GeosetAnim, y TitleHit.blp se rehace blanco con alfa 3/255
en la textura (antes 0): mismo trato para las placas de la tienda y de los hexágonos, invisibles a la vista.
v35c, sobre tienda_v35b.py: las placas de clic de la tienda como en v35b-pistas (Textures\\White.blp),
negras y con alfa 0,02 en lugar de TitleHit.blp (alfa 0 en todos los píxeles): con las placas de v35b-pistas los iconos
se elegían bien y no había parpadeo; con TitleHit, no (v35b). Las de los hexágonos no cambian.
v35b, sobre tienda_v35a.py: sin NoDepthSet (los cuadros parpadeaban) y cada capa a su propia
profundidad (X hacia la cámara): fondo -20, marcos de paneles/bandas/pestañas 0, marcos de huecos y del icono grande
+8; en el botón, icono +4 y su marco +8. Con el argumento «pistas», las placas de clic se ven: las de la tienda en rojo
y las de los hexágonos (copias de v34k-modelos/MenHit*.mdl) en verde, con Textures\\White.blp y alfa 0,35.
v35a, sobre tienda_v34z.py: capas translúcidas sin escribir profundidad (NoDepthSet) en paneles,
botón, marco y placas: en la pestaña ENEMIGOS la banda y las pestañas salían apagadas y el marco del elegido dejaba un
hueco oscuro (orden de dibujo entre unidades). Pestañas más estrechas (190, placa 180) en X 200/395/590: la placa de
ENEMIGOS ya no cae sobre la del hexágono 7 (681-831).
v34z, sobre tienda_v34y.py: tres pestañas (la tercera, ENEMIGOS) y TndPanel2.mdl ('utP2'):
cuadro izquierdo con una banda y 36 huecos para las cartas de los enemigos: la rejilla de los huecos de mejora
(8 columnas, X 170 + 118 j) con una fila intermedia (Y 285 + 87,5 r, r 0..4); las filas pares caen sobre las placas de
los huecos (TndHitI*), así ninguna placa se solapa; placas TndHitE0/E1 (76 × 76) para las filas 372,5 y 547,5.
v34y, sobre tienda_v34w.py. Leon (captura de v34x): iconos grises o tapados y bandas de sección a
medias; más mejoras y páginas.
- Fondo opaco de cada caja 6 unidades del modelo por detrás de bordes, bandas y marcos (en v34w estaban en el mismo
  plano y se pisaban).
- Dos paneles, uno por página: TndPanel.mdl ('utP0', página 1: secciones de 4, 2 y 4 iconos) y TndPanel1.mdl
  ('utP1', página 2: 5, 3 y 3), los dos con las pestañas abajo a la izquierda (TABS).
- TndIcono.mdl ('utI0'): TitleDummyBlend con FilterMode None: el icono escribe profundidad y nada de lo que está
  detrás (marcos del panel) se dibuja encima.
- TndHitP.mdl: placa de las pestañas.
Uso: tienda_v35d.py DIR_SALIDA
"""
# (Notas de v34w:)
# v34w (09/12/2026): modelos de la tienda del menú de escenarios (Leon: botón abajo a la derecha; cuadro grande a la
# izquierda con los iconos por secciones; al pulsar uno, cuadro alto a la derecha con el icono en grande, información y
# comprar). Mismo método que seleccion_v34k.py: píxeles de la maqueta 1920×1080, billboard, la unidad centrada en
# (961, 432.323669) a la profundidad r con escala (0.544 / 718.18930543)·r (Sel_Modelo en el j).
# 
# - TndPanel.mdl (unidad 'utP0', a 300, una por jugador): fondo opaco (TndFondo.blp) y cajas SupCaja del cuadro
#   izquierdo (590, 470, 1020 × 600) y derecho (1370, 470, 480 × 600), bandas de las tres secciones, marcos CellFrame
#   de los 14 iconos y del icono grande, y la caja verde de comprar.
# - TndBoton.mdl ('utB0', a 300, la misma para todos): caja dorada con el cofre, abajo a la derecha (1760, 760).
# - TndMarca.mdl ('utM0', a 278): marco dorado aditivo del icono elegido, centrado en el origen (se mueve con Sel_Mover).
# - TndHitI0..2.mdl (96 × 96, filas 285, 460 y 635), TndHitC.mdl (comprar, 280 × 70 a 700), TndHitB.mdl (botón,
#   230 × 76 a 760): placas de clic a 140 del ojo del menú (delante de las de los escenarios, a 150).
# - TndFondo.blp: azul muy oscuro, opaco.
# Las posiciones se repiten en el j (scripts/tienda_ui_v34w.j). Uso: tienda_v34w.py DIR_SALIDA
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
KX = 0.544 / 718.18930543
KZ = 0.302 / 387.73819261
KV = KZ / KX
CX, CY = 961., 432.323669
OJO_MENU = 1117.
R_HIT = 140.
N = (1, 0, 0)

IZQ = (590., 470., 1020., 600.)
DER = (1370., 470., 480., 600.)
FILAS = [285., 460., 635.]
BANDAS = [205., 380., 555.]
SLOTS = [[4, 2, 4], [5, 3, 3]]
TABS = [(200., 735., 190., 46.), (395., 735., 190., 46.), (590., 735., 190., 46.)]
EFILAS = [285. + 87.5 * k for k in range(5)]
ENUM = [8, 8, 8, 8, 4]


def eslot_px(j):
    return 170. + 118. * j

ATRAS = -20.
DELANTE = 8.
PISTAS = len(sys.argv) > 2 and sys.argv[2] == 'pistas'
GRANDE = (1370., 300.)
COMPRA = (1370., 700., 280., 70.)
BOTON = (1760., 760., 230., 76.)


def slot_px(j):
    return 170. + 118. * j


def f(x):
    s = '%.4f' % x
    s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def bgr(r, g, b):
    return (b / 255., g / 255., r / 255.)


def extent(a, b, c):
    r = (a * a + b * b + c * c) ** 0.5
    return '\tMinimumExtent { %s, %s, %s },\n\tMaximumExtent { %s, %s, %s },\n\tBoundsRadius %s,\n' % (
        f(-a), f(-b), f(-c), f(a), f(b), f(c), f(r))


def modelo(nombre, texturas, materiales, quads, billboard, ext):
    """quads: (material, [4 vértices], normal, color o None[, uv]). materiales: (textura, prioridad, filtro, dos caras)."""
    o = ['// Dev Mission v35d: %s (scripts/tienda_v35d.py).\n' % nombre,
         'Version {\n\tFormatVersion 800,\n}\n',
         'Model "%s" {\n\tNumGeosets %d,\n\tNumGeosetAnims %d,\n\tNumBones 1,\n\tBlendTime 0,\n' % (
             nombre, len(quads), len(quads)), ext, '}\n',
         'Sequences 1 {\n\tAnim "Stand" {\n\t\tInterval { 0, 1000 },\n' + ext.replace('\t', '\t\t') + '\t}\n}\n']
    o.append('Textures %d {\n' % len(texturas))
    o += ['\tBitmap {\n\t\tImage "%s",\n\t}\n' % t for t in texturas]
    o.append('}\nMaterials %d {\n' % len(materiales))
    for tex, pr, filtro, dos in materiales:
        o.append('\tMaterial {\n\t\tPriorityPlane %d,\n\t\tLayer {\n\t\t\tFilterMode %s,\n\t\t\tUnshaded,\n%s'
                 '\t\t\tUnfogged,\n%s\t\t\tstatic TextureID %d,\n\t\t}\n\t}\n' % (
                     pr, filtro, '\t\t\tTwoSided,\n' if dos else '',
                     '', tex))
    o.append('}\n')
    for q in quads:
        m, v, n = q[0], q[1], q[2]
        uv = q[4] if len(q) > 4 else (0., 0., 1., 1.)
        o.append('Geoset {\n\tVertices 4 {\n' + ''.join('\t\t{ %s, %s, %s },\n' % tuple(map(f, p)) for p in v) + '\t}\n')
        o.append('\tNormals 4 {\n' + ('\t\t{ %s, %s, %s },\n' % tuple(map(f, n))) * 4 + '\t}\n')
        u0, v0, u1, v1 = map(f, uv)
        o.append('\tTVertices 4 {\n\t\t{ %s, %s },\n\t\t{ %s, %s },\n\t\t{ %s, %s },\n\t\t{ %s, %s },\n\t}\n' % (
            u0, v0, u0, v1, u1, v1, u1, v0))
        o.append('\tVertexGroup {\n' + '\t\t0,\n' * 4 + '\t}\n')
        o.append('\tFaces 1 6 {\n\t\tTriangles {\n\t\t\t{ 3, 0, 1, 1, 2, 3 },\n\t\t}\n\t}\n')
        o.append('\tGroups 1 1 {\n\t\tMatrices { 0 },\n\t}\n')
        o.append(ext + '\tAnim {\n' + ext.replace('\t', '\t\t') + '\t}\n')
        o.append('\tMaterialID %d,\n\tSelectionGroup 0,\n}\n' % m)
    for g, q in enumerate(quads):
        col = q[3]
        o.append('GeosetAnim {\n\tstatic Alpha 1,\n')
        if col:
            o.append('\tstatic Color { %s, %s, %s },\n' % tuple(f(c) for c in col))
        o.append('\tGeosetId %d,\n}\n' % g)
    o.append('Bone "bone_root" {\n\tObjectId 0,\n\tGeosetId Multiple,\n\tGeosetAnimId None,\n%s}\n' % (
        '\tBillboarded,\n' if billboard else ''))
    o.append('PivotPoints 1 {\n\t{ 0, 0, 0 },\n}\n')
    (OUT / (nombre + '.mdl')).write_text(''.join(o), encoding='ascii', newline='\r\n')
    print('%s: %d cuadros' % (nombre, len(quads)))


def pantalla(px, py, w, h, x=0.):
    """Cuadro de pantalla (billboard: X hacia la cámara, Y a la derecha, Z arriba) en píxeles de la maqueta."""
    cy, cz, hw, hh = px - CX, (CY - py) * KV, w / 2., h * KV / 2.
    return [(x, cy - hw, cz + hh), (x, cy - hw, cz - hh), (x, cy + hw, cz - hh), (x, cy + hw, cz + hh)]


def caja9(mat, px, py, w, h, col, tw, th, mt, pxt):
    m = mt * pxt
    xs = [px - w / 2., px - w / 2. + m, px + w / 2. - m, px + w / 2.]
    ys = [py - h / 2., py - h / 2. + m, py + h / 2. - m, py + h / 2.]
    us, vs = [0., mt / tw, 1. - mt / tw, 1.], [0., mt / th, 1. - mt / th, 1.]
    q = []
    for j in range(3):
        for i in range(3):
            q.append((mat, pantalla((xs[i] + xs[i + 1]) / 2., (ys[j] + ys[j + 1]) / 2., xs[i + 1] - xs[i],
                                    ys[j + 1] - ys[j]), N, col, (us[i], vs[j], us[i + 1], vs[j + 1])))
    return q


def sup(px, py, w, h, col):
    return caja9(1, px, py, w, h, col, 512., 64., 8., 2.34)


AZUL = bgr(140, 200, 255)
BANDA = bgr(90, 130, 190)
VERDE = bgr(120, 255, 150)
ORO = bgr(255, 205, 90)

# Panel: fondo opaco algo dentro de cada caja (las esquinas redondeadas de SupCaja quedan por encima).
TEX = ['war3mapImported\\TndFondo.blp', 'war3mapImported\\SupCaja.blp', 'war3mapImported\\CellFrame.blp']
MAT = [(0, 0, 'None', False), (1, 1, 'Blend', False), (2, 2, 'Blend', False)]
for pag, slots in enumerate(SLOTS):
    Q = []
    for px, py, w, h in (IZQ, DER):
        Q.append((0, pantalla(px, py, w - 10., h - 10., ATRAS), N, None))
    for px, py, w, h in (IZQ, DER):
        Q += sup(px, py, w, h, AZUL)
    for y in BANDAS:
        Q += sup(IZQ[0], y, IZQ[2] - 40., 36., BANDA)
    for fila, n in zip(FILAS, slots):
        for j in range(n):
            Q.append((2, pantalla(slot_px(j), fila, 100., 100., DELANTE), N, None))
    for k, (tx, ty, tw, th) in enumerate(TABS):
        Q += sup(tx, ty, tw, th, ORO if k == pag else BANDA)
    Q.append((2, pantalla(GRANDE[0], GRANDE[1], 164., 164., DELANTE), N, None))
    Q += sup(*COMPRA, VERDE)
    modelo('TndPanel' + ('1' if pag else ''), TEX, MAT, Q, True, extent(1, 1100, 700))

# Página 3: cartas de los enemigos.
Q = []
for px, py, w, h in (IZQ, DER):
    Q.append((0, pantalla(px, py, w - 10., h - 10., ATRAS), N, None))
for px, py, w, h in (IZQ, DER):
    Q += sup(px, py, w, h, AZUL)
Q += sup(IZQ[0], BANDAS[0], IZQ[2] - 40., 36., BANDA)
for fila, n in zip(EFILAS, ENUM):
    for j in range(n):
        Q.append((2, pantalla(eslot_px(j), fila, 80., 80., DELANTE), N, None))
for k, (tx, ty, tw, th) in enumerate(TABS):
    Q += sup(tx, ty, tw, th, ORO if k == 2 else BANDA)
Q.append((2, pantalla(GRANDE[0], GRANDE[1], 164., 164., DELANTE), N, None))
modelo('TndPanel2', TEX, MAT, Q, True, extent(1, 1100, 700))

# Botón de la tienda (todos lo ven).
TEXB = ['war3mapImported\\TndFondo.blp', 'war3mapImported\\SupCaja.blp', 'war3mapImported\\CellFrame.blp',
        'ReplaceableTextures\\CommandButtons\\BTNChestOfGold.blp']
MATB = [(0, 0, 'None', False), (1, 1, 'Blend', False), (2, 3, 'Blend', False), (3, 2, 'Blend', False)]
bx, by, bw, bh = BOTON
QB = [(0, pantalla(bx, by, bw - 10., bh - 10., ATRAS), N, None)] + sup(bx, by, bw, bh, ORO)
QB += [(3, pantalla(bx - 78., by, 52., 52., 4.), N, None), (2, pantalla(bx - 78., by, 62., 62., DELANTE), N, None)]
modelo('TndBoton', TEXB, MATB, QB, True, extent(1, 1100, 700))

# Marco del elegido: centrado en el origen (pantalla en CX, CY).
modelo('TndMarca', ['war3mapImported\\CellFrame.blp'], [(0, 0, 'Additive', False)],
       [(0, pantalla(CX, CY, 116., 116.), N, ORO)], True, extent(1, 80, 80))


def placa(nombre, wpx, hpx, py):
    """Placa de clic vertical a R_HIT delante del ojo del menú: ancho/alto en píxeles, centro a la altura de py."""
    hw, hh = wpx * KX * R_HIT / 2., hpx * KZ * R_HIT / 2.
    zc = OJO_MENU + (CY - py) * KZ * R_HIT
    v = [(-hw, 0, zc + hh), (-hw, 0, zc - hh), (hw, 0, zc - hh), (hw, 0, zc + hh)]
    if PISTAS:
        modelo(nombre, ['Textures\\White.blp'], [(0, 0, 'Blend', True)], [(0, v, (0, -1, 0), (0., 0., 1.))], False,
               extent(hw, 1, zc + hh))
        t = (OUT / (nombre + '.mdl')).read_text(encoding='ascii')
        assert t.count('static Alpha 1,') == 1
        (OUT / (nombre + '.mdl')).write_text(t.replace('static Alpha 1,', 'static Alpha 0.35,'), encoding='ascii', newline='')
    else:
        modelo(nombre, ['war3mapImported\\TitleHit.blp'], [(0, 0, 'Blend', True)], [(0, v, (0, -1, 0), None)], False,
               extent(hw, 1, zc + hh))


for i, fila in enumerate(FILAS):
    placa('TndHitI%d' % i, 96., 96., fila)
placa('TndHitC', COMPRA[2], COMPRA[3], COMPRA[1])
placa('TndHitB', BOTON[2], BOTON[3], BOTON[1])
placa('TndHitP', 180., TABS[0][3], TABS[0][1])
for i, fila in enumerate(EFILAS[1::2]):
    placa('TndHitE%d' % i, 76., 76., fila)

# Fondo: azul muy oscuro con un leve degradado vertical (opaco).
im = Image.new('RGBA', (64, 64))
px = im.load()
for y in range(64):
    k = y / 63.
    for x in range(64):
        px[x, y] = (int(round(14 - 6 * k)), int(round(20 - 8 * k)), int(round(36 - 14 * k)), 255)
(OUT / 'TndFondo.blp').write_bytes(blp_jpeg(im, 90))
print('TndFondo.blp 64×64')

# Icono opaco: el dummy de las imágenes (TitleDummyBlend, ReplaceableId 31 para la piel) con FilterMode None.
ICONO = Path(__file__).resolve().parent.parent / 'v14zi-lan/x/war3mapImported/TitleDummyBlend.mdl'
t = ICONO.read_text(encoding='latin-1')
assert t.count('FilterMode Blend,') == 1 and 'ReplaceableId 31' in t
(OUT / 'TndIcono.mdl').write_text(t.replace('FilterMode Blend,', 'FilterMode None,'), encoding='latin-1', newline='')
print('TndIcono: copia opaca de TitleDummyBlend')

if PISTAS:
    BASE = Path(__file__).resolve().parent.parent / 'v34k-modelos'
    for n in ['MenHitF%d' % i for i in range(7)] + ['MenHitC']:
        t = (BASE / (n + '.mdl')).read_bytes().decode('ascii')
        assert t.count('war3mapImported\\TitleHit.blp') == 1 and t.count('static Alpha 1,') == 1, n
        t = t.replace('war3mapImported\\TitleHit.blp', 'Textures\\White.blp')
        t = t.replace('static Alpha 1,', 'static Alpha 0.35,\r\n\tstatic Color { 0, 1, 0 },' if '\r\n' in t else 'static Alpha 0.35,\n\tstatic Color { 0, 1, 0 },')
        (OUT / (n + '.mdl')).write_bytes(t.encode('ascii'))
    print('pistas: placas visibles')


# TitleHit.blp: BLP1 paleta 8×8 con mipmaps (como el original), índice 0 blanco y alfa 3/255 en todos los píxeles.
def titlehit():
    import struct
    mips, off, datos = [], 156 + 1024, b''
    w = 8
    while w >= 1:
        d = bytes(w * w) + bytes([3]) * (w * w)
        mips.append((off + len(datos), len(d)))
        datos += d
        w //= 2
    offs = [m[0] for m in mips] + [0] * (16 - len(mips))
    sizes = [m[1] for m in mips] + [0] * (16 - len(mips))
    pal = bytes([255, 255, 255, 0]) + bytes(1020)
    b = b'BLP1' + struct.pack('<7I', 1, 8, 8, 8, 4, 1, 0)[:24] + struct.pack('<16I', *offs) + struct.pack('<16I', *sizes)
    assert len(b) == 156
    (OUT / 'TitleHit.blp').write_bytes(b + pal + datos)


titlehit()
