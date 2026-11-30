#!/usr/bin/env python3
"""v26f (27/11/2026), sobre v26e: el terreno completo de The Caribbean v1.10.2 dentro de la malla de Dev Mission.

Leon: "si no en nuestro ultimo mapa que fue 26e traete el terreno y partamos desde ahi". El build del otro agente
(devmission-caribbean/completo) ensanchaba la malla 128 columnas al oeste y su partida salía sin interfaz; aquí la
malla no cambia (353 × 449, origen -15360, -31744): el Caribe (96 × 160 casillas) va al hueco libre del suroeste,
casillas x 12..108, y 14..174 (0 casillas con paso en x 8..112, y 10..178 de v26e). Su zona jugable (márgenes del w3i
6/6/4/8) queda dentro de bj_mapInitialPlayableArea de v26e (X >= -13440, Y >= -29824).

- w3e: alturas, agua y capas tal cual; tiles al parecido de los 16 del mapa (tabla TILE, la del otro agente); todo
  cliff del recorte al índice 0 = CZdi (Cliffs, deformes), como CAdi/CAgr del original (no CZlb, rectos: fallo v26a).
- wpm/shd por casilla; lo que queda fuera de la zona jugable del original, sin paso (a pie, volando, construir).
- doo: todos los doodads del original movidos (DX, DY); sus tipos propios con códigos nuevos Yc../Bc.. en w3d/w3b
  (sin sonidos ni nombres); doodads especiales por casilla corridos al destino.
- imp: v26e + los 189 imports de puntos/caribe-terreno/imports.tsv (modelos del recorte y sus texturas).
Lectura de w3e/doo/w3d/w3b según devmission-caribbean/scripts/terreno.py (otro agente), con sus mismas comprobaciones.
Uso: caribe_v26f.py BASE_DIR CARIBE_DIR SALIDA_DIR   (BASE_DIR con w3e, wpm, shd, doo, w3d, w3b, imp de v26e)
"""
import sys
from collections import Counter
from pathlib import Path
from struct import pack, pack_into, unpack_from

BASE, SRC, OUT = map(Path, sys.argv[1:4])
DEST = (12, 14)                  # casilla del rincón suroeste del Caribe en la malla
JUEGO = (6, 4, 90, 152)          # zona jugable del original en casillas (x0, y0, x1, y1), del w3i
TILE = {
    "Adrt": "Adrt", "Adrd": "Zdrt", "Agrs": "Agrs", "Agrd": "Vgrt", "Adrg": "Adrg",
    "Zsan": "Zsan", "Wdrt": "Zdrt", "Wdro": "Vdrr", "Alvd": "Zvin", "cNc1": "Vdrr",
    "Nsnr": "Ysqd", "Bdrt": "Zdrt", "Bdrh": "Zdrt", "cOc1": "Yhdg",
}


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
assert (bw, bh, bx, by) == (353, 449, -15360., -31744.) and bc == ["CZdi", "CZlb"]
assert (sw, sh, sx, sy) == (97, 161, -8192., -12288.) and sc == ["CAdi", "CAgr"]
ax, ay = DEST
cw, ch = sw - 1, sh - 1                      # 96 × 160 casillas
DX, DY = bx + ax * 128 - sx, by + ay * 128 - sy
assert DX % 128 == 0 and DY % 128 == 0
jx0, jy0 = bx + (ax + JUEGO[0]) * 128, by + (ay + JUEGO[1]) * 128
assert jx0 >= -13440 and jy0 >= -29824, (jx0, jy0)  # dentro de bj_mapInitialPlayableArea de v26e

# --- w3e ---
out = bytearray(bd)
usados, cliffs = Counter(), 0
for y in range(sh):
    for x in range(sw):
        v = bytearray(sd[so + 7 * (y * sw + x):so + 7 * (y * sw + x) + 7])
        t = st[v[4] & 15]
        usados[t] += 1
        v[4] = v[4] & 0xF0 | bt.index(TILE[t])
        if v[6] >> 4:
            cliffs += 1
        v[6] &= 15                            # cliff 0 = CZdi
        k = bo + 7 * ((ay + y) * bw + ax + x)
        out[k:k + 7] = v
(OUT / "war3map.w3e").write_bytes(bytes(out))

# --- wpm y shd ---
for name, off in (("war3map.wpm", 16), ("war3map.shd", 0)):
    b = bytearray((BASE / name).read_bytes())
    s = (SRC / name).read_bytes()
    W, Ws = (bw - 1) * 4, cw * 4
    assert len(b) == off + W * (bh - 1) * 4 and len(s) == off + Ws * ch * 4
    for y in range(ch * 4):
        k = off + (ay * 4 + y) * W + ax * 4
        if off:
            assert all(v & 2 for v in b[k:k + Ws]), y        # el hueco no tenía paso
            fila = bytes(v if JUEGO[0] * 4 <= x < JUEGO[2] * 4 and JUEGO[1] * 4 <= y < JUEGO[3] * 4 else v | 14
                         for x, v in enumerate(s[off + y * Ws:off + (y + 1) * Ws]))
        else:
            fila = s[off + y * Ws:off + (y + 1) * Ws]
        b[k:k + Ws] = fila
    (OUT / name).write_bytes(bytes(b))

# --- doodads, w3d, w3b ---
bm, bs = doodads((BASE / "war3map.doo").read_bytes())
sm, ss = doodads((SRC / "war3map.doo").read_bytes())
zona = (bx + ax * 128, by + ay * 128, bx + (ax + cw) * 128, by + (ay + ch) * 128)
jx1, jy1 = bx + (ax + JUEGO[2]) * 128, by + (ay + JUEGO[3]) * 128
dentro = [(r[:4], unpack_from("<ff", r, 8)) for r in bm
          if zona[0] <= unpack_from("<f", r, 8)[0] <= zona[2] and zona[1] <= unpack_from("<f", r, 12)[0] <= zona[3]]
# Sólo 11 bloqueadores de paso de v26e en el rincón noreste del recorte, fuera de la zona jugable del Caribe.
assert len(dentro) == 11 and all(t == b"YTfb" and not (jx0 <= x <= jx1 and jy0 <= y <= jy1) for t, (x, y) in dentro)
np_ = max(unpack_from("<I", r, len(r) - 4)[0] for r in bm) + 1
used = {r[:4] for r in bm}
tipos = {r[:4] for r in sm}
renamed = {}
for name, level, prefix in (("war3map.w3d", 8, b"Yc"), ("war3map.w3b", 0, b"Bc")):
    version, dest = object_tables((BASE / name).read_bytes(), level)
    assert object_bytes(version, dest) == (BASE / name).read_bytes()
    sv, src = object_tables((SRC / name).read_bytes(), level)
    assert sv == version
    used.update(new if any(new) else old for t in dest for old, new, _ in t)
    defs = {new if any(new) else old: (old, fields) for t in src for old, new, fields in t}
    for typ in sorted(tipos & defs.keys()):
        code = next(prefix + f"{n:02X}".encode() for n in range(256) if prefix + f"{n:02X}".encode() not in used)
        used.add(code)
        renamed[typ] = code
        parent, fields = defs[typ]
        kept = [(f, k, v, raw, code if any(end) else end) for f, k, v, raw, end in fields
                if f not in {b"dsnd", b"bsnd", b"bdsn", b"bnam", b"dnam"}]
        dest[1].append((parent, code, kept))
    (OUT / name).write_bytes(object_bytes(version, dest))
for i, r in enumerate(sm):
    row = bytearray(r)
    x, y = unpack_from("<ff", row, 8)
    row[:4] = renamed.get(r[:4], r[:4])
    pack_into("<ff", row, 8, x + DX, y + DY)
    pack_into("<I", row, len(row) - 4, np_ + i)
    bm.append(bytes(row))
ocupadas = {unpack_from("<ii", r, 8) for r in bs}
for r in ss:
    x, y = unpack_from("<ii", r, 8)
    assert 0 <= x < cw and 0 <= y < ch and (ax + x, ay + y) not in ocupadas
    bs.append(r[:8] + pack("<ii", ax + x, ay + y))
hd = (BASE / "war3map.doo").read_bytes()[:12]
(OUT / "war3map.doo").write_bytes(hd + pack("<I", len(bm)) + b"".join(bm) + pack("<II", 0, len(bs)) + b"".join(bs))

# --- imp ---
imp = (BASE / "war3map.imp").read_bytes()
ver, n = unpack_from("<II", imp)
assert ver == 1
filas = [l.split("\t")[0] for l in (SRC / "imports.tsv").read_text().splitlines() if l]
(OUT / "war3map.imp").write_bytes(pack("<II", 1, n + len(filas)) + imp[8:] +
                                  b"".join(b"\r" + f.encode("utf-8") + b"\0" for f in filas))

print(f"Caribe en casillas x {ax}..{ax + cw}, y {ay}..{ay + ch}; DX {DX:.0f}, DY {DY:.0f}; jugable desde ({jx0:.0f}, {jy0:.0f})")
print("tiles:", dict(usados), "| vértices con cliff a CZdi:", cliffs)
print(len(sm), "doodads,", len(ss), "especiales,", len(renamed), "tipos con código nuevo,", len(filas), "imports")
