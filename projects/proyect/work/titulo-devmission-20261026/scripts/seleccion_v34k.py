#!/usr/bin/env python3
"""v34k (08/12/2026): como v34j, más MenHexHecho.blp: velo gris semitransparente (deja ver el icono detrás) para los
escenarios ya superados (antes el hexágono gris oscuro MenHexG, que ya no se usa).
v34j (08/12/2026): como v34g, más el panel partido para deslizarlo (Leon: el cuadro del retrato entra por la
izquierda y la barra de personajes desde abajo): SelPantI.mdl (cuadro del personaje y fondo del retrato), SelPantA.mdl
(panel de abajo, botón LISTO y celdas) y SelPantR.mdl (placa del reloj y logo), mismas coordenadas que SelPantalla;
MenHexBlanco.blp, el hexágono blanco de la aparición de cada escenario, y MenHexVacio.blp, su hueco oscuro. El suelo vuelve al terreno (como v34c).
v34g: como v34c, pero la selección está 760 más arriba (ALTO): suelo, aros y placas de clic de la selección
suben 760 (el ojo a 877); el menú sigue con el ojo a 1117.
v34c: igual que v33z salvo el suelo (5600 × 4000).
v33z (07/12/2026), sobre v33y (Leon): suelo de 4600 × 3000 (centrado 800 detrás del ancla: llega detrás del telón,
que se aleja) y el menú de escenarios estilo Mega Man con la cámara subida 1000 (ojo a 1117 del suelo):
- MenHex<e>.blp / MenHexG<e>.blp (256 × 256): hexágono plano arriba con el icono del jefe final del escenario e (BTN
  del juego, de BTN_DIR) y doble línea fina como el marco del retrato; G: jugado (gris oscuro).
- MenHexBrillo.blp: contorno dorado (aditivo) del hexágono señalado.
- MenHitF0..6.mdl: placas de clic de 150 × 130 px a 150 del ojo, una por fila de hexágonos (py 123 141 253 428 603 715
  733), con la altura del ojo del menú; MenHitC.mdl: 300 × 300 en el centro (la Torre, con los 12 hechos).
Uso: seleccion_v33z.py DIR_SALIDA BTN_DIR
v33y (07/12/2026), sobre v33w (Leon): suelo negro (y más largo: 3400 × 2000, centrado 300 detrás del ancla, para
llegar detrás del telón) y telón negro a 1950 (sólo tapa el cielo y el terreno detrás de la nebulosa de la tienda,
que pasa a ser el fondo: scripts/mdx_rotar_eje.py). El resto igual que v33w.
v33w (07/12/2026), sobre v33v: marco «más doble» (Leon): líneas de 3 téxeles separadas por una banda de 10, hueco
a 17 téxeles (22 px) del borde, para tapar lo que algunos retratos sacan fuera de su pared (Lob, Shinigami, ~8 %).
v33v, sobre v33u: el marco del retrato no se veía (a 60 del ojo, seguramente delante del recorte
cercano). Pasa a 110 en el j y su material a Transparent (prueba alfa, escribe profundidad) para tapar el retrato a
140 sin depender del orden de dibujo.
v33u, sobre v33t: las cajas SupCaja se arman en 9 piezas (esquinas y bordes a tamaño fijo, como en
el panel; en el cuadro alto se estiraban 6 veces) y el retrato lleva un marco propio de doble borde fino redondeado
(SelMarco.mdx/.blp, unidad 'usM0' a 60 delante del ojo, delante del retrato) en lugar de CellFrame.
v33t, sobre v33r: el panel sube por encima de la consola (que tapa desde ~828), el cuadro de la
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
Uso: seleccion_v33w.py DIR_SALIDA
"""
import math
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg

OUT = Path(sys.argv[1])
BTN = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
KX = 0.544 / 718.18930543
KZ = 0.302 / 387.73819261
KV = KZ / KX
CX, CY = 961., 432.323669
R_UI = 150.
OJO = 117.            # altura del ojo sobre el suelo (ZOFFSET)
ALTO = 760.           # v34g: la selección, 760 sobre el terreno (los personajes vuelan a 760)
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
    return ['// Dev Mission v33w: %s (scripts/seleccion_v33w.py).\n' % nombre,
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


def pantalla(px, py, w, h):
    """Cuadro de pantalla (billboard: X hacia la cámara, Y a la derecha, Z arriba) en píxeles de la maqueta."""
    cy, cz, hw, hh = px - CX, (CY - py) * KV, w / 2., h * KV / 2.
    return [(0, cy - hw, cz + hh), (0, cy - hw, cz - hh), (0, cy + hw, cz - hh), (0, cy + hw, cz + hh)]


def caja9(mat, px, py, w, h, col, tw, th, mt, pxt):
    """Caja en 9 piezas: textura de tw×th téxeles con margen mt, a pxt píxeles por téxel en las esquinas."""
    m = mt * pxt
    xs, ys = [px - w / 2., px - w / 2. + m, px + w / 2. - m, px + w / 2.], [py - h / 2., py - h / 2. + m, py + h / 2. - m, py + h / 2.]
    us, vs = [0., mt / tw, 1. - mt / tw, 1.], [0., mt / th, 1. - mt / th, 1.]
    q = []
    for j in range(3):
        for i in range(3):
            q.append((mat, pantalla((xs[i] + xs[i + 1]) / 2., (ys[j] + ys[j + 1]) / 2., xs[i + 1] - xs[i], ys[j + 1] - ys[j]),
                      N, col, (us[i], vs[j], us[i + 1], vs[j + 1])))
    return q


def sup(px, py, w, h, col):
    return caja9(0, px, py, w, h, col, 512., 64., 8., 2.34)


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
Q = sup(215., 330., 360., 420., AZUL)                          # cuadro del personaje
Q += [(13, pantalla(RET_PX, RET_PY, 292., 220.), N, None)]     # fondo del retrato
Q += sup(961., 735., 1200., 150., AZUL)                        # panel de abajo
Q += sup(961., 70., 220., 70., AZUL)                           # placa del reloj
Q += sup(LISTO_PX, CELDA_PY, 170., 64., VERDE)                 # botón LISTO
Q += [(2, pantalla(1700., 150., 420., 210.), N, None)]         # logo
for k in range(10):
    Q.append((3 + k, pantalla(celda_px(k), CELDA_PY, 64., 64.), N, None))
    Q.append((1, pantalla(celda_px(k), CELDA_PY, 80., 80.), N, None))
modelo('SelPantalla', TEX, MAT, Q, True, extent(1, 1100, 700))

# v34j: el mismo panel en tres modelos (mismo origen) para deslizarlos por separado.
QI = sup(215., 330., 360., 420., AZUL) + [(13, pantalla(RET_PX, RET_PY, 292., 220.), N, None)]
QA = sup(961., 735., 1200., 150., AZUL) + sup(LISTO_PX, CELDA_PY, 170., 64., VERDE)
for k in range(10):
    QA.append((3 + k, pantalla(celda_px(k), CELDA_PY, 64., 64.), N, None))
    QA.append((1, pantalla(celda_px(k), CELDA_PY, 80., 80.), N, None))
QR = sup(961., 70., 220., 70., AZUL) + [(2, pantalla(1700., 150., 420., 210.), N, None)]
assert len(QI) + len(QA) + len(QR) == len(Q)
modelo('SelPantI', TEX, MAT, QI, True, extent(1, 1100, 700))
modelo('SelPantA', TEX, MAT, QA, True, extent(1, 1100, 700))
modelo('SelPantR', TEX, MAT, QR, True, extent(1, 1100, 700))

# Marco doble del retrato: 318 × 246 px (proporción de la pared del retrato), en 9 piezas de SelMarco.blp (64 × 64,
# margen 14 a 1,3 px por téxel): línea exterior, banda opaca que tapa el corte de la pared, línea interior; hueco
# de 282 × 210. Va en su propia unidad 'usM0' a 110 delante del ojo (v33u: 60, no se veía) (centrada en la vista, escala KX·60).
MARCO_W, MARCO_H = 318., 246.
modelo('SelMarco', ['war3mapImported\\SelMarco.blp'], [(0, 0, 'Transparent', False)],
       caja9(0, RET_PX, RET_PY, MARCO_W, MARCO_H, None, 64., 64., 18., 1.3), True, extent(1, 400, 300))

# Telón: 2400 × 1400 px a 1600 (cubre la vista con holgura).
modelo('SelFondo', ['war3mapImported\\SelFondo.blp'], [(0, 0, 'None', False)],
       [(0, pantalla(CX, CY, 2400., 1400.), N, None)], True, extent(1, 1300, 800))

# Suelo: 4600 × 3000 (mundo; v33y 3400 × 2000, v33w 2800 × 1600) a 1 sobre el terreno; aro de luz de radio 95 a 2.
# v34c: 5600 × 4000 (centrado 1000 detrás del ancla, llega más allá del telón a 3500).
w, d = 2800., 2000.
modelo('SelSuelo', ['war3mapImported\\SelSuelo.blp'], [(0, 0, 'None', False)],
       [(0, [(-w, d, 1), (-w, -d, 1), (w, -d, 1), (w, d, 1)], (0, 0, 1), None)], False, extent(w, d, 2))
r = 75.
modelo('SelPedestal', ['war3mapImported\\SelPedestal.blp'], [(0, 0, 'Additive', False)],
       [(0, [(-r, r, ALTO + 2), (-r, -r, ALTO + 2), (r, -r, ALTO + 2), (r, r, ALTO + 2)], (0, 0, 1), None)], False,
       extent(r, r, ALTO + 3))


def placa(nombre, wpx, hpx, py, ojo=OJO):
    """Placa de clic vertical a R_UI delante del ojo: ancho/alto en píxeles, centro a la altura de py."""
    hw, hh = wpx * KX * R_UI / 2., hpx * KZ * R_UI / 2.
    zc = ojo + (CY - py) * KZ * R_UI
    v = [(-hw, 0, zc + hh), (-hw, 0, zc - hh), (hw, 0, zc - hh), (hw, 0, zc + hh)]
    modelo(nombre, ['war3mapImported\\TitleHit.blp'], [(0, 0, 'Blend', True)], [(0, v, (0, -1, 0), None)], False,
           extent(hw, 1, zc + hh))


placa('SelHitCelda', 84., 84., CELDA_PY, OJO + ALTO)
placa('SelHitListo', 170., 64., CELDA_PY, OJO + ALTO)

# v33z: menú de escenarios, con el ojo 1000 más arriba (Men_H en el j).
OJO_MENU = OJO + 1000.
FILAS = [123., 141., 253., 428., 603., 715., 733.]
for i, py in enumerate(FILAS):
    placa('MenHitF%d' % i, 150., 130., py, OJO_MENU)
placa('MenHitC', 300., 300., 428., OJO_MENU)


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
    return (0, 0, 0, 255)                                   # v33y: negro (antes pliegues morados, 78/22/92·k)


def suelo(u, v):
    dx, dy = (u - 0.5) / 0.5, (v - 0.55) / 0.45
    k = max(0., 1. - (dx * dx * 0.6 + dy * dy)) ** 1.5
    return (0, 0, 0, 255)                                   # v33y: negro (antes 14/8/22 + 30/12/40·k)


def pedestal(u, v):
    d = ((u - 0.5) ** 2 + (v - 0.5) ** 2) ** 0.5 / 0.5
    aro = math.exp(-((d - 0.82) / 0.07) ** 2)
    dentro = max(0., 1. - d) * 0.35
    k = min(1., aro + dentro) if d < 1. else 0.
    return (230 * k, 170 * k, 255 * k, 255)


def redondo(u, v, ins, r, t=64.):
    """Distancia con signo (téxeles) al rectángulo redondeado a ins del borde con radio r (negativa dentro)."""
    x, y = abs(u * (t - 1) - (t - 1) / 2.), abs(v * (t - 1) - (t - 1) / 2.)
    a = (t - 1) / 2. - ins - r
    dx, dy = max(x - a, 0.), max(y - a, 0.)
    return (dx * dx + dy * dy) ** 0.5 + min(max(x - a, y - a), 0.) - r


def marco(u, v):
    def cob(d):                      # cobertura suave de un borde de 1 téxel
        return max(0., min(1., 0.5 - d))
    ext = cob(redondo(u, v, 0.5, 7.))                 # silueta exterior
    dentro_lin = cob(redondo(u, v, 3.5, 5.))          # dentro de la línea exterior
    dentro_band = cob(redondo(u, v, 13.5, 3.))        # dentro de la banda
    dentro_int = cob(redondo(u, v, 16.5, 2.))         # hueco
    lin_ext = ext - dentro_lin
    lin_int = dentro_band - dentro_int
    band = dentro_lin - dentro_band
    a = lin_ext + band + lin_int
    if a <= 0.:
        return (0, 0, 0, 0)
    r = (lin_ext * 120 + band * 13 + lin_int * 160) / a
    g = (lin_ext * 172 + band * 19 + lin_int * 210) / a
    b = (lin_ext * 216 + band * 34 + lin_int * 245) / a
    return (r, g, b, 255 * a)


textura('SelMarco', 64, marco)
textura('SelFondo', 256, fondo)
textura('SelSuelo', 128, suelo)
textura('SelPedestal', 128, pedestal)


# v33z: hexágonos del menú de escenarios (escenario e -> icono BTN de su jefe final: jefe 9 de su raza; VP el 8 y el
# Santuario el 5 de su segunda raza, como Jefe_Cod; textura de JefeIconoRaza<r><k>.mdx).
ICONOS = {0: 'NagaMyrmidonRoyalGuard', 1: 'Fetish', 2: 'SeigeEngine', 3: 'FelHound', 4: 'FrostWyrm',
          5: 'PandarenBrewmaster', 6: 'NagaMyrmidonRoyalGuard', 7: 'ArmoredOge', 9: 'Chimaera', 10: 'Gargoyle',
          11: 'FurbolgElder', 12: 'EvilIllidan'}
A_HEX = 128. * 3 ** 0.5 / 2.          # apotema del hexágono de 256 de ancho


def hex_e(x, y):
    """Distancia hacia dentro del borde del hexágono plano arriba (en téxeles; negativa fuera)."""
    ax, ay = abs(x - 127.5), abs(y - 127.5)
    return A_HEX - max(ay, ax * 3 ** 0.5 / 2. + ay / 2.)


def cob(e):
    return max(0., min(1., e + 0.5))


def hexagono(nombre, icono, jugado):
    ic = Image.open(BTN / (icono + '.blp')).convert('RGB').resize((224, 224), Image.BICUBIC)
    ip = ic.load()
    im = Image.new('RGBA', (256, 256))
    px = im.load()
    for y in range(256):
        for x in range(256):
            e = hex_e(x, y)
            a = cob(e)
            if a <= 0.:
                px[x, y] = (0, 0, 0, 0)
                continue
            lin_ext = cob(e) - cob(e - 5.)
            band = cob(e - 5.) - cob(e - 12.)
            lin_int = cob(e - 12.) - cob(e - 15.)
            dentro = cob(e - 15.)
            ix, iy = min(223, max(0, x - 16)), min(223, max(0, y - 16))
            r, g, b = ip[ix, iy]
            if jugado:
                l = (0.3 * r + 0.59 * g + 0.11 * b) * 0.42
                r = g = b = l
                c1, c2, c3 = (96, 100, 110), (13, 14, 18), (120, 124, 134)
            else:
                c1, c2, c3 = (120, 172, 216), (13, 19, 34), (160, 210, 245)
            col = [lin_ext * c1[k] + band * c2[k] + lin_int * c3[k] + dentro * (r, g, b)[k] for k in range(3)]
            px[x, y] = tuple(max(0, min(255, int(round(v)))) for v in col) + (int(round(255 * a)),)
    (OUT / (nombre + '.blp')).write_bytes(blp_jpeg(im, 90))
    im.save(OUT / (nombre + '.png'))
    print('%s.blp 256×256' % nombre)


def brillo(u, v):
    e = hex_e(u * 255., v * 255.)
    k = max(0., 1. - abs(e - 6.) / 7.) ** 1.5
    return (255 * k, 196 * k, 60 * k, 255)


for e in sorted(ICONOS):
    hexagono('MenHex%d' % e, ICONOS[e], False)
    hexagono('MenHexG%d' % e, ICONOS[e], True)
textura('MenHexBrillo', 256, brillo)


# v34j: hexágono blanco (aparición de cada escenario, como el vídeo de Leon), con la doble línea más clara.
def blanco(u, v):
    e = hex_e(u * 255., v * 255.)
    a = cob(e)
    if a <= 0.:
        return (0, 0, 0, 0)
    lin = (cob(e) - cob(e - 5.)) + (cob(e - 12.) - cob(e - 15.))
    k = 235. + 20. * lin
    return (min(255., k), min(255., k + 5.), 255., 255. * a)


textura('MenHexBlanco', 256, blanco)


# v34j: hueco vacío (oscuro, con la doble línea apagada) donde aparecerá cada escenario.
def vacio(u, v):
    e = hex_e(u * 255., v * 255.)
    a = cob(e)
    if a <= 0.:
        return (0, 0, 0, 0)
    l1, band, l2, dentro = cob(e) - cob(e - 5.), cob(e - 5.) - cob(e - 12.), cob(e - 12.) - cob(e - 15.), cob(e - 15.)
    c1, c2, c3, c4 = (52, 60, 74), (10, 12, 17), (64, 72, 88), (18, 20, 27)
    return tuple(l1 * c1[k] + band * c2[k] + l2 * c3[k] + dentro * c4[k] for k in range(3)) + (255. * a,)


textura('MenHexVacio', 256, vacio)


# v34k: velo de escenario superado: interior gris al 50 % de opacidad, doble línea gris casi opaca.
def hecho(u, v):
    e = hex_e(u * 255., v * 255.)
    a = cob(e)
    if a <= 0.:
        return (0, 0, 0, 0)
    lin = (cob(e) - cob(e - 5.)) + (cob(e - 12.) - cob(e - 15.))
    k = 24. + 96. * lin
    return (k, k + 2., k + 8., a * (128. + 102. * lin))


textura('MenHexHecho', 256, hecho)
