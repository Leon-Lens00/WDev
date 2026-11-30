#!/usr/bin/env python3
"""v26m (27/11/2026), sobre v26l: el terreno Zandalari en dos recortes dentro de la malla de Dev Mission.

Leon: "ese terreno al igual que del toy tendra 2 tramos para 2 waves". La plantilla (129 × 193 vértices, origen
-8192, -12288) no cabe entera en ningún hueco; sus dos zonas sí, por separado y sin ensanchar la malla (353 × 449,
origen -15360, -31744; ensanchar dejó la partida sin HUD con el Caribe):
- Selva (escenario 7): casillas x 67..121, y 35..155 de la plantilla (la región Butterfly_Region y su borde) al
  hueco del sureste, casilla (266, 30).
- Templo (escenario 8): casillas x 3..69, y 77..153 (la región Camera_Bounds del templo y su borde) al hueco del
  noreste, casilla (272, 268), entre la base militar (visión hasta Y 1792) y Gold Port (desde Y 12672).
Los dos huecos no tenían paso ni doodads (con dos casillas de margen) y quedan dentro del área jugable del w3i.
- w3e: alturas, agua, capas y cliffs tal cual (la plantilla usa CZdi y CZlb, como el mapa). Las 10 losetas que no
  están en la paleta pasan a las parecidas (tabla TILE). La loseta invisible Bdrg (Barrens_DirtGrass con alfa 0, que
  la plantilla usa a propósito bajo sus suelos de modelo) entra en la ranura 1, la del Dlav: los 134 vértices de lava
  del mapa (junto a VP, fuera de su visión) pasan a Zdrt.
- wpm/shd por subcasilla; fuera de la región jugable de cada recorte, sin paso (a pie, volando, construir).
- doo: los doodads de cada recorte movidos; tipos propios con códigos nuevos Yc../Bc.. en w3d/w3b (sin sonidos ni
  nombres), comunes a los dos recortes. Las piezas de OmniLightOrangeSmall (sólo una luz) no se colocan.
- imp: v26l + los de puntos/zandalari-terreno/imports.tsv.
Uso: zandalari_v26m.py BASE_DIR ZANDALARI_DIR SALIDA_DIR   (BASE_DIR con w3e, wpm, shd, doo, w3d, w3b, imp de v26l)
"""
import json
import sys
from collections import Counter
from pathlib import Path
from struct import pack, pack_into, unpack_from

BASE, SRC, OUT = map(Path, sys.argv[1:4])
# nombre: (recorte x0, y0, x1, y1 en casillas de la plantilla), casilla de destino, región jugable de la plantilla
RECORTES = {
    'selva': ((67, 35, 121, 155), (266, 30), (864., -7328., 6816., 7008.)),
    'templo': ((3, 77, 69, 153), (272, 268), (-7264., -2240., 192., 7136.)),
}
PALETA = ['Zdrt', 'Dlav', 'Zbks', 'Yrtl', 'Zsan', 'Vdrr', 'Yhdg', 'Zgrs', 'Zvin', 'Vgrt', 'Adrt', 'Agrs', 'Adrg',
          'Ybtl', 'Ysqd', 'Ygsb']
TILE = {
    'Zdrt': 'Zdrt', 'Zdtr': 'Zdrt', 'Zdrg': 'Adrg', 'Zbks': 'Zbks', 'Zsan': 'Zsan', 'Zbkl': 'Zbks', 'Ztil': 'Ysqd',
    'Zgrs': 'Zgrs', 'Zvin': 'Zvin', 'Bdrg': 'Bdrg', 'Vdrr': 'Vdrr', 'Vcrp': 'Vgrt', 'Vcbp': 'Zbks', 'Vstp': 'Ysqd',
    'Vgrs': 'Vgrt', 'Vrck': 'Vdrr',
}
SIN_LUZ = b'OmniLightOrangeSmall'


def terrain(path):
    data = path.read_bytes()
    assert data[:4] == b"W3E!" and unpack_from("<I", data, 4)[0] == 11
    n, = unpack_from("<I", data, 13)
    tiles = [data[i:i + 4].decode() for i in range(17, 17 + 4 * n, 4)]
    o = 17 + 4 * n
    c, = unpack_from("<I", data, o)
    cliffs = [data[o + 4 + 4 * i:o + 8 + 4 * i].decode() for i in range(c)]
    o += 4 + 4 * c
    w, h, x, y = unpack_from("<IIff", data, o)
    assert len(data) == o + 16 + w * h * 7
    return data, tiles, cliffs, w, h, x, y, o + 16


def doodads(data):
    assert data[:4] == b"W3do" and unpack_from("<II", data, 4) == (8, 11)
    count, = unpack_from("<I", data, 12)
    rows, pos = [], 16
    for _ in range(count):
        start = pos
        sets, = unpack_from("<I", data, pos + 42)
        pos += 46
        for _ in range(sets):
            items, = unpack_from("<I", data, pos)
            pos += 4 + items * 8
        pos += 4
        rows.append(data[start:pos])
    reserved, count = unpack_from("<II", data, pos)
    assert reserved == 0 and len(data) == pos + 8 + 16 * count
    return rows, [data[i:i + 16] for i in range(pos + 8, len(data), 16)]


def object_tables(data, levels):
    pos, tables = 4, []
    for _ in range(2):
        count, = unpack_from("<I", data, pos)
        pos += 4
        rows = []
        for _ in range(count):
            old, new, size = unpack_from("<4s4sI", data, pos)
            pos += 12
            fields = []
            for _ in range(size):
                start = pos
                field, kind = unpack_from("<4sI", data, pos)
                pos += 8 + levels
                if kind == 3:
                    end = data.index(0, pos) + 1
                else:
                    assert kind in (0, 1, 2), (field, kind)
                    end = pos + 4
                fields.append((field, kind, data[pos:end], data[start:end], data[end:end + 4]))
                pos = end + 4
            rows.append((old, new, fields))
        tables.append(rows)
    assert pos == len(data)
    return data[:4], tables


def object_bytes(version, tables):
    parts = [version]
    for table in tables:
        parts.append(pack("<I", len(table)))
        for base, new, fields in table:
            parts.append(pack("<4s4sI", base, new, len(fields)))
            parts.extend(raw + end for _, _, _, raw, end in fields)
    return b"".join(parts)


bd, bt, bc, bw, bh, bx, by, bo = terrain(BASE / "war3map.w3e")
sd, st, sc, sw, sh, sx, sy, so = terrain(SRC / "war3map.w3e")
assert (bw, bh, bx, by) == (353, 449, -15360., -31744.) and bc == ["CZdi", "CZlb"] and bt == PALETA
assert (sw, sh, sx, sy) == (129, 193, -8192., -12288.) and sc == ["CZdi", "CZlb"] and set(st) == set(TILE)
paleta = list(PALETA)
paleta[1] = 'Bdrg'

# --- w3e: la lava del mapa a Zdrt y Bdrg en su ranura ---
out = bytearray(bd)
k = 17 + 4
out[k:k + 4] = b'Bdrg'
lava = 0
for i in range(bw * bh):
    j = bo + 7 * i + 4
    if out[j] & 15 == 1:
        out[j] &= 0xF0
        lava += 1
assert lava == 134, lava

wpm = bytearray((BASE / "war3map.wpm").read_bytes())
shd = bytearray((BASE / "war3map.shd").read_bytes())
swpm = (SRC / "war3map.wpm").read_bytes()
sshd = (SRC / "war3map.shd").read_bytes()
W, Ws = (bw - 1) * 4, (sw - 1) * 4
assert len(wpm) == 16 + W * (bh - 1) * 4 and len(shd) == W * (bh - 1) * 4
assert len(swpm) == 16 + Ws * (sh - 1) * 4 and len(sshd) == Ws * (sh - 1) * 4

bm, bs = doodads((BASE / "war3map.doo").read_bytes())
sm, ss = doodads((SRC / "war3map.doo").read_bytes())
assert ss == []
np_ = max(unpack_from("<I", r, len(r) - 4)[0] for r in bm) + 1

# --- w3d / w3b: tipos propios de la plantilla con códigos nuevos ---
used = {r[:4] for r in bm}
renamed, sin_luz, tablas = {}, set(), {}
tipos = {r[:4] for r in sm}
for name, level, prefix in (("war3map.w3d", 8, b"Yc"), ("war3map.w3b", 0, b"Bc")):
    version, dest = object_tables((BASE / name).read_bytes(), level)
    assert object_bytes(version, dest) == (BASE / name).read_bytes()
    tablas[name] = (version, dest)
    used.update(new if any(new) else old for t in dest for old, new, _ in t)
for name, level, prefix in (("war3map.w3d", 8, b"Yc"), ("war3map.w3b", 0, b"Bc")):
    version, dest = tablas[name]
    sv, src = object_tables((SRC / name).read_bytes(), level)
    assert sv == version
    defs = {new if any(new) else old: (old, fields) for t in src for old, new, fields in t}
    for typ in sorted(tipos & defs.keys()):
        parent, fields = defs[typ]
        if any(f in (b'dfil', b'bfil') and SIN_LUZ.lower() in v.lower() for f, _, v, _, _ in fields):
            sin_luz.add(typ)
            continue
        code = next(prefix + f"{n:02X}".encode() for n in range(256) if prefix + f"{n:02X}".encode() not in used)
        used.add(code)
        renamed[typ] = code
        kept = [(f, k, v, raw, code if any(end) else end) for f, k, v, raw, end in fields
                if f not in {b"dsnd", b"bsnd", b"bdsn", b"bnam", b"dnam"}]
        dest[1].append((parent, code, kept))
    (OUT / name).write_bytes(object_bytes(version, dest))
assert len(sin_luz) == 1, sin_luz

datos = {}
usados = Counter()
for nombre, ((x0, y0, x1, y1), (ax, ay), juego) in RECORTES.items():
    cw, ch = x1 - x0, y1 - y0
    DX, DY = bx + ax * 128 - (sx + x0 * 128), by + ay * 128 - (sy + y0 * 128)
    zona = (bx + ax * 128, by + ay * 128, bx + (ax + cw) * 128, by + (ay + ch) * 128)
    assert -12928 <= zona[0] and zona[2] <= 27904 and -29568 <= zona[1] and zona[3] <= 24064, zona  # límites de cámara del w3i
    # w3e
    for y in range(ch + 1):
        for x in range(cw + 1):
            v = bytearray(sd[so + 7 * ((y0 + y) * sw + x0 + x):so + 7 * ((y0 + y) * sw + x0 + x) + 7])
            t = st[v[4] & 15]
            usados[t] += 1
            v[4] = v[4] & 0xF0 | paleta.index(TILE[t])
            k = bo + 7 * ((ay + y) * bw + ax + x)
            out[k:k + 7] = v
    # wpm y shd; jugable = región de la plantilla en subcasillas
    jx0, jx1 = int((juego[0] - sx) // 32), int(-(-(juego[2] - sx) // 32))
    jy0, jy1 = int((juego[1] - sy) // 32), int(-(-(juego[3] - sy) // 32))
    for y in range(ch * 4):
        k = 16 + (ay * 4 + y) * W + ax * 4
        assert all(v & 2 for v in wpm[k:k + cw * 4]), (nombre, y)            # el hueco no tenía paso
        sy4 = y0 * 4 + y
        fila = swpm[16 + sy4 * Ws + x0 * 4:16 + sy4 * Ws + x1 * 4]
        wpm[k:k + cw * 4] = bytes(v if jx0 <= x0 * 4 + x < jx1 and jy0 <= sy4 < jy1 else v | 14
                                  for x, v in enumerate(fila))
        k = (ay * 4 + y) * W + ax * 4
        shd[k:k + cw * 4] = sshd[sy4 * Ws + x0 * 4:sy4 * Ws + x1 * 4]
    # doodads
    # Ningún doodad del mapa dentro del recorte (el más cercano al templo, un árbol ATtr de la base militar, a una
    # casilla de su borde sur).
    dentro = [r[:4] for r in bm if zona[0] <= unpack_from("<f", r, 8)[0] <= zona[2]
              and zona[1] <= unpack_from("<f", r, 12)[0] <= zona[3]]
    assert dentro == [], (nombre, len(dentro))
    sz = (sx + x0 * 128, sy + y0 * 128, sx + x1 * 128, sy + y1 * 128)
    n = quitadas = 0
    for r in sm:
        x, y = unpack_from("<ff", r, 8)
        if not (sz[0] <= x < sz[2] and sz[1] <= y < sz[3]):
            continue
        if r[:4] in sin_luz:
            quitadas += 1
            continue
        row = bytearray(r)
        row[:4] = renamed.get(r[:4], r[:4])
        pack_into("<ff", row, 8, x + DX, y + DY)
        pack_into("<I", row, len(row) - 4, np_)
        np_ += 1
        n += 1
        bm.append(bytes(row))
    jug = (juego[0] + DX, juego[1] + DY, juego[2] + DX, juego[3] + DY)
    datos[nombre] = {'casillas': [ax, ay, ax + cw, ay + ch], 'zona': zona, 'jugable': jug, 'DX': DX, 'DY': DY,
                     'doodads': n, 'sin_luz': quitadas}
    print(f"{nombre}: casillas x {ax}..{ax + cw}, y {ay}..{ay + ch}; DX {DX:.0f}, DY {DY:.0f}; jugable "
          f"{tuple(round(v) for v in jug)}; {n} doodads ({quitadas} luces fuera)")

(OUT / "war3map.w3e").write_bytes(bytes(out))
(OUT / "war3map.wpm").write_bytes(bytes(wpm))
(OUT / "war3map.shd").write_bytes(bytes(shd))
hd = (BASE / "war3map.doo").read_bytes()[:12]
(OUT / "war3map.doo").write_bytes(hd + pack("<I", len(bm)) + b"".join(bm) + pack("<II", 0, len(bs)) + b"".join(bs))

imp = (BASE / "war3map.imp").read_bytes()
ver, n = unpack_from("<II", imp)
assert ver == 1
filas = [l.split("\t")[0] for l in (SRC / "imports.tsv").read_text(encoding='utf-8').splitlines() if l]
(OUT / "war3map.imp").write_bytes(pack("<II", 1, n + len(filas)) + imp[8:] +
                                  b"".join(b"\r" + f.encode("utf-8") + b"\0" for f in filas))
(OUT / "zandalari.json").write_text(json.dumps(datos, indent=1))
print("losetas de la plantilla:", dict(usados), "| lava del mapa a Zdrt:", lava)
print(len(renamed), "tipos con código nuevo;", len(filas), "imports; doodads del mapa", len(bm))
