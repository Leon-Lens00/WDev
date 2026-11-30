#!/usr/bin/env python3
"""Pega la zona militar de Toy Soldiers 1.56 en el hueco libre al este de Swamped (v26a, 27/11/2026).

Leon: "pasaremos al siguiente terreno, /home/snz/Descargas/Toys aqui, toma cualquiera, vamos a copiar su terreno".
Mapa elegido: toysoldiers_156 - Open.w3x (copia en puntos/toys156-terreno). Malla y origen sin cambios (353 x 449,
-15360, -31744): nada de lo que existe se mueve.
- Recorte de Toys (161 x 97 vértices, origen -6144, -6144): vértices x 41..158, y 0..96. El vértice (41, 0) va en el
  (218, 186) de la malla grande: +13440 en X, -1792 en Y. El trozo izquierdo de Toys (selección) queda fuera.
- Casillas con paso: las de Toys x 41..156, y 3..89 (márgenes del original). El resto, sin paso.
- Tiles (los 16 de la malla ya están ocupados): Adrt -> Zdrt, Adrd -> Ydrt, Agrs/Adrg -> Zgrs, Arck -> Vdrr,
  Agrd/Vgrs -> Vgrt, Alvd/Avin -> Zvin, Dlav -> Dlav. Cliffs CAdi -> CZdi, CAgr -> CZlb (mismos índices 0 y 1).
- Doodads de Toys dentro del recorte con sus tipos del juego. Los propios de Toys, con códigos nuevos en w3d/w3b:
  D002 -> Dzt2 (taller), D004 -> Dzt4 (tejado), D005 -> Dzt5 (polvorín), D007 -> Dzt7 (barriles), D00A -> DztA
  (montaña ArathiRock importada), LPrs -> Dzt0 (la hierba de Toys: reemplazaba el modelo del junco, que Swamped usa
  con el suyo), OOob -> Dzt9 (obstáculo con otro modelo), B009 -> Bzt9 (tanque destruido importado). Sin brillos
  (D003), luces (D006), sonidos (D008/D009), caja negra (D000), sombras (B00A), manchas (B004/B005/B007) ni logotipo
  (B00B-B00F). ATtr, CPbs, YPbs, ZWsw y NOfp quedan con los datos de nuestro mapa (sin los tintes ni sonidos de Toys).
- w3i: igual (el hueco ya está dentro del área jugable).
Uso: toys_pegar.py DIR_MAPA DIR_TOYS DIR_SALIDA
  DIR_MAPA: war3map.w3e/wpm/shd/doo/w3d/w3b/imp de la base (w3b e imp ya con los pingüinos); DIR_TOYS: los cuatro
  de terreno de Toys e imp/; salida: los siete e imports.tsv (ruta en el mapa, archivo dentro de DIR_TOYS/imp).
"""
import struct
import sys
from pathlib import Path

M, G, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
O.mkdir(parents=True, exist_ok=True)
OX, OY = 218, 186                     # vértice de la malla grande para el vértice (CX0, CY0) de Toys
CX0, CY0, CX1, CY1 = 41, 0, 158, 96    # recorte de Toys en vértices (incluidos)
JUG = (41, 3, 157, 90)                 # casillas de Toys con paso (x0, y0, x1, y1), extremos x1/y1 excluidos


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
assert (wg, hg, oxg, oyg) == (161, 97, -6144., -6144.)
assert cM == ['CZdi', 'CZlb'] and cG == ['CAdi', 'CAgr'], (cM, cG)
assert tM == ['Zdrt', 'Dlav', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Ydrt', 'Ydtr', 'Yblm',
              'Ybtl', 'Ysqd', 'Ygsb'], tM
assert tG == ['Adrt', 'Adrd', 'Agrs', 'Arck', 'Agrd', 'Adrg', 'Alvd', 'Vgrs', 'Avin', 'Dlav'], tG
DX = ox + OX * 128 - (oxg + CX0 * 128)
DY = oy + OY * 128 - (oyg + CY0 * 128)
assert (DX, DY) == (13440., -1792.), (DX, DY)
assert OX + (CX1 - CX0) <= w - 1 - 15 and OY + (CY1 - CY0) <= 300

# El hueco tiene que estar vacío: sin casillas con paso ni doodads.
wpm = (M / 'war3map.wpm').read_bytes()
W4, H4 = struct.unpack_from('<ii', wpm, 8)
assert (W4, H4) == ((w - 1) * 4, (h - 1) * 4)
for y in range(OY * 4, (OY + CY1 - CY0) * 4):
    fila = wpm[16 + y * W4 + OX * 4:16 + y * W4 + (OX + CX1 - CX0) * 4]
    assert all(f & 0x02 for f in fila), ('el hueco tiene paso en la fila', y)

equiv = {'Adrt': 'Zdrt', 'Adrd': 'Ydrt', 'Agrs': 'Zgrs', 'Adrg': 'Zgrs', 'Arck': 'Vdrr', 'Agrd': 'Vgrt',
         'Vgrs': 'Vgrt', 'Alvd': 'Zvin', 'Avin': 'Zvin', 'Dlav': 'Dlav'}
mapa_t = {i: tM.index(equiv[t]) for i, t in enumerate(tG)}
assert all(v[6] >> 4 <= 1 and v[4] & 15 < len(tG) for v in VG)

V = list(VM)
for y in range(CY0, CY1 + 1):
    for x in range(CX0, CX1 + 1):
        v = bytearray(VG[y * wg + x])
        v[4] = (v[4] & 0xF0) | mapa_t[v[4] & 15]
        V[(y - CY0 + OY) * w + (x - CX0 + OX)] = v
b = bytearray(cab)
for v in V:
    b += v
(O / 'war3map.w3e').write_bytes(bytes(b))

# Pathing (4 x 4 por casilla) y sombras.
shd = (M / 'war3map.shd').read_bytes()
wpmG = (G / 'war3map.wpm').read_bytes()
shdG = (G / 'war3map.shd').read_bytes()
w4, h4 = struct.unpack_from('<ii', wpmG, 8)
assert (w4, h4) == ((wg - 1) * 4, (hg - 1) * 4) and len(shd) == W4 * H4 and len(shdG) == w4 * h4
pw, ps = bytearray(wpm), bytearray(shd)
x0j, y0j, x1j, y1j = (c * 4 for c in JUG)
for py in range(CY0 * 4, CY1 * 4):
    for px in range(CX0 * 4, CX1 * 4):
        f = wpmG[16 + py * w4 + px]
        if not (x0j <= px < x1j and y0j <= py < y1j):
            f |= 0x0E
        k = (py - CY0 * 4 + OY * 4) * W4 + (px - CX0 * 4 + OX * 4)
        pw[16 + k] = f
        ps[k] = shdG[py * w4 + px]
(O / 'war3map.wpm').write_bytes(bytes(pw))
(O / 'war3map.shd').write_bytes(bytes(ps))


# --- objetos: w3d (doodads, con variación) y w3b (destructibles) ---
def lee_obj(b, opt):
    i, tablas = 4, []
    for _ in range(2):
        n = struct.unpack_from('<I', b, i)[0]
        i += 4
        filas = []
        for _ in range(n):
            base, nuevo = b[i:i + 4], b[i + 4:i + 8]
            m = struct.unpack_from('<I', b, i + 8)[0]
            i += 12
            mods = []
            for _ in range(m):
                cid, ty = b[i:i + 4], struct.unpack_from('<I', b, i + 4)[0]
                i += 8
                extra = b''
                if opt:
                    extra = b[i:i + 8]
                    i += 8
                if ty == 3:
                    j = b.index(b'\0', i)
                    v = b[i:j]
                    i = j + 1
                else:
                    v = b[i:i + 4]
                    i += 4
                mods.append((cid, ty, extra, v, b[i:i + 4]))
                i += 4
            filas.append((base, nuevo, mods))
        tablas.append(filas)
    assert i == len(b), (i, len(b))
    return struct.unpack_from('<I', b, 0)[0], tablas


def escribe_obj(ver, tablas):
    out = [struct.pack('<I', ver)]
    for filas in tablas:
        out.append(struct.pack('<I', len(filas)))
        for base, nuevo, mods in filas:
            out.append(base + nuevo + struct.pack('<I', len(mods)))
            for cid, ty, extra, v, fin in mods:
                out.append(cid + struct.pack('<I', ty) + extra + (v + b'\0' if ty == 3 else v) + fin)
    return b''.join(out)


def campo(cid, valor, var=0, fin=b'\0\0\0\0', opt=True):
    if isinstance(valor, str):
        ty, v = 3, valor.encode()
    elif isinstance(valor, float):
        ty, v = 2, struct.pack('<f', valor)
    else:
        ty, v = 0, struct.pack('<i', valor)
    return (cid.encode(), ty, struct.pack('<ii', var, 0) if opt else b'', v, fin)


# Doodads nuevos: (código, base, nombre, campos (código, valor, variación)). Tipos como en DoodadMetaData:
# int/bool -> 0, unreal -> 2 (todos los reales de aquí), texto -> 3. Los valores salen del w3d de Toys
# (wc3ctl object export, 27/11/2026) sin sonidos ni nombres TRIGSTR.
DOOD = [
    ('Dzt0', 'LPrs', 'Hierba (Toys)', [('dfil', 'war3mapImported\\ToysHierba', 0), ('dvar', 3, 0),
                                        ('dmis', 1.2, 0), ('dmas', 2.0, 0), ('dtil', '*', 0),
                                        ('dvr1', 200, 1), ('dvb1', 200, 1), ('dvr1', 175, 2),
                                        ('dvb1', 200, 2), ('dvr1', 150, 3), ('dvb1', 200, 3)]),
    ('Dzt2', 'NObt', 'Muro - taller (Toys)', [('dfil', 'buildings\\human\\Workshop\\Workshop.mdl', 0),
                                               ('dmis', 0.1, 0), ('dmas', 5.0, 0), ('dsel', 0.5, 0), ('dshf', 1, 0),
                                               ('dvr1', 150, 1), ('dvg1', 150, 1), ('dvb1', 200, 1)]),
    ('Dzt4', 'NObt', 'Muro - tejado (Toys)',
     [('dfil', 'buildings\\other\\CityBuildingSmall0_1\\CityBuildingSmall0_1.mdl', 0), ('dmis', 0.1, 0),
      ('dmas', 5.0, 0), ('dsel', 0.5, 0), ('dshf', 1, 0)]),
    ('Dzt5', 'NObt', 'Muro - polvorín (Toys)', [('dfil', 'buildings\\other\\AmmoDump\\AmmoDump.mdl', 0),
                                                 ('danf', 1, 0), ('dmis', 0.1, 0), ('dmas', 5.0, 0),
                                                 ('dsel', 0.5, 0), ('dshf', 1, 0),
                                                 ('dvr1', 64, 1), ('dvg1', 72, 1), ('dvb1', 72, 1)]),
    ('Dzt7', 'NObt', 'Muro - barriles (Toys)', [('dfil', 'Buildings\\Other\\BarrelsUnit1\\BarrelsUnit1.mdl', 0),
                                                 ('dmis', 0.1, 0), ('dmas', 10.0, 0), ('dsel', 0.5, 0),
                                                 ('dshf', 1, 0), ('dvr1', 175, 1), ('dvg1', 200, 1),
                                                 ('dvb1', 200, 1)]),
    ('DztA', 'NObt', 'Montaña (Toys)', [('dfil', 'war3mapImported\\ToysArathiRock.mdl', 0), ('dcat', 'E', 0),
                                         ('dmis', 1.0, 0), ('dmas', 4.0, 0), ('dsel', 0.5, 0), ('dshf', 1, 0),
                                         ('dvr1', 164, 1), ('dvb1', 132, 1)]),
    ('Dzt9', 'OOob', 'Obstáculo (Toys)', [('dfil', 'Doodads\\Outland\\Props\\Obstacle\\Obstacle0.mdl', 0),
                                           ('dvar', 1, 0), ('dmis', 1.4, 0), ('dmas', 1.4, 0), ('dtil', '*', 0),
                                           ('dvr1', 16, 1), ('dvb1', 200, 1)]),
]
DEST = [('Bzt9', 'XTbd', 'Tanque destruido (Toys)',
         [('bfil', 'war3mapImported\\ToysTanque.mdl'), ('bfvi', 1), ('bfxr', -1.0), ('bmap', 100.0),
          ('bmar', 100.0), ('bmas', 2.0), ('bmis', 2.0), ('bonc', 1),
          ('bptd', 'PathTextures\\4x4SimpleSolid.tga'), ('bptx', 'PathTextures\\4x4SimpleSolid.tga'),
          ('bvar', 1), ('bvcb', 128), ('bvcg', 128), ('bvcr', 128)])]
CAMBIO = {'D002': 'Dzt2', 'D004': 'Dzt4', 'D005': 'Dzt5', 'D007': 'Dzt7', 'D00A': 'DztA', 'LPrs': 'Dzt0',
          'OOob': 'Dzt9', 'B009': 'Bzt9'}
QUITAR = {'D000', 'D003', 'D006', 'D008', 'D009', 'B00A', 'B004', 'B005', 'B007', 'B00B', 'B00C', 'B00D', 'B00E',
          'B00F'}
IMPORTS = [('war3mapImported\\ToysHierba0.mdx', 'RiverRushes0.mdx'),
           ('war3mapImported\\ToysHierba1.mdx', 'RiverRushes1.mdx'),
           ('war3mapImported\\ToysHierba2.mdx', 'RiverRushes2.mdx'),
           ('war3mapImported\\ToysArathiRock.mdx', 'ArathiRock.mdx'),
           ('war3mapImported\\ToysTanque.mdx', 'Tank.mdx'),
           ('Textures\\M1A2Abrams.blp', 'M1A2Abrams.blp')]

ver_d, td = lee_obj((M / 'war3map.w3d').read_bytes(), True)
assert escribe_obj(ver_d, td) == (M / 'war3map.w3d').read_bytes()
ver_b, tb = lee_obj((M / 'war3map.w3b').read_bytes(), False)
assert escribe_obj(ver_b, tb) == (M / 'war3map.w3b').read_bytes()
usados = {r[1].decode() for t in td + tb for r in t} | {r[0].decode() for t in td + tb for r in t}
for cod, base, nom, campos in DOOD:
    assert cod not in usados, cod
    c = cod.encode()
    td[1].append((base.encode(), c, [campo('dnam', nom)] + [campo(k, v, var) for k, v, var in campos]))
for cod, base, nom, campos in DEST:
    assert cod not in usados, cod
    c = cod.encode()
    tb[1].append((base.encode(), c, [campo('bnam', nom, fin=c, opt=False)] +
                  [campo(k, v, fin=c, opt=False) for k, v in campos]))
(O / 'war3map.w3d').write_bytes(escribe_obj(ver_d, td))
(O / 'war3map.w3b').write_bytes(escribe_obj(ver_b, tb))
(O / 'imports.tsv').write_text(''.join(f'{a}\t{b}\n' for a, b in IMPORTS))
imp = (M / 'war3map.imp').read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp) and not {a for a, _ in IMPORTS} & set(nombres)
(O / 'war3map.imp').write_bytes(struct.pack('<II', 1, n + len(IMPORTS)) + imp[8:] +
                                b''.join(bytes([13]) + a.encode() + b'\0' for a, _ in IMPORTS))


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
hx0, hx1 = ox + OX * 128, ox + (OX + CX1 - CX0) * 128
hy0, hy1 = oy + OY * 128, oy + (OY + CY1 - CY0) * 128
for r in RM:
    x, y = struct.unpack_from('<ff', r, 8)
    assert not (hx0 <= x < hx1 and hy0 <= y < hy1), ('doodad en el hueco', bytes(r[:4]), x, y)
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevos, cuenta = [], {}
for r in RG:
    t = bytes(r[:4]).decode()
    x, y = struct.unpack_from('<ff', r, 8)
    if t in QUITAR or not (x0w <= x < x1w and y0w <= y < y1w):
        continue
    t = CAMBIO.get(t, t)
    r[:4] = t.encode()
    struct.pack_into('<ff', r, 8, x + DX, y + DY)
    struct.pack_into('<i', r, len(r) - 4, sig)
    sig += 1
    nuevos.append(r)
    cuenta[t] = cuenta.get(t, 0) + 1
assert not set(cuenta) & (set(CAMBIO) | QUITAR) and len(nuevos) > 900, len(nuevos)

vE, nE = struct.unpack_from('<ii', colaM, 0)
assert len(colaM) == 8 + 16 * nE
vG, nG = struct.unpack_from('<ii', colaG, 0)
assert len(colaG) == 8 + 16 * nG
esp = [colaM[8 + 16 * i:24 + 16 * i] for i in range(nE)]
for i in range(nG):
    e = bytearray(colaG[8 + 16 * i:24 + 16 * i])
    z, cx, cy = struct.unpack_from('<iii', e, 4)
    if CX0 <= cx < CX1 and CY0 <= cy < CY1:
        struct.pack_into('<ii', e, 8, cx - CX0 + OX, cy - CY0 + OY)
        esp.append(e)
d = bytearray(mg) + struct.pack('<iii', ver, sub, len(RM) + len(nuevos))
for r in RM + nuevos:
    d += r
d += struct.pack('<ii', vE, len(esp)) + b''.join(esp)
(O / 'war3map.doo').write_bytes(bytes(d))
print('Toys pegado:', len(nuevos), 'doodads,', len(esp) - nE, 'especiales; X', hx0, hx1, 'Y', hy0, hy1)
print('con paso X', oxg + JUG[0] * 128 + DX, oxg + JUG[2] * 128 + DX, 'Y', oyg + JUG[1] * 128 + DY,
      oyg + JUG[3] * 128 + DY)
print('tipos:', ' '.join(f'{k}:{v}' for k, v in sorted(cuenta.items(), key=lambda kv: -kv[1])))
