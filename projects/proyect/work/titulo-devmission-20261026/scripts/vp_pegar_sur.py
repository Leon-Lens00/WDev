#!/usr/bin/env python3
"""Pega Village Protectors 1.54 al SUR del mapa como cuarta arena (26/11/2026). Sustituye a vp_pegar.py (VP al este).
El editor (worldedit121) se cierra al cargar vértices ("Memoria insuficiente") si el mapa pasa de X 32768: con VP al
este el borde llegaba a 33792. Pruebas de Leon del 26/11: Prueba3 (tiles nuevos, 352 de ancho) abre; Prueba1/4/5 (384 de
ancho, borde 33792) fallan; Prueba6 (352 x 448, 176 filas al sur, borde sur -31744) abre.
- Malla: de 353 x 273 a 353 x 449 vértices (352 x 448 casillas): 176 filas nuevas al sur; el origen pasa a
  (-15360, -31744). Nada existente cambia de coordenadas del mundo; los doodads especiales viejos corren 176 casillas.
- Recorte de VP (vértices x 8..152, y 4..156): el vértice (8, 4) de VP va en el (104, 14) de la malla nueva:
  +7168 en X y -19712 en Y. Zona con paso X -1792..16128, Y -29696..-10752; Fuente de la Vida (7428, -22717).
- Tiles: Zdrg -> Zgrs, Avin -> Zvin y Zdtr -> Zdrt; sus huecos los usan Vgrt, Vdrr y Dlav de VP. Vgrs -> Vgrt,
  Vdrt -> Zdrt, Vrck/Ddkr/Drds -> Vdrr, Vcbp -> Yrtl. Ydtr no se toca. Cliffs CVdi -> CZdi y CVgr -> CZlb.
- VP trae 393 vértices con cliff 15 (sólo hay 2 tipos, trampa de la protección): toman el cliff de sus vecinos.
- Pathing y sombras por casilla; fuera de la zona con paso de VP y en el relleno, sin paso.
- Doodads de VP dentro del recorte: B000 -> ATtr, B006 -> LTcr; sin D002/D005, D00G, D000.
- w3i: márgenes 15/10/15/10; área jugable 327 x 423.
Uso: vp_pegar_sur.py DIR_MAPA DIR_VP W3I_BASE DIR_SALIDA
"""
import struct
import sys
from pathlib import Path

M, G, I3, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
O.mkdir(parents=True, exist_ok=True)
ADD = 176                           # filas nuevas al sur
OX, OY = 104, 14                    # vértice de la malla nueva para el vértice (CX0, CY0) de VP
CX0, CY0, CX1, CY1 = 8, 4, 152, 156  # recorte de VP en vértices (incluidos)
JUG = (10, 6, 150, 154)             # casillas de VP con paso (x0, y0, x1, y1)
MAR = (15, 10, 15, 10)
LIM = 32768.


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


cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e')
_, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(G / 'war3map.w3e')
assert (w, h, ox, oy) == (353, 273, -15360., -9216.), (w, h, ox, oy)
assert (wg, hg, oxg, oyg) == (161, 161, -10240., -10752.)
assert cM == ['CZdi', 'CZlb'] and cG == ['CVdi', 'CVgr'], (cM, cG)
assert tG == ['Vdrt', 'Vdrr', 'Vcbp', 'Vgrs', 'Vrck', 'Vgrt', 'Ddkr', 'Drds', 'Dlav'], tG
NW, NH = w, h + ADD
noy = oy - ADD * 128
assert -LIM <= ox and ox + (NW - 1) * 128 < LIM and -LIM <= noy and noy + (NH - 1) * 128 < LIM
assert (NW - 1) % 32 == 0 and (NH - 1) % 32 == 0
DX = ox + OX * 128 - (oxg + CX0 * 128)
DY = noy + OY * 128 - (oyg + CY0 * 128)
assert (DX, DY) == (7168., -19712.), (DX, DY)
assert OY + (CY1 - CY0) < ADD and OX + (CX1 - CX0) < NW - 1 - MAR[1] and OY + (JUG[1] - CY0) >= MAR[2]

# Tiles: tres parecidos se juntan; sus huecos, para VP.
tiles = list(tM)
fuera = {'Zdrg': 'Zgrs', 'Avin': 'Zvin', 'Zdtr': 'Zdrt'}
for viejo, nuevo in fuera.items():
    i, j = tiles.index(viejo), tiles.index(nuevo)
    for v in VM:
        if v[4] & 15 == i:
            v[4] = (v[4] & 0xF0) | j
for viejo, nuevo in zip(fuera, ['Vgrt', 'Vdrr', 'Dlav']):
    tiles[tiles.index(viejo)] = nuevo
assert len(tiles) == 16 and len(set(tiles)) == 16
equiv = {'Vgrs': 'Vgrt', 'Vdrt': 'Zdrt', 'Vrck': 'Vdrr', 'Ddkr': 'Vdrr', 'Drds': 'Vdrr', 'Vcbp': 'Yrtl'}
mapa_t = {i: tiles.index(equiv.get(t, t)) for i, t in enumerate(tG)}

# Cliff 15 de VP: el más común de sus vecinos válidos.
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
assert all(v[6] >> 4 <= 1 and v[4] & 15 < len(tG) for v in VG)


def vert_vp(x, y, borde=False):
    v = bytearray(VG[y * wg + x])
    v[4] = (v[4] & 0xF0) | mapa_t[v[4] & 15]                           # cliffs: índices 0 y 1 iguales
    if borde:
        v[4] &= ~0x40                                                  # sin agua
        a = struct.unpack_from('<H', v, 2)[0] | 0x4000
        struct.pack_into('<H', v, 2, a)
    return v


V = []
for y in range(NH):
    for x in range(NW):
        gx, gy = x - OX + CX0, y - OY + CY0
        if y >= ADD:
            V.append(VM[(y - ADD) * w + x])                            # Swamped, ciudad y Gold Port
        elif CX0 <= gx <= CX1 and CY0 <= gy <= CY1:
            V.append(vert_vp(gx, gy))
        else:
            V.append(vert_vp(min(max(gx, CX0), CX1), min(max(gy, CY0), CY1), borde=True))
b = bytearray(cab)
b += struct.pack('<i', 16) + ''.join(tiles).encode()
b += struct.pack('<i', 2) + ''.join(cM).encode()
b += struct.pack('<iiff', NW, NH, ox, noy)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# Pathing (4 x 4 por casilla) y sombras.
wpm = (M / 'war3map.wpm').read_bytes()
wpmG = (G / 'war3map.wpm').read_bytes()
shd = (M / 'war3map.shd').read_bytes()
shdG = (G / 'war3map.shd').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
w4, h4 = struct.unpack_from('<ii', wpmG, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4) and (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
assert len(shd) == W4 * H4 and len(shdG) == w4 * h4
A4, N4 = ADD * 4, (NH - 1) * 4
x0j, y0j, x1j, y1j = (c * 4 for c in JUG)
pw = bytearray(wpm[:16])
struct.pack_into('<ii', pw, 8, W4, N4)
ps = bytearray()
for y in range(A4):
    fila = bytearray(W4)
    fs = bytearray(W4)
    for x in range(W4):
        px, py = x - OX * 4 + CX0 * 4, y - OY * 4 + CY0 * 4
        if CX0 * 4 <= px < CX1 * 4 and CY0 * 4 <= py < CY1 * 4:
            f = wpmG[16 + py * w4 + px]
            s = shdG[py * w4 + px]
            if not (x0j <= px < x1j and y0j <= py < y1j):
                f |= 0x0E
        else:
            f, s = 0x0E, 0
        fila[x] = f
        fs[x] = s
    pw += fila
    ps += fs
pw += wpm[16:]
ps += shd
assert len(pw) == 16 + W4 * N4 and len(ps) == W4 * N4
(O / 'war3map.wpm').write_bytes(bytes(pw))
(O / 'war3map.shd').write_bytes(bytes(ps))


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


mg, ver, sub, RM, colaM = lee_doo(M / 'war3map.doo')
_, verG, subG, RG, colaG = lee_doo(G / 'war3map.doo')
assert (ver, sub) == (verG, subG) == (8, 11)
cambio = {b'B000': b'ATtr', b'B006': b'LTcr'}
quitar = {b'D002', b'D005', b'D00G', b'D000'}
x0w, x1w = oxg + CX0 * 128, oxg + CX1 * 128
y0w, y1w = oyg + CY0 * 128, oyg + CY1 * 128
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos = []
for r in RG:
    t = bytes(r[:4])
    x, y = struct.unpack_from('<ff', r, 8)
    if t in quitar or not (x0w <= x < x1w and y0w <= y < y1w):
        continue
    if t in cambio:
        r[:4] = cambio[t]
    struct.pack_into('<ff', r, 8, x + DX, y + DY)
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
    nuevos.append(r)

# Doodads especiales (rampas): por casilla de la malla; los viejos suben ADD filas.
vE, nE = struct.unpack_from('<ii', colaM, 0)
assert len(colaM) == 8 + 16 * nE
vG, nG = struct.unpack_from('<ii', colaG, 0)
assert len(colaG) == 8 + 16 * nG
esp = []
for i in range(nE):
    e = bytearray(colaM[8 + 16 * i:24 + 16 * i])
    struct.pack_into('<i', e, 12, struct.unpack_from('<i', e, 12)[0] + ADD)
    esp.append(e)
for i in range(nG):
    e = bytearray(colaG[8 + 16 * i:24 + 16 * i])
    z, cx, cy = struct.unpack_from('<iii', e, 4)
    if CX0 <= cx < CX1 and CY0 <= cy < CY1:
        struct.pack_into('<ii', e, 8, cx - CX0 + OX, cy - CY0 + OY)
        esp.append(e)
cola = struct.pack('<ii', vE, len(esp)) + b''.join(esp)
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RM) + len(nuevos))
for r in RM + nuevos:
    d += r
d += cola
(O / 'war3map.doo').write_bytes(bytes(d))

# w3i: área jugable y límites de cámara.
i3 = bytearray(I3.read_bytes())
q = 12
for _ in range(4):
    q = i3.index(b'\0', q) + 1
viejo = struct.unpack_from('<8f6i', i3, q)
assert viejo[8:] == (15, 10, 15, 10, 327, 247), viejo
L, R, B, T = MAR
jx0, jx1 = ox + L * 128, ox + (NW - 1 - R) * 128
jy0, jy1 = noy + B * 128, noy + (NH - 1 - T) * 128
cl, cr, cb, ct = jx0 + 512, jx1 - 512, jy0 + 256, jy1 - 256
struct.pack_into('<8f6i', i3, q, cl, cb, cr, ct, cl, ct, cr, cb, L, R, B, T, NW - 1 - L - R, NH - 1 - B - T)
(O / 'war3map.w3i').write_bytes(bytes(i3))
print('VP pegado al sur:', NW, 'x', NH, 'vértices, origen', ox, noy, ';', len(nuevos), 'doodads,', len(esp) - nE,
      'rampas; tiles', tiles)
print('jugable', jx0, jy0, jx1, jy1, '; cámara', cl, cb, cr, ct)
print('VP con paso X', oxg + JUG[0] * 128 + DX, oxg + JUG[2] * 128 + DX, 'Y', oyg + JUG[1] * 128 + DY,
      oyg + JUG[3] * 128 + DY, '; fuente', 260 + DX, -3005 + DY)
