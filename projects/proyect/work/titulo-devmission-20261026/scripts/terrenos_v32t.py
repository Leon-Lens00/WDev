#!/usr/bin/env python3
"""v32t (06/12/2026): reparto del terreno con los recortes de Leon y cuatro arenas pegadas: Battlegrounds v0.12
(Reforged, girada), ESD 0.203 (Elder Siege Defense, de Gabzo), Overcraft 2.1 y Altar's Rush v4 (estas dos se mueven
desde donde las puso v32s).

Leon: "ajustemos los espacios para que entre y hasta un mapa mas" y la imagen con las zonas sobrantes en rojo;
"Agregalas este también ... al centro un árbol que ataca" (ESD). Copias de los miembros en puntos/*-terreno
(SHA256SUMS con la suma del original; los originales no se tocan).
- Base: los miembros de v32r (v32s se rehace entero: Overcraft y Altar cambian de sitio y aún no son escenarios).
- Malla: 128 columnas más al oeste (96 de v32s + 32) y 32 filas al norte: de 353 x 449 a 481 x 481 vértices (480 x
  480 casillas), origen (-31744, -31744), borde opuesto 29696: dentro de ±32768. Nada existente cambia de coordenadas
  del mundo; los doodads especiales de la base (por casilla) corren 128 columnas. Columnas nuevas: vértice de la
  columna 0 vieja de su fila; filas nuevas: el de la fila de arriba vieja. Subcasillas nuevas sin paso.
- Recortes de Leon (zonas rojas): lo único ocupado era agua con paso a los lados de la Ciudad. Se deja sin paso; los
  dos rectángulos de los menús (título y tienda, Y 8700) no se tocan.
- Encaje con la forma real de cada arena (paso o doodads, más 3 casillas de hueco a cada lado; buscador pack2/pack3
  de la sesión): Battlegrounds girada 90° (horario) con su esquina en la casilla (17, 39), ESD en (18, 247), Overcraft
  en (17, 345) y Altar girada en (108, 370). Dentro del rectángulo de cada recorte sólo se pega lo que queda a más de
  3 casillas de lo ocupado de la base y de las otras arenas (Battlegrounds roza el borde oeste de Grom).
- Battlegrounds (Reforged): vértices de 8 bytes a 7 (tile = u & 63, banderas = u >> 6, cliff 15 = ninguno), doodads
  sin el campo de skin. Sin la caja de selección suelta de su esquina suroeste. Recorte x 5..211, y 9..152.
- ESD: sólo la arena de arriba (vértices x 1..159, y 68..160); las salas de tiendas y el minijuego no se traen. Sus 4
  rampas especiales van por casilla.
- Altar: sin la franja de arena suelta del este (x 88..105 del original, sin doodads; zona roja de Leon): recorte
  x 7..81.
- Tiles a la lista de 16 (sin tiles nuevos) y cliffs: todos a CZdi (0) salvo el de ciudad de Altar (1), como en v32s.
- Doodads: los del juego tal cual. Propios del original: los que sólo cambiaban la escala del editor pasan a su tipo
  base (la escala de cada pieza va en el doo); los de modelo importado de Battlegrounds y los de modelo del juego
  con otro archivo pasan a doodads nuevos del mapa (Dg**, De**) con su modelo; fuera los charcos D002 (textura de agua
  de Reforged), la herrería D00T (textura que no existe en Classic), los dos ayuntamientos D01E/D01F (texturas de 21 MB)
  y en ESD el brillo D009 y la estatua importada D00Q pasa a la de centinela. Luces: doodads_v32t.cjs.
Uso: terrenos_v32t.py DIR_MAPA(v32r) DIR_OVERCRAFT DIR_ALTAR DIR_BATTLEGROUNDS DIR_ESD DIR_SALIDA
"""
import math
import struct
import sys
from pathlib import Path

M, GO, GA, GB, GE, O = (Path(a) for a in sys.argv[1:7])
O.mkdir(parents=True, exist_ok=True)
ADD, NORTE = 128, 32
MAR = (15, 10, 15, 10)
LIM = 32768.
HUECO = 3
TM = ['Zdrt', 'Zdtr', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Adrt', 'Agrs', 'Adrg', 'Ybtl',
      'Ysqd', 'Ygsb']


def lee_w3e(p, bpv):
    b = p.read_bytes()
    o = 13
    n = struct.unpack_from('<i', b, o)[0]
    t = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    n = struct.unpack_from('<i', b, o)[0]
    c = [b[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(n)]
    o += 4 + 4 * n
    w, h, ox, oy = struct.unpack_from('<iiff', b, o)
    o += 16
    assert o + bpv * w * h == len(b), (p, bpv)
    return b[:13], t, c, w, h, ox, oy, [bytes(b[o + bpv * i:o + bpv * i + bpv]) for i in range(w * h)]


def lee_doo(p, skin):
    b = p.read_bytes()
    ver, sub, n = struct.unpack_from('<iii', b, 4)
    o = 16
    R = []
    for _ in range(n):
        i = o
        o += 42 + (4 if skin else 0)
        ns = struct.unpack_from('<i', b, o)[0]
        o += 4
        for _ in range(ns):
            k = struct.unpack_from('<i', b, o)[0]
            o += 4 + k * 8
        o += 4
        r = bytearray(b[i:o])
        if skin:
            assert r[36:40] == r[:4], 'skin distinto del tipo'
            del r[36:40]
        R.append(r)
    return b[:4], ver, sub, R, b[o:]


def lee_obj(p):
    """Objetos propios de un w3d (con nivel/variación) o w3b, versión 2 o 3: {id: (base, [(campo, tipo, nivel, valor)])}."""
    b = p.read_bytes()
    ver = struct.unpack_from('<i', b, 0)[0]
    opt = p.suffix == '.w3d'
    o, out = 4, {}
    for tabla in range(2):
        n = struct.unpack_from('<i', b, o)[0]
        o += 4
        for _ in range(n):
            base, new = b[o:o + 4].decode('latin-1'), b[o + 4:o + 8].decode('latin-1')
            o += 8
            sets = 1
            if ver >= 3:
                sets = struct.unpack_from('<i', b, o)[0]
                o += 4
            mods = []
            for _ in range(sets):
                if ver >= 3:
                    o += 4
                m = struct.unpack_from('<i', b, o)[0]
                o += 4
                for _ in range(m):
                    mid = b[o:o + 4].decode('latin-1')
                    t = struct.unpack_from('<i', b, o + 4)[0]
                    o += 8
                    niv = 0
                    if opt:
                        niv = struct.unpack_from('<i', b, o)[0]
                        o += 8
                    if t == 0:
                        v = struct.unpack_from('<i', b, o)[0]
                        o += 4
                    elif t in (1, 2):
                        v = struct.unpack_from('<f', b, o)[0]
                        o += 4
                    else:
                        e = b.index(b'\0', o)
                        v = b[o:e].decode('utf-8')
                        o = e + 1
                    o += 4
                    mods.append((mid, t, niv, v))
            if tabla == 1:
                out[new] = (base, mods)
    assert o == len(b), p
    return out


def campo(cid, t, valor, niv=0):
    if t == 3:
        v = valor.encode('utf-8') + b'\0'
    elif t in (1, 2):
        v = struct.pack('<f', valor)
    else:
        v = struct.pack('<i', valor)
    return cid.encode() + struct.pack('<Iii', t, niv, 0) + v + b'\0\0\0\0'


def dilata(S, r, W, H):
    out = set()
    for x, y in S:
        for yy in range(max(0, y - r), min(H, y + r + 1)):
            for xx in range(max(0, x - r), min(W, x + r + 1)):
                out.add((xx, yy))
    return out


# --- Base (v32r) y malla nueva ---
cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e', 7)
assert (w, h, ox, oy) == (353, 449, -15360., -31744.), (w, h, ox, oy)
assert tM == TM and cM == ['CZdi', 'CZlb'], (tM, cM)
NW, NH = w + ADD, h + NORTE
TW, TH = NW - 1, NH - 1
nox = ox - ADD * 128
assert -LIM <= nox and nox + TW * 128 < LIM and oy + TH * 128 < LIM and TW % 32 == 0 and TH % 32 == 0
wpm = (M / 'war3map.wpm').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4) and len(wpm) == 16 + W4 * H4
assert not (M / 'war3map.shd').exists()
N4, NH4 = TW * 4, TH * 4
V = [bytearray(VM[min(y, h - 1) * w + max(0, x - ADD)]) for y in range(NH) for x in range(NW)]
pw = bytearray(wpm[:16])
struct.pack_into('<ii', pw, 8, N4, NH4)
for y in range(NH4):
    if y < H4:
        pw += bytes([0x0E]) * (ADD * 4) + wpm[16 + y * W4:16 + (y + 1) * W4]
    else:
        pw += bytes([0x0E]) * N4
assert len(pw) == 16 + N4 * NH4

mg, ver, sub, RM, colaM = lee_doo(M / 'war3map.doo', False)
assert (ver, sub) == (8, 11)
vE, nE = struct.unpack_from('<ii', colaM, 0)
assert len(colaM) == 8 + 16 * nE
esp = bytearray(colaM)
for i in range(nE):
    struct.pack_into('<i', esp, 8 + 16 * i + 8, struct.unpack_from('<i', esp, 8 + 16 * i + 8)[0] + ADD)

# Ocupado de la base: casillas con paso o con doodads (y las de los doodads especiales).
ocup = set()
for y in range(NH4):
    fila = pw[16 + y * N4:16 + (y + 1) * N4]
    for x in range(N4):
        if not fila[x] & 0x02:
            ocup.add((x // 4, y // 4))
for r in RM:
    X, Y = struct.unpack_from('<ff', r, 8)
    ocup.add((int((X - nox) // 128), int((Y - oy) // 128)))
for i in range(nE):
    ocup.add(struct.unpack_from('<ii', esp, 8 + 16 * i + 8))

# Recortes de Leon: rectángulos en píxeles de puntos/mapa-v32s.png (2 px por casilla, Y invertida; casillas de v32s,
# que van 32 columnas a la derecha en la malla nueva). Los menús (casillas v32s x 199..294, y 300..330) se quedan.
ROJO = [(216, 0, 333, 227), (529, 0, 615, 230), (615, 0, 655, 205), (645, 10, 894, 15), (875, 10, 894, 210),
        (222, 218, 632, 285), (237, 268, 307, 540), (527, 293, 617, 530), (789, 203, 894, 338), (865, 345, 894, 528),
        (203, 528, 888, 545), (203, 573, 405, 677), (410, 570, 673, 632), (704, 541, 886, 647), (862, 640, 894, 855),
        (233, 852, 412, 894), (412, 838, 704, 894), (704, 805, 894, 894)]
recorte = set()
for x0, y0, x1, y1 in ROJO:
    for ty in range(max(0, 448 - y1 // 2), 448 - y0 // 2):
        for tx in range(x0 // 2, (x1 + 1) // 2):
            if not (199 <= tx < 295 and 300 <= ty < 331):
                recorte.add((tx + 32, ty))
sin_paso = 0
for tx, ty in recorte:
    for py in range(ty * 4, ty * 4 + 4):
        for px in range(tx * 4, tx * 4 + 4):
            q = 16 + py * N4 + px
            if not pw[q] & 0x02:
                pw[q] |= 0x0E
                sin_paso += 1
quitado_doo = {(int((struct.unpack_from('<f', r, 8)[0] - nox) // 128), int((struct.unpack_from('<f', r, 12)[0] - oy) // 128))
               for r in RM} & recorte
ocup_rec = ocup - (recorte - quitado_doo)
print('recortes: subcasillas que pierden el paso', sin_paso, '; casillas con doodads de la base que se quedan',
      len(quitado_doo))

# --- Arenas ---
BG_TILES = {'Vdrt': 'Zdrt', 'Vdrr': 'Vdrr', 'Vcrp': 'Vgrt', 'Vcbp': 'Yrtl', 'Vstp': 'Ysqd', 'Vgrs': 'Vgrt',
            'Vrck': 'Vdrr', 'Vgrt': 'Vgrt', 'Adrd': 'Adrt', 'Agrd': 'Agrs', 'Arck': 'Zdtr', 'Adrg': 'Adrg',
            'Ldro': 'Vdrr', 'Ldrg': 'Adrg', 'Lrok': 'Zdtr', 'Lgrd': 'Agrs', 'cLc1': 'Zdtr', 'Ksqt': 'Ysqd',
            'Xrtl': 'Yrtl'}
ARENAS = [
    dict(nombre='Battlegrounds', G=GB, reforged=True, orig=(257, 161, -16384., -10240.), cl=['CVdi', 'CVgr'],
         cmap={0: 0, 1: 0}, equiv=BG_TILES, rec=(5, 9, 211, 152), jug=(6, 10, 211, 152), dest=(17, 39), giro=1,
         fuera_rec=(5, 9, 35, 39), marca='Dg',
         cambio={'D014': 'LOlp'}, fuera={'D002', 'D00T', 'D01E', 'D01F'}),
    dict(nombre='ESD', G=GE, reforged=False, orig=(161, 161, -10240., -10240.), cl=['CAgr', 'CAdi'],
         cmap={0: 0, 1: 0}, equiv={'Adrd': 'Vdrr', 'Arck': 'Zdtr', 'Agrd': 'Agrs', 'Avin': 'Zvin', 'Alvd': 'Adrt'},
         rec=(1, 68, 159, 160), jug=(2, 71, 158, 158), dest=(18, 247), giro=0, fuera_rec=None, marca='De',
         cambio={'B000': 'VTlt', 'B002': 'ATtr', 'D00P': 'AOks', 'D00Q': 'D00R'}, fuera={'D009'}),
    dict(nombre='Overcraft', G=GO, reforged=False, orig=(97, 97, -6144., -6144.), cl=['CZdi', 'CZlb'],
         cmap={0: 0, 1: 1}, equiv={'Zdrg': 'Adrg', 'Zbkl': 'Zbks', 'Ztil': 'Yrtl'},
         rec=(5, 3, 91, 89), jug=(6, 4, 90, 88), dest=(17, 345), giro=0, fuera_rec=None, marca=None,
         cambio={'B000': 'YTfb', 'B002': 'YTfb', 'B003': 'ZTw3', 'B004': 'ZTw0', 'D001': 'LSeb', 'D002': 'ZOrp',
                 'D003': 'ZOls', 'D004': 'ZOob', 'D005': 'ZOob', 'D006': 'ZOob', 'D007': 'ZSas'},
         fuera={'B001', 'D008', 'D000'}),
    dict(nombre='Altar', G=GA, reforged=False, orig=(129, 129, -8192., -8192.), cl=['CXdi', 'CXsq'],
         cmap={0: 0, 1: 1},
         equiv={'Xdrt': 'Zdrt', 'Xdtr': 'Zdtr', 'Xbtl': 'Ybtl', 'Xblm': 'Ybtl', 'Xrtl': 'Yrtl', 'Agrd': 'Agrs',
                'Avin': 'Zvin', 'Alvd': 'Adrt', 'Xsqd': 'Ysqd'},
         rec=(7, 55, 81, 121), jug=(8, 56, 74, 120), dest=(108, 370), giro=1, fuera_rec=None, marca=None,
         cambio={'B000': 'ATtr', 'B001': 'ATtr', 'B002': 'ATtr', 'B003': 'ATtr', 'B004': 'ATtr', 'B005': 'ATtr',
                 'B006': 'YSaw', 'B007': 'YSaw', 'B008': 'YTpb', 'D000': 'ARrk', 'D002': 'AOhs', 'D003': 'AOlg',
                 'D004': 'AOhs', 'D005': 'AOhs', 'D006': 'AOhs', 'D007': 'AOhs', 'D008': 'AOhs', 'D009': 'AOhs',
                 'D00A': 'APms', 'D00B': 'ZPms', 'D00C': 'APms', 'D00D': 'APbs'},
         fuera={'D001'}),
]
# Doodads nuevos del mapa a partir de los propios del original (modelo importado o de otro archivo del juego).
IMPORTADOS = 'war3mapImported\\BG_'
NUEVOS_ESD = {'D00G': 'Arbusto gigante', 'D00I': 'Arbusto gigante muerto', 'D00L': 'Casa elfa 1',
              'D00N': 'Casa elfa 3', 'D00M': 'Casa elfa 2', 'D00R': 'Estatua de centinela'}


def a_dest(A, lx, ly):
    """Casilla local del recorte -> casilla de la malla (con el giro horario si toca)."""
    Wc = A['rec'][2] - A['rec'][0]
    if A['giro']:
        lx, ly = ly, Wc - 1 - lx
    return A['dest'][0] + lx, A['dest'][1] + ly


def mascara(A, VG, wg, wpmG, w4, RG):
    CX0, CY0, CX1, CY1 = A['rec']
    m = set()
    for py in range(CY0 * 4, CY1 * 4):
        for px in range(CX0 * 4, CX1 * 4):
            if not wpmG[16 + py * w4 + px] & 0x02:
                m.add((px // 4 - CX0, py // 4 - CY0))
    oxg, oyg = A['orig'][2], A['orig'][3]
    for r in RG:
        X, Y = struct.unpack_from('<ff', r, 8)
        lx, ly = int((X - oxg) // 128) - CX0, int((Y - oyg) // 128) - CY0
        if 0 <= lx < CX1 - CX0 and 0 <= ly < CY1 - CY0:
            m.add((lx, ly))
    if A['fuera_rec']:
        fx0, fy0, fx1, fy1 = A['fuera_rec']
        m = {(x, y) for x, y in m if not (fx0 - CX0 <= x < fx1 - CX0 and fy0 - CY0 <= y < fy1 - CY0)}
    return m


fuente = {}
for A in ARENAS:
    _, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(A['G'] / 'war3map.w3e', 8 if A['reforged'] else 7)
    assert (wg, hg, oxg, oyg) == A['orig'] and cG == A['cl'], (A['nombre'], wg, hg, oxg, oyg, cG)
    wpmG = (A['G'] / 'war3map.wpm').read_bytes()
    w4, h4 = struct.unpack_from('<ii', wpmG, 8)
    assert (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
    _, verG, subG, RG, colaG = lee_doo(A['G'] / 'war3map.doo', A['reforged'])
    assert (verG, subG) == (8, 11), (A['nombre'], verG, subG)
    m = {a_dest(A, x, y) for x, y in mascara(A, VG, wg, wpmG, w4, RG)}
    # Cliff de cada vértice ya en la lista del mapa; los que no están en la tabla (Classic > 1), el más común de sus
    # vecinos válidos, como en v32s. En Reforged 15 es "ninguno": 0.
    CL = []
    for v in VG:
        c = v[-1] >> 4
        CL.append(0 if A['reforged'] and c == 15 else A['cmap'].get(c))
    malos = [i for i, c in enumerate(CL) if c is None]
    arreglados = len(malos)
    while malos:
        quedan = []
        for i in malos:
            x, y = i % wg, i // wg
            vec = [CL[yy * wg + xx] for yy in range(max(0, y - 1), min(hg, y + 2))
                   for xx in range(max(0, x - 1), min(wg, x + 2)) if (xx, yy) != (x, y)]
            vec = [c for c in vec if c is not None]
            if vec:
                CL[i] = max(set(vec), key=lambda c: (vec.count(c), -c))
            else:
                quedan.append(i)
        assert len(quedan) < len(malos)
        malos = quedan
    print(A['nombre'], ': cliffs fuera de la tabla arreglados por vecinos', arreglados)
    fuente[A['nombre']] = (tG, wg, hg, oxg, oyg, VG, wpmG, w4, RG, colaG, m, CL)
dil = {n: dilata(f[10], HUECO, TW, TH) for n, f in fuente.items()}
base_dil = dilata(ocup_rec, HUECO, TW, TH)
for n, d in dil.items():
    assert not d & base_dil, (n, 'choca con la base', len(d & base_dil))
    for n2, d2 in dil.items():
        assert n == n2 or not d & d2, (n, n2, 'se tocan')
    assert all(MAR[0] <= x < TW - MAR[1] and MAR[2] <= y < TH - MAR[3] for x, y in fuente[n][10]), (n, 'fuera del área')

sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos, nuevos_esp = [], []
w3d_nuevos = []   # (id, base, [campos])
imports = set()
ids_usados = set(lee_obj(M / 'war3map.w3d')) | {r[:4].decode('latin-1') for r in RM}
for A in ARENAS:
    n = A['nombre']
    tG, wg, hg, oxg, oyg, VG, wpmG, w4, RG, colaG, m, CL = fuente[n]
    otros = set().union(*(d for k, d in dil.items() if k != n))
    CX0, CY0, CX1, CY1 = A['rec']
    JX0, JY0, JX1, JY1 = A['jug']
    Wc, Hc = CX1 - CX0, CY1 - CY0
    fr = A['fuera_rec']
    pegar = set()
    for ly in range(Hc):
        for lx in range(Wc):
            if fr and fr[0] - CX0 <= lx < fr[2] - CX0 and fr[1] - CY0 <= ly < fr[3] - CY0:
                continue
            d = a_dest(A, lx, ly)
            if d not in base_dil and d not in otros:
                pegar.add((lx, ly))
    assert {a_dest(A, x, y) for x, y in pegar} >= m, (n, 'falta pegar parte de la arena')
    mapa_t = {}
    for i, t in enumerate(tG):
        mapa_t[i] = TM.index(A['equiv'].get(t, t)) if A['equiv'].get(t, t) in TM else None
    usados = {}

    def vert(sx, sy):
        v = VG[sy * wg + sx]
        if A['reforged']:
            hh, wa, u, var, cl = struct.unpack('<hHHBB', v)
            fl, tile = u >> 6, u & 0x3F
            assert fl < 16, (n, 'banderas', fl)
        else:
            hh, wa, b4, var, cl = struct.unpack('<hHBBB', v)
            fl, tile = b4 >> 4, b4 & 15
        c = CL[sy * wg + sx]
        usados[tG[tile]] = usados.get(tG[tile], 0) + 1
        assert mapa_t[tile] is not None, (n, tG[tile])
        return bytearray(struct.pack('<hHBBB', hh, wa, (fl << 4) | mapa_t[tile], var, (c << 4) | (cl & 15)))

    # Vértices: los de las esquinas de cada casilla pegada.
    hechos = set()
    for lx, ly in pegar:
        for vx in (lx, lx + 1):
            for vy in (ly, ly + 1):
                if (vx, vy) in hechos:
                    continue
                hechos.add((vx, vy))
                if A['giro']:
                    dx, dy = A['dest'][0] + vy, A['dest'][1] + Wc - vx
                else:
                    dx, dy = A['dest'][0] + vx, A['dest'][1] + vy
                V[dy * NW + dx] = vert(CX0 + vx, CY0 + vy)
    # Paso por subcasilla; fuera de la zona con paso del original, sin paso.
    for lx, ly in pegar:
        for sy in range(4):
            for sx in range(4):
                px, py = (CX0 + lx) * 4 + sx, (CY0 + ly) * 4 + sy
                f = wpmG[16 + py * w4 + px]
                if not (JX0 * 4 <= px < JX1 * 4 and JY0 * 4 <= py < JY1 * 4):
                    f |= 0x0E
                lpx, lpy = lx * 4 + sx, ly * 4 + sy
                if A['giro']:
                    lpx, lpy = lpy, Wc * 4 - 1 - lpx
                pw[16 + (A['dest'][1] * 4 + lpy) * N4 + A['dest'][0] * 4 + lpx] = f
    # Objetos propios del original que pasan a doodads nuevos del mapa (sólo los que tienen piezas en lo pegado).
    x0w, y0w = oxg + CX0 * 128, oyg + CY0 * 128
    en_uso = {r[:4].decode('latin-1') for r in RG
              if (int((struct.unpack_from('<f', r, 8)[0] - x0w) // 128),
                  int((struct.unpack_from('<f', r, 12)[0] - y0w) // 128)) in pegar}
    en_uso |= {A['cambio'][t] for t in en_uso if t in A['cambio']}
    nuevo_id = {}
    if A['marca']:
        props = lee_obj(A['G'] / 'war3map.w3d')
        k = 0
        for sid in sorted(props):
            base, mods = props[sid]
            campos = {c: (t, nv, v) for c, t, nv, v in mods}
            fil = campos.get('dfil', (3, 0, ''))[2]
            if sid in A['fuera'] or sid in A['cambio'] or sid not in en_uso:
                continue
            if n == 'Battlegrounds':
                if not fil:
                    continue
                if fil.lower().startswith('models\\'):
                    nombre_m = fil.split('\\')[-1].rsplit('.', 1)[0]
                    imports.add(nombre_m)
                    fil = IMPORTADOS + nombre_m + '.mdl'
                nom = campos.get('dnam', (3, 0, sid))[2]
            else:
                if sid not in NUEVOS_ESD:
                    continue
                nom = NUEVOS_ESD[sid]
            nid = A['marca'] + '%02d' % k
            k += 1
            assert nid not in ids_usados, nid
            ids_usados.add(nid)
            cs = [('dnam', 3, 0, nom + ' (' + n + ')')]
            if fil:
                cs.append(('dfil', 3, 0, fil))
            for c, (t, nv, v) in sorted(campos.items()):
                if c[:3] in ('dvr', 'dvg', 'dvb') or c == 'dvar':
                    cs.append((c, t, nv, v))
            w3d_nuevos.append((nid, base, cs))
            nuevo_id[sid] = nid
    # Doodads.
    x0w, y0w = oxg + CX0 * 128, oyg + CY0 * 128
    cuenta, quitados = {}, {}
    for r in RG:
        X, Y = struct.unpack_from('<ff', r, 8)
        lx, ly = int((X - x0w) // 128), int((Y - y0w) // 128)
        if (lx, ly) not in pegar:
            continue
        tid = r[:4].decode('latin-1')
        if tid in A['fuera']:
            quitados[tid] = quitados.get(tid, 0) + 1
            continue
        nt = A['cambio'].get(tid, tid)
        nt = nuevo_id.get(nt, nt)
        assert not nt.startswith(('D0', 'B0')), (n, tid)
        r = bytearray(r)
        r[:4] = nt.encode()
        if nt in nuevo_id.values():
            struct.pack_into('<i', r, 4, 0)
        ux, uy = X - x0w, Y - y0w
        if A['giro']:
            ux, uy = uy, Wc * 128 - ux
            a = struct.unpack_from('<f', r, 20)[0] - math.pi / 2
            struct.pack_into('<f', r, 20, a % (2 * math.pi))
        struct.pack_into('<ff', r, 8, nox + A['dest'][0] * 128 + ux, oy + A['dest'][1] * 128 + uy)
        struct.pack_into('<i', r, len(r) - 4, sig)
        sig += 1
        cuenta[nt] = cuenta.get(nt, 0) + 1
        nuevos.append(r)
    # Doodads especiales (rampas) por casilla; sólo ESD los tiene y no gira.
    vG, nG = struct.unpack_from('<ii', colaG, 0)
    assert len(colaG) == 8 + 16 * nG
    for i in range(nG):
        e = bytearray(colaG[8 + 16 * i:24 + 16 * i])
        ex, ey = struct.unpack_from('<ii', e, 8)
        assert not A['giro'] and (ex - CX0, ey - CY0) in pegar, (n, 'especial fuera', ex, ey)
        struct.pack_into('<ii', e, 8, ex - CX0 + A['dest'][0], ey - CY0 + A['dest'][1])
        nuevos_esp.append(bytes(e))
    dxw = nox + A['dest'][0] * 128
    dyw = oy + A['dest'][1] * 128
    ancho, alto = (Hc, Wc) if A['giro'] else (Wc, Hc)
    print(n, ': casillas', ancho, 'x', alto, 'desde', A['dest'], '; mundo X', dxw, '..', dxw + ancho * 128, ', Y', dyw,
          '..', dyw + alto * 128, '; giro' if A['giro'] else '')
    print('  pegadas', len(pegar), 'de', Wc * Hc, '; tiles', sorted(usados.items(), key=lambda c: -c[1]))
    print('  doodads', sum(cuenta.values()), sorted(cuenta.items(), key=lambda c: -c[1])[:12])
    print('  quitados', sorted(quitados.items()), '; especiales', nG)

# Comprobación del hueco: nada con paso de la base a menos de HUECO casillas de lo pegado con paso.
paso_nuevo, paso_base = set(), set()
pegado = set().union(*(f[10] for f in fuente.values()))
for y in range(NH4):
    fila = pw[16 + y * N4:16 + (y + 1) * N4]
    for x in range(N4):
        if not fila[x] & 0x02:
            (paso_nuevo if (x // 4, y // 4) in pegado else paso_base).add((x // 4, y // 4))
assert not dilata(paso_nuevo, HUECO, TW, TH) & paso_base, 'una arena nueva toca paso de la base'

b = bytearray(cab)
b += struct.pack('<i', 16) + ''.join(TM).encode()
b += struct.pack('<i', 2) + ''.join(cM).encode()
b += struct.pack('<iiff', NW, NH, nox, oy)
for v in V:
    assert len(v) == 7
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))
(O / 'war3map.wpm').write_bytes(bytes(pw))
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RM) + len(nuevos))
for r in RM + nuevos:
    d += r
d += struct.pack('<ii', vE, nE + len(nuevos_esp)) + bytes(esp[8:]) + b''.join(nuevos_esp)
(O / 'war3map.doo').write_bytes(bytes(d))

# w3d: doodads nuevos al final de la tabla de propios.
wd = (M / 'war3map.w3d').read_bytes()
assert struct.unpack_from('<I', wd, 0)[0] == 2
n0 = struct.unpack_from('<I', wd, 4)[0]
p = 8
for _ in range(n0):
    mm = struct.unpack_from('<I', wd, p + 8)[0]
    p += 12
    for _ in range(mm):
        t = struct.unpack_from('<I', wd, p + 4)[0]
        p += 16
        p = wd.index(b'\0', p) + 1 if t == 3 else p + 4
        p += 4
n1 = struct.unpack_from('<I', wd, p)[0]
cuerpo = wd[p + 4:]
extra = b''.join(base.encode() + nid.encode() + struct.pack('<I', len(cs)) +
                 b''.join(campo(c, t, v, nv) for c, t, nv, v in cs) for nid, base, cs in w3d_nuevos)
(O / 'war3map.w3d').write_bytes(wd[:p] + struct.pack('<I', n1 + len(w3d_nuevos)) + cuerpo + extra)
(O / 'importados.txt').write_text(''.join(x + '\n' for x in sorted(imports)))
print('w3d: doodads nuevos', len(w3d_nuevos), [(i, bb) for i, bb, _ in w3d_nuevos][:60])
print('modelos importados', len(imports))

# w3i: área jugable y límites de cámara.
i3 = bytearray((M / 'war3map.w3i').read_bytes())
q = 12
for _ in range(4):
    q = i3.index(b'\0', q) + 1
viejo = struct.unpack_from('<8f6i', i3, q)
assert viejo[8:] == (15, 10, 15, 10, 327, 423), viejo
L, R, B, T = MAR
jx0, jx1 = nox + L * 128, nox + (TW - R) * 128
jy0, jy1 = oy + B * 128, oy + (TH - T) * 128
cl, cr, cb, ct = jx0 + 512, jx1 - 512, jy0 + 256, jy1 - 256
assert (cr, cb) == (viejo[2], viejo[1])
struct.pack_into('<8f6i', i3, q, cl, cb, cr, ct, cl, ct, cr, cb, L, R, B, T, TW - L - R, TH - B - T)
(O / 'war3map.w3i').write_bytes(bytes(i3))
print('malla', NW, 'x', NH, 'origen', nox, oy, '; jugable', jx0, jy0, jx1, jy1, '; cámara', cl, cb, cr, ct)
