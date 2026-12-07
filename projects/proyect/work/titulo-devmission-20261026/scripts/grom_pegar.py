#!/usr/bin/env python3
"""Pega ArenaGrom Fn2.7 (HikonoXVIII, Epic War 257398) en el hueco libre del suroeste de la malla grande (06/12/2026).

Leon: "Descárgala y agrégala a nuestro mapa, sus tiles ya irían con los que tenemos, cambiar su bioma con lo que
tenemos como con sus árboles". Copia de los miembros en puntos/arenagrom-fn27-terreno (SHA256SUMS; el original está
en ~/Descargas/ArenaGrom-Fn2.7, sólo lectura). Malla grande sin cambios (353 x 449, -15360, -31744).
- Recorte = área jugable del original sin su borde este vacío: vértices x 7..88, y 4..96 (81 x 92 casillas; el paso
  del original va de x 9 a 86 e y 8 a 95). El vértice (7, 4) va al (26, 20) de la malla grande: -6784 en X, -23552 en
  Y. Al este quedan 4 casillas sin paso hasta Village Protectors (paso desde x 112).
- Bioma Barrens -> el de las ruinas (Swamped Temple), con tiles que ya están en la lista de 16 (no entra ninguno nuevo):
  Bgrr hierba -> Zgrs, Bflr roca -> Zdtr, Bdsr desierto -> Zsan, Bdrh tierra áspera -> Vdrr, Bdsd desierto oscuro -> Zdrt.
- Cliffs: CBde y CBgr son naturales (Cliffs); los dos van al 0 de nuestro mapa (CZdi, natural). El 1 (CZlb) es de
  ciudad (rectos) y no se usa. El nibble 15 de sus vértices sin cliff también va a 0.
- Árboles BTtw (Barrens) -> ZTtw (árbol de las ruinas, 10 variaciones como el original).
- Doodads: los del juego tal cual, salvo:
  - cactus BPca (Barrens) -> ZPsh (arbusto de las ruinas);
  - ZPsh del original llevaba un modelo importado (AnimatedGrass.mdl) en su w3d; aquí queda el arbusto del juego;
  - fuera D000 (aldeano descuartizado importado) y D003 (farol importado): modelos que no traemos;
  - fuera las verjas DTg5/DTg7 (las abría su script): las dos salas del sureste quedan abiertas;
  - fuera el rayo de cinemática YOlb (CINE). Ningún modelo del juego del recorte tiene luz (chunk LITE revisado en
    los 132 .mdx: braseros, fogatas, farol y Pozo del Sol se quedan).
  Sin unidades, regiones, sonidos ni script del original.
Uso: grom_pegar.py DIR_MAPA DIR_GROM DIR_SALIDA
  DIR_MAPA: war3map.w3e/wpm/doo de la base (v32o); DIR_GROM: copia del original; salida: w3e, wpm y doo.
"""
import struct
import sys
from pathlib import Path

M, G, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
O.mkdir(parents=True, exist_ok=True)
OX, OY = 26, 20                      # vértice de la malla grande para (CX0, CY0)
CX0, CY0, CX1, CY1 = 7, 4, 88, 96
CINE = {'YOlb'}   # rayo de cinemática que destella sin parar
FUERA = {'D000', 'D003', 'DTg5', 'DTg7'}
CAMBIO = {'BTtw': 'ZTtw', 'BPca': 'ZPsh'}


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
    return b[:o], t, c, w, h, ox, oy, [bytearray(b[o + 7 * i:o + 7 * i + 7]) for i in range(w * h)]


cab, tM, cM, w, h, ox, oy, VM = lee_w3e(M / 'war3map.w3e')
_, tG, cG, wg, hg, oxg, oyg, VG = lee_w3e(G / 'war3map.w3e')
assert (w, h, ox, oy) == (353, 449, -15360., -31744.), (w, h, ox, oy)
assert (wg, hg, oxg, oyg) == (97, 97, -6144., -6144.)
assert cM == ['CZdi', 'CZlb'] and cG == ['CBde', 'CBgr'], (cM, cG)
TM = ['Zdrt', 'Zdtr', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Adrt', 'Agrs', 'Adrg', 'Ybtl',
      'Ysqd', 'Ygsb']
assert tM == TM, tM
assert tG == ['Bdrt', 'Bdrh', 'Bdrr', 'Bdrg', 'Bdsr', 'Bdsd', 'Bflr', 'Bgrr'], tG
equiv = {'Bgrr': 'Zgrs', 'Bflr': 'Zdtr', 'Bdsr': 'Zsan', 'Bdrh': 'Vdrr', 'Bdsd': 'Zdrt'}
DX = ox + OX * 128 - (oxg + CX0 * 128)
DY = oy + OY * 128 - (oyg + CY0 * 128)
assert (DX, DY) == (-6784., -23552.), (DX, DY)
# Dentro del área jugable de la malla grande (w3i: X -12928..27904, Y -29568..24064) con margen.
assert ox + OX * 128 >= -12928 + 512 and oy + OY * 128 >= -29568 + 256

wpm = (M / 'war3map.wpm').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4)
for y in range((OY - 4) * 4, (OY + CY1 - CY0 + 4) * 4):
    fila = wpm[16 + y * W4 + (OX - 4) * 4:16 + y * W4 + (OX + CX1 - CX0 + 4) * 4]
    assert all(f & 0x02 for f in fila), ('el hueco tiene paso en la fila', y)

V = list(VM)
usados = {}
for y in range(CY0, CY1 + 1):
    for x in range(CX0, CX1 + 1):
        v = bytearray(VG[y * wg + x])
        t = tG[v[4] & 15]
        usados[t] = usados.get(t, 0) + 1
        assert not v[4] & 0x40, 'agua'
        v[4] = (v[4] & 0xF0) | TM.index(equiv[t])
        v[6] &= 0x0F                       # cliff 0 (CZdi)
        V[(y - CY0 + OY) * w + (x - CX0 + OX)] = v
assert set(usados) <= set(equiv), usados
b = bytearray(cab)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

wpmG = (G / 'war3map.wpm').read_bytes()
w4, h4 = struct.unpack_from('<ii', wpmG, 8)
assert (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4)
pw = bytearray(wpm)
for py in range(CY0 * 4, CY1 * 4):
    for px in range(CX0 * 4, CX1 * 4):
        pw[16 + (py - CY0 * 4 + OY * 4) * W4 + (px - CX0 * 4 + OX * 4)] = wpmG[16 + py * w4 + px]
(O / 'war3map.wpm').write_bytes(bytes(pw))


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
x0w, x1w = oxg + CX0 * 128, oxg + CX1 * 128
y0w, y1w = oyg + CY0 * 128, oyg + CY1 * 128
hx0, hx1, hy0, hy1 = x0w + DX, x1w + DX, y0w + DY, y1w + DY
assert not any(hx0 - 512 <= struct.unpack_from('<f', r, 8)[0] <= hx1 + 512 and
               hy0 - 512 <= struct.unpack_from('<f', r, 12)[0] <= hy1 + 512 for r in RM), 'hueco con doodads'
eid = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos, cuenta, quitados = [], {}, {}
for r in RG:
    x, y = struct.unpack_from('<ff', r, 8)
    if not (x0w <= x <= x1w and y0w <= y <= y1w):
        continue
    tid = r[:4].decode('latin-1')
    if tid in FUERA or tid in CINE:
        quitados[tid] = quitados.get(tid, 0) + 1
        continue
    assert not tid.startswith(('D0', 'B0')), tid
    r = bytearray(r)
    if tid in CAMBIO:
        r[:4] = CAMBIO[tid].encode()
    struct.pack_into('<ff', r, 8, x + DX, y + DY)
    struct.pack_into('<i', r, len(r) - 4, eid)
    eid += 1
    cuenta[r[:4].decode()] = cuenta.get(r[:4].decode(), 0) + 1
    nuevos.append(r)
(O / 'war3map.doo').write_bytes(mg + struct.pack('<iii', ver, sub, len(RM) + len(nuevos)) + b''.join(RM) +
                                b''.join(nuevos) + colaM)
print('tiles', sorted(usados.items()))
print('doodads nuevos', len(nuevos), sorted(cuenta.items(), key=lambda x: -x[1])[:12])
print('quitados', sorted(quitados.items()))
print('desplazamiento', DX, DY, '; recorte X', hx0, '..', hx1, ', Y', hy0, '..', hy1)
