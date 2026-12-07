#!/usr/bin/env python3
"""v32s (06/12/2026): pega los terrenos de Overcraft 2.1 y Altar's Rush v4 en la malla grande, como Grom en v32p.

Leon: "Trae sus terrenos, las unidades se cambian o adaptan tranquilamente". Copias de los miembros en
puntos/overcraft-21-terreno y puntos/altarsrush-v4-terreno (SHA256SUMS; originales en ~/Descargas, sólo lectura).
- Malla: Overcraft (84 x 84 casillas con paso) no cabe en ningún hueco (el mayor libre era 88 x 75). Crece 96 columnas
  al OESTE: de 353 x 449 a 449 x 449 vértices; origen X -15360 -> -27648 (dentro de ±32768). Nada existente cambia de
  coordenadas del mundo: sus vértices, su paso y los doodads especiales (por casilla) corren 96 columnas. No hay shd.
  Columnas nuevas: copia del vértice de la columna 0 vieja de su fila (borde sin paso).
- Overcraft (Sunken Ruins, mismos cliffs CZdi/CZlb): recorte de vértices x 5..91, y 3..89 (paso en casillas 6..89 x
  4..87) al vértice (14, 120) de la malla nueva. Tiles: Zdrg -> Adrg, Zbkl -> Zbks, Ztil -> Yrtl; los demás ya están.
- Altar's Rush (Dalaran): recorte x 7..107, y 55..121 (paso 8..105 x 56..119) en el hueco libre al este de la ciudad
  (vértice 322, 278 de la malla nueva = 226, 278 de la vieja). Tiles: Xdrt -> Zdrt, Xdtr -> Zdtr, Xbtl/Xblm -> Ybtl,
  Xrtl -> Yrtl, Agrd -> Agrs, Avin -> Zvin, Alvd -> Adrt, Xsqd -> Ysqd. Cliffs CXdi -> 0 (CZdi, natural) y CXsq -> 1
  (CZlb, de ciudad), como en el original.
- Sin tiles nuevos: la lista de 16 no cambia.
- Doodads del juego tal cual. Los propios del original pasan a su tipo base (sólo cambiaban la escala del editor) salvo:
  - Overcraft: fuera B001 (campos de fuerza que abría su script) y D008 (círculo naga como doodad); B000/B002 son
    bloqueadores YTfb, B003/B004 muros ZTw3/ZTw0.
  - Altar's Rush: árboles importados (NewOak/NewBirch, B000-B005) -> árbol de Vallefresno ATtr; arcos B006/B007 (DTrf
    con modelo Archway1) -> doodad YSaw; robles/abedules doodad D004-D009 -> AOhs; fuera D001 (Árbol del Mundo
    diminuto). Las setas azules D00C (GPsh) tienen luz: -> setas APms.
  - Luces: chunk LITE revisado en los 170 modelos del juego de los dos recortes; sólo YOlp, LOtz y LOlp, que el mapa
    ya reemplaza por copias sin luz (v14ze, v25z).
- Sin unidades, regiones, sonidos ni script de los originales.
- w3i: márgenes 15/10/15/10, área jugable 423 x 423; cámara con 512/256 de margen.
Uso: terrenos_v32s.py DIR_MAPA DIR_OVERCRAFT DIR_ALTAR DIR_SALIDA
"""
import struct
import sys
from pathlib import Path

M, GO, GA, O = (Path(a) for a in sys.argv[1:5])
O.mkdir(parents=True, exist_ok=True)
ADD = 96
MAR = (15, 10, 15, 10)
LIM = 32768.
TM = ['Zdrt', 'Zdtr', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Adrt', 'Agrs', 'Adrg', 'Ybtl',
      'Ysqd', 'Ygsb']


def lee_w3e(p):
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
    assert o + 7 * w * h == len(b)
    return b[:13], t, c, w, h, ox, oy, [bytearray(b[o + 7 * i:o + 7 * i + 7]) for i in range(w * h)]


def lee_doo(p):
    b = p.read_bytes()
    ver, sub, n = struct.unpack_from('<iii', b, 4)
    o = 16
    R = []
    for _ in range(n):
        i = o
        o += 4 + 4 + 12 + 4 + 12 + 1 + 1 + 4
        ns = struct.unpack_from('<i', b, o)[0]
        o += 4
        for _ in range(ns):
            k = struct.unpack_from('<i', b, o)[0]
            o += 4 + k * 8
        o += 4
        R.append(bytearray(b[i:o]))
    return b[:4], ver, sub, R, b[o:]


cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e')
assert (w, h, ox, oy) == (353, 449, -15360., -31744.), (w, h, ox, oy)
assert tM == TM and cM == ['CZdi', 'CZlb'], (tM, cM)
NW, NH = w + ADD, h
nox = ox - ADD * 128
assert -LIM <= nox and nox + (NW - 1) * 128 < LIM and (NW - 1) % 32 == 0
wpm = (M / 'war3map.wpm').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4) and len(wpm) == 16 + W4 * H4
assert not (M / 'war3map.shd').exists()
N4 = (NW - 1) * 4

# Malla nueva: columnas del oeste con el vértice de la columna 0 vieja; lo viejo corre ADD columnas.
V = []
for y in range(NH):
    for x in range(NW):
        V.append(bytearray(VM[y * w + max(0, x - ADD)]))
pw = bytearray(wpm[:16])
struct.pack_into('<ii', pw, 8, N4, H4)
for y in range(H4):
    pw += bytes([0x0E]) * (ADD * 4) + wpm[16 + y * W4:16 + (y + 1) * W4]
assert len(pw) == 16 + N4 * H4

mg, ver, sub, RM, colaM = lee_doo(M / 'war3map.doo')
assert (ver, sub) == (8, 11)
# Doodads especiales (rampas y cuevas, guardados por casilla): corren ADD columnas.
vE, nE = struct.unpack_from('<ii', colaM, 0)
assert len(colaM) == 8 + 16 * nE
esp = bytearray(colaM)
for i in range(nE):
    struct.pack_into('<i', esp, 8 + 16 * i + 8, struct.unpack_from('<i', esp, 8 + 16 * i + 8)[0] + ADD)
colaM = bytes(esp)
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos = []

ARENAS = [
    dict(nombre='Overcraft', G=GO, orig=(97, 97, -6144., -6144.), cl=['CZdi', 'CZlb'],
         tG=['Zdrt', 'Zdtr', 'Zdrg', 'Zbks', 'Zsan', 'Zbkl', 'Ztil', 'Zgrs', 'Zvin'],
         equiv={'Zdrg': 'Adrg', 'Zbkl': 'Zbks', 'Ztil': 'Yrtl'},
         rec=(5, 3, 91, 89), jug=(6, 4, 90, 88), dest=(14, 120), hol=4,
         cambio={'B000': 'YTfb', 'B002': 'YTfb', 'B003': 'ZTw3', 'B004': 'ZTw0', 'D001': 'LSeb', 'D002': 'ZOrp',
                 'D003': 'ZOls', 'D004': 'ZOob', 'D005': 'ZOob', 'D006': 'ZOob', 'D007': 'ZSas'},
         fuera={'B001', 'D008', 'D000'}),
    dict(nombre='Altar', G=GA, orig=(129, 129, -8192., -8192.), cl=['CXdi', 'CXsq'],
         tG=None,
         equiv={'Xdrt': 'Zdrt', 'Xdtr': 'Zdtr', 'Xbtl': 'Ybtl', 'Xblm': 'Ybtl', 'Xrtl': 'Yrtl', 'Agrd': 'Agrs',
                'Avin': 'Zvin', 'Alvd': 'Adrt', 'Xsqd': 'Ysqd'},
         rec=(7, 55, 107, 121), jug=(8, 56, 106, 120), dest=(322, 278), hol=3,
         cambio={'B000': 'ATtr', 'B001': 'ATtr', 'B002': 'ATtr', 'B003': 'ATtr', 'B004': 'ATtr', 'B005': 'ATtr',
                 'B006': 'YSaw', 'B007': 'YSaw', 'B008': 'YTpb', 'D000': 'ARrk', 'D002': 'AOhs', 'D003': 'AOlg',
                 'D004': 'AOhs', 'D005': 'AOhs', 'D006': 'AOhs', 'D007': 'AOhs', 'D008': 'AOhs', 'D009': 'AOhs',
                 'D00A': 'APms', 'D00B': 'ZPms', 'D00C': 'APms', 'D00D': 'APbs'},
         fuera={'D001'}),
]
DESTR = {'YTfb', 'ZTw3', 'ZTw0', 'ATtr', 'YTpb'}       # destino destructible (los B que cambian de tipo base)

for A in ARENAS:
    _, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(A['G'] / 'war3map.w3e')
    assert (wg, hg, oxg, oyg) == A['orig'] and cG == A['cl'], (A['nombre'], wg, hg, oxg, oyg, cG)
    if A['tG']:
        assert tG == A['tG'], tG
    mapa_t = {i: TM.index(A['equiv'].get(t, t)) for i, t in enumerate(tG)}
    CX0, CY0, CX1, CY1 = A['rec']
    JX0, JY0, JX1, JY1 = A['jug']
    DXv, DYv = A['dest']
    # Zona con paso dentro del área jugable de la malla nueva.
    assert DXv + (JX0 - CX0) >= MAR[0] and DYv + (JY0 - CY0) >= MAR[2]
    assert DXv + (CX1 - CX0) <= NW - 1 - MAR[1] and DYv + (CY1 - CY0) <= NH - 1 - MAR[3]
    # El hueco (más hol casillas: 4, o 3 en Altar, que entra justo) no tiene paso en la malla nueva.
    H = A['hol']
    for y in range((DYv - H) * 4, (DYv + CY1 - CY0 + H) * 4):
        f = pw[16 + y * N4 + (DXv - H) * 4:16 + y * N4 + (DXv + CX1 - CX0 + H) * 4]
        assert all(c & 0x02 for c in f), (A['nombre'], 'el hueco tiene paso en la fila', y)
    # Cliffs > 1: el más común de sus vecinos válidos.
    malos = [i for i, v in enumerate(VG) if v[6] >> 4 > 1]
    while malos:
        quedan = []
        for i in malos:
            x, y = i % wg, i // wg
            vec = [VG[yy * wg + xx][6] >> 4 for yy in range(max(0, y - 1), min(hg, y + 2))
                   for xx in range(max(0, x - 1), min(wg, x + 2)) if (xx, yy) != (x, y)]
            vec = [c for c in vec if c <= 1]
            if vec:
                VG[i][6] = (max(set(vec), key=lambda c: (vec.count(c), -c)) << 4) | (VG[i][6] & 15)
            else:
                quedan.append(i)
        assert len(quedan) < len(malos)
        malos = quedan
    usados = {}
    for y in range(CY0, CY1 + 1):
        for x in range(CX0, CX1 + 1):
            v = bytearray(VG[y * wg + x])
            usados[tG[v[4] & 15]] = usados.get(tG[v[4] & 15], 0) + 1
            v[4] = (v[4] & 0xF0) | mapa_t[v[4] & 15]
            V[(y - CY0 + DYv) * NW + (x - CX0 + DXv)] = v
    # Paso por subcasilla; fuera de la zona con paso del original, sin paso.
    wpmG = (A['G'] / 'war3map.wpm').read_bytes()
    w4, h4 = struct.unpack_from('<ii', wpmG, 8)
    assert (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
    for py in range(CY0 * 4, CY1 * 4):
        for px in range(CX0 * 4, CX1 * 4):
            f = wpmG[16 + py * w4 + px]
            if not (JX0 * 4 <= px < JX1 * 4 and JY0 * 4 <= py < JY1 * 4):
                f |= 0x0E
            pw[16 + (py - CY0 * 4 + DYv * 4) * N4 + (px - CX0 * 4 + DXv * 4)] = f
    # Doodads.
    _, verG, subG, RG, colaG = lee_doo(A['G'] / 'war3map.doo')
    assert (verG, subG) == (8, 11) and struct.unpack_from('<i', colaG, 4)[0] == 0
    DX = nox + DXv * 128 - (oxg + CX0 * 128)
    DY = oy + DYv * 128 - (oyg + CY0 * 128)
    x0w, x1w, y0w, y1w = oxg + CX0 * 128, oxg + CX1 * 128, oyg + CY0 * 128, oyg + CY1 * 128
    hx0, hx1, hy0, hy1 = x0w + DX, x1w + DX, y0w + DY, y1w + DY
    assert not any(hx0 - 512 <= struct.unpack_from('<f', r, 8)[0] <= hx1 + 512 and
                   hy0 - 512 <= struct.unpack_from('<f', r, 12)[0] <= hy1 + 512 for r in RM), 'hueco con doodads'
    cuenta, quitados = {}, {}
    for r in RG:
        x, y = struct.unpack_from('<ff', r, 8)
        if not (x0w <= x <= x1w and y0w <= y <= y1w):
            continue
        tid = r[:4].decode('latin-1')
        if tid in A['fuera']:
            quitados[tid] = quitados.get(tid, 0) + 1
            continue
        r = bytearray(r)
        nt = A['cambio'].get(tid, tid)
        assert not nt.startswith(('D0', 'B0')), (A['nombre'], tid)
        r[:4] = nt.encode()
        struct.pack_into('<ff', r, 8, x + DX, y + DY)
        struct.pack_into('<i', r, len(r) - 4, sig)
        sig += 1
        cuenta[nt] = cuenta.get(nt, 0) + 1
        nuevos.append(r)
    print(A['nombre'], ': desplazamiento', DX, DY, '; recorte X', hx0, '..', hx1, ', Y', hy0, '..', hy1)
    print('  con paso X', oxg + JX0 * 128 + DX, '..', oxg + JX1 * 128 + DX, ', Y', oyg + JY0 * 128 + DY, '..',
          oyg + JY1 * 128 + DY)
    print('  tiles', sorted(usados.items()))
    print('  doodads', sum(cuenta.values()), sorted(cuenta.items(), key=lambda c: -c[1])[:10])
    print('  quitados', sorted(quitados.items()))

b = bytearray(cab)
b += struct.pack('<i', 16) + ''.join(TM).encode()
b += struct.pack('<i', 2) + ''.join(cM).encode()
b += struct.pack('<iiff', NW, NH, nox, oy)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))
(O / 'war3map.wpm').write_bytes(bytes(pw))
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RM) + len(nuevos))
for r in RM + nuevos:
    d += r
d += colaM
(O / 'war3map.doo').write_bytes(bytes(d))

# w3i: área jugable y límites de cámara.
i3 = bytearray((M / 'war3map.w3i').read_bytes())
q = 12
for _ in range(4):
    q = i3.index(b'\0', q) + 1
viejo = struct.unpack_from('<8f6i', i3, q)
assert viejo[8:] == (15, 10, 15, 10, 327, 423), viejo
L, R, B, T = MAR
jx0, jx1 = nox + L * 128, nox + (NW - 1 - R) * 128
jy0, jy1 = oy + B * 128, oy + (NH - 1 - T) * 128
cl, cr, cb, ct = jx0 + 512, jx1 - 512, jy0 + 256, jy1 - 256
assert (cr, cb, ct) == (viejo[2], viejo[1], viejo[3])
struct.pack_into('<8f6i', i3, q, cl, cb, cr, ct, cl, ct, cr, cb, L, R, B, T, NW - 1 - L - R, NH - 1 - B - T)
(O / 'war3map.w3i').write_bytes(bytes(i3))
print('malla', NW, 'x', NH, 'origen', nox, oy, '; jugable', jx0, jy0, jx1, jy1, '; cámara', cl, cb, cr, ct)
