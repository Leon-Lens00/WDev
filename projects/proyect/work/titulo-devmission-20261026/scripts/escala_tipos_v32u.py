"""v32u (06/12/2026): que ninguna pieza del decorado quede fuera del rango de escala de su tipo.

El juego y el editor limitan la escala de cada doodad/destructible al rango de su tipo (minScale/maxScale del SLK, o
dmis/dmas, bmis/bmas si el tipo es propio). Al traer terrenos de otro mapa (Overcraft, ESD, Battlegrounds) los tipos
propios del original pasaron a tipos del juego o perdieron su rango, y el decorado sale con otro tamaño.
Para las piezas dentro de las cajas dadas:
- tipo propio del mapa (w3d/w3b) cuyo rango no cubre sus piezas: se le pone el rango que las cubre (mín. y máx.
  reales; si el tipo se usa también fuera de las cajas, el rango sólo se amplía);
- tipo del juego con piezas fuera de rango: tipo propio nuevo (prefijo PREF_D / PREF_B + número) con ese rango, y esas
  piezas pasan a él; las que estaban dentro del rango siguen en el tipo del juego.
Uso: escala_tipos_v32u.py DIR_MAPA DIR_SLK SALIDA PREF_D PREF_B x0,y0,x1,y1 [...]   (cajas en casillas, inclusive)
  DIR_MAPA: war3map.doo, w3d, w3b, w3e (origen); DIR_SLK: dd.slk (DestructableData) y doodads.slk (Doodads).
"""
import collections
import struct
import sys
from pathlib import Path

MA, SL, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PD, PB = sys.argv[4], sys.argv[5]
CAJAS = [tuple(int(v) for v in c.split(',')) for c in sys.argv[6:]]
OUT.mkdir(parents=True, exist_ok=True)


def slk(p):
    cols, rows, cur = {}, {}, None
    for l in p.read_text(encoding='latin-1').splitlines():
        fs = l.split(';')
        if fs[0] != 'C':
            continue
        x = k = None
        for t in fs[1:]:
            if t[:1] == 'Y':
                cur = int(t[1:])
            elif t[:1] == 'X':
                x = int(t[1:])
            elif t[:1] == 'K':
                k = t[1:].strip('"')
        if x is None:
            continue
        if cur == 1:
            cols[x] = k
        else:
            rows.setdefault(cur, {})[cols.get(x)] = k
    return {r.get(cols[1]): r for r in rows.values()}


def lee_obj(b, opt):
    """[(base, nuevo, [(campo, tipo, nivel, dato, valor_bytes)])] de la tabla de propios; y (inicio, n) de esa tabla."""
    assert struct.unpack_from('<I', b, 0)[0] == 2
    o = 4
    tablas = []
    for _ in range(2):
        ini = o
        n = struct.unpack_from('<I', b, o)[0]
        o += 4
        ent = []
        for _ in range(n):
            base, new = b[o:o + 4].decode('latin-1'), b[o + 4:o + 8].decode('latin-1')
            m = struct.unpack_from('<I', b, o + 8)[0]
            o += 12
            mods = []
            for _ in range(m):
                cid, t = b[o:o + 4].decode('latin-1'), struct.unpack_from('<I', b, o + 4)[0]
                o += 8
                niv = dat = 0
                if opt:
                    niv, dat = struct.unpack_from('<ii', b, o)
                    o += 8
                e = b.index(b'\0', o) + 1 if t == 3 else o + 4
                mods.append([cid, t, niv, dat, b[o:e]])
                o = e + 4
            ent.append([base, new, mods])
        tablas.append((ini, ent))
    assert o == len(b)
    return tablas


def escribe_obj(b, tablas, opt):
    out = b[:4]
    for _, ent in tablas:
        out += struct.pack('<I', len(ent))
        for base, new, mods in ent:
            out += base.encode() + new.encode() + struct.pack('<I', len(mods))
            for cid, t, niv, dat, v in mods:
                out += cid.encode() + struct.pack('<I', t) + (struct.pack('<ii', niv, dat) if opt else b'') + v + b'\0' * 4
    return out


DD, OD = slk(SL / 'dd.slk'), slk(SL / 'doodads.slk')
b = (MA / 'war3map.w3e').read_bytes()
nt = struct.unpack_from('<I', b, 13)[0]
o = 17 + 4 * nt
o += 4 + 4 * struct.unpack_from('<I', b, o)[0]
ox, oy = struct.unpack_from('<ff', b, o + 8)
d = (MA / 'war3map.doo').read_bytes()
n = struct.unpack_from('<I', d, 12)[0]
o, filas = 16, []
for _ in range(n):
    s = o
    k = struct.unpack_from('<I', d, o + 42)[0]
    o += 46
    for _ in range(k):
        o += 4 + 8 * struct.unpack_from('<I', d, o)[0]
    o += 4
    filas.append(bytearray(d[s:o]))
cola = d[o:]
wd, wb = (MA / 'war3map.w3d').read_bytes(), (MA / 'war3map.w3b').read_bytes()
TD, TB = lee_obj(wd, True), lee_obj(wb, False)
propio = {}            # id -> (es_doodad, entrada)
for es_d, T in ((True, TD), (False, TB)):
    for e in T[1][1]:
        propio[e[1]] = (es_d, e)


def campo(mods, c):
    for m in mods:
        if m[0] == c:
            return struct.unpack('<f', m[4])[0]
    return None


def rango(i):
    """(es_doodad, mín, máx) efectivos del tipo i."""
    if i in propio:
        es_d, (base, _, mods) = propio[i]
        row = (OD if es_d else DD)[base]
        lo, hi = campo(mods, 'dmis' if es_d else 'bmis'), campo(mods, 'dmas' if es_d else 'bmas')
    else:
        es_d = i in OD
        row = OD[i] if es_d else DD[i]
        lo = hi = None
    lo = float(row.get('minScale') or 1) if lo is None else lo
    hi = float(row.get('maxScale') or 1) if hi is None else hi
    return es_d, lo, hi


def dentro(r):
    x, y = struct.unpack_from('<ff', r, 8)
    cx, cy = int((x - ox) // 128), int((y - oy) // 128)
    return any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in CAJAS)


fuera = collections.defaultdict(list)
for k, r in enumerate(filas):
    if not dentro(r):
        continue
    i = r[:4].decode('latin-1')
    es_d, lo, hi = rango(i)
    s = struct.unpack_from('<3f', r, 24)
    if min(s) < lo - 1e-4 or max(s) > hi + 1e-4:
        fuera[i].append(k)
usados = set(propio) | {r[:4].decode('latin-1') for r in filas}
nuevos = {True: 0, False: 0}
informe = []
for i in sorted(fuera):
    es_d, lo, hi = rango(i)
    esc = [v for k in fuera[i] for v in struct.unpack_from('<3f', filas[k], 24)]
    nlo, nhi = min(min(esc), lo), max(max(esc), hi)
    cmin, cmax = ('dmis', 'dmas') if es_d else ('bmis', 'bmas')
    if i in propio:
        mods = propio[i][1][2]
        for c, v in ((cmin, nlo), (cmax, nhi)):
            for m in mods:
                if m[0] == c:
                    m[4] = struct.pack('<f', v)
                    break
            else:
                mods.append([c, 2, 0, 0, struct.pack('<f', v)])
        informe.append((i, 'rango', round(nlo, 2), round(nhi, 2), len(fuera[i])))
    else:
        nid = (PD if es_d else PB) + '%02d' % nuevos[es_d]
        nuevos[es_d] += 1
        assert nid not in usados, nid
        usados.add(nid)
        mods = [[cmin, 2, 0, 0, struct.pack('<f', nlo)], [cmax, 2, 0, 0, struct.pack('<f', nhi)],
                ['dnam' if es_d else 'bnam', 3, 0, 0, (i + ' escala %.2f-%.2f' % (nlo, nhi)).encode() + b'\0']]
        (TD if es_d else TB)[1][1].append([i, nid, mods])
        for k in fuera[i]:
            filas[k][:4] = nid.encode()
        informe.append((i, '->', nid, round(nlo, 2), round(nhi, 2), len(fuera[i])))
(OUT / 'war3map.w3d').write_bytes(escribe_obj(wd, TD, True))
(OUT / 'war3map.w3b').write_bytes(escribe_obj(wb, TB, False))
(OUT / 'war3map.doo').write_bytes(d[:16] + b''.join(filas) + cola)
assert len(filas) == n
for l in informe:
    print(*l)
print('piezas corregidas', sum(len(v) for v in fuera.values()), 'tipos', len(fuera))
