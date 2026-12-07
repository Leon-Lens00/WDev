"""v32u (06/12/2026): devuelve a Overcraft sus tipos propios de decorado.

v32s (terrenos_v32s.py, «cambio») pasó los B00x/D00x de Overcraft 2.1 a su tipo base del juego. Esos tipos limitan la
escala a su rango (ZOob/ZSas/ZOrp 0,8-1,2) y fijan el giro de los muros a 270, y el autor usaba escalas fuera de rango a
propósito (obeliscos con altura 0,01 como baldosas, arcos estrechados, pilares hasta 10), giro libre y sin textura de
paso. Aquí:
- se crean tipos propios Do** (w3d) y Bo** (w3b) con los campos del original, para sus D00x/B00x y para los tipos base
  que el original modificaba (ZObz, DOsw, ZTnc, ZTd*, ZTg*, ZTsg, ZTsx, ZTtw: escala, tinte, giro, invulnerable);
  nombres literales (los TRIGSTR del original no existen aquí) y sin los campos sólo de minimapa (bsmm/dsmm);
- cada pieza de Overcraft del doo se reemplaza por la entrada original (misma escala, giro, altura, variación y vida),
  con su posición desplazada y el número de editor del mapa; se añaden las que v32s quitó (círculo naga D008);
  B001 (campos de fuerza que abría su script) sigue fuera;
- el wpm de Overcraft vuelve al del original en las celdas cuya casilla tiene la misma altura que en el original.
Uso: python3 -I overcraft_propios_v32u.py ORIGINAL_DIR MAPA_DIR SALIDA
  ORIGINAL_DIR: extracción de Overcraft 2.1 (doo, w3d, w3b, wpm, w3e); MAPA_DIR: doo, wpm, w3e, w3d y w3b del mapa.
"""
import collections
import struct
import sys
from pathlib import Path

OR, MA, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
DX, DY = 10368, 20224                      # mundo: original -> mapa (medido con las 147 ZPsh, z igual)
REC = (-6144 + 128 * 5, -6144 + 128 * 3, -6144 + 128 * 91, -6144 + 128 * 89)   # recorte de v32s (vértices 5..91 x 3..89)
FUERA = {'B001'}
SOLO_MINIMAPA = {'bsmm', 'dsmm'}
NOMBRES = {'bnam', 'dnam', 'bsuf'}


def lee_obj(p, opt):
    """{id: (base, [(campo, tipo, nivel, dato, valor_bytes)])} de un w3d/w3b versión 2 (originales y propios)."""
    b = p.read_bytes()
    assert struct.unpack_from('<I', b, 0)[0] == 2, p
    o, out = 4, {}
    for tabla in range(2):
        n = struct.unpack_from('<I', b, o)[0]
        o += 4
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
                if t == 3:
                    e = b.index(b'\0', o) + 1
                else:
                    e = o + 4
                mods.append((cid, t, niv, dat, b[o:e]))
                o = e + 4
            out[new if tabla else base] = (base, mods)
    assert o == len(b), p
    return out


def escribe_obj(p_in, p_out, nuevos, opt):
    """Añade (nid, base, mods) a la tabla de propios del w3d/w3b del mapa, sin tocar lo demás."""
    b = p_in.read_bytes()
    n0 = struct.unpack_from('<I', b, 4)[0]
    o = 8
    for _ in range(n0):
        m = struct.unpack_from('<I', b, o + 8)[0]
        o += 12
        for _ in range(m):
            t = struct.unpack_from('<I', b, o + 4)[0]
            o += 16 if opt else 8
            o = (b.index(b'\0', o) + 1 if t == 3 else o + 4) + 4
    n1 = struct.unpack_from('<I', b, o)[0]
    extra = b''
    for nid, base, mods in nuevos:
        extra += base.encode() + nid.encode() + struct.pack('<I', len(mods))
        for cid, t, niv, dat, v in mods:
            extra += cid.encode() + struct.pack('<I', t) + (struct.pack('<ii', niv, dat) if opt else b'') + v + b'\0' * 4
    p_out.write_bytes(b[:o] + struct.pack('<I', n1 + len(nuevos)) + b[o + 4:] + extra)
    assert lee_obj(p_out, opt).keys() >= {n for n, _, _ in nuevos}


def lee_doo(p):
    d = p.read_bytes()
    assert d[:4] == b'W3do' and struct.unpack_from('<II', d, 4) == (8, 11), p
    n = struct.unpack_from('<I', d, 12)[0]
    o, R = 16, []
    for _ in range(n):
        s = o
        k = struct.unpack_from('<I', d, o + 42)[0]
        o += 46
        for _ in range(k):
            o += 4 + 8 * struct.unpack_from('<I', d, o)[0]
        o += 4
        R.append(bytearray(d[s:o]))
    return d[:16], R, d[o:]


def pos(r):
    return struct.unpack_from('<ff', r, 8)


# --- Tipos propios ---------------------------------------------------------------------------------------------------
od, ob = lee_obj(OR / 'war3map.w3d', True), lee_obj(OR / 'war3map.w3b', False)
md, mb = lee_obj(MA / 'war3map.w3d', True), lee_obj(MA / 'war3map.w3b', False)
_, RO, _ = lee_doo(OR / 'war3map.doo')
dentro = [r for r in RO if REC[0] <= pos(r)[0] < REC[2] and REC[1] <= pos(r)[1] < REC[3]]
usados = sorted({r[:4].decode('latin-1') for r in dentro} - FUERA)
nuevo_id, nd, nb = {}, [], []
for sid in usados:
    for tabla, mapa, lista, letra, opt in ((od, md, nd, 'Do', True), (ob, mb, nb, 'Bo', False)):
        if sid not in tabla:
            continue
        base, mods = tabla[sid]
        mods = [m for m in mods if m[0] not in SOLO_MINIMAPA | NOMBRES]
        if not mods:
            continue
        nid = letra + '%02d' % len(lista)
        assert nid not in mapa, nid
        t_nom = 'dnam' if opt else 'bnam'
        mods.append((t_nom, 3, 0, 0, ('Overcraft ' + sid + ' (' + base + ')').encode() + b'\0'))
        lista.append((nid, base, mods))
        nuevo_id[sid] = nid
escribe_obj(MA / 'war3map.w3d', OUT / 'war3map.w3d', nd, True)
escribe_obj(MA / 'war3map.w3b', OUT / 'war3map.w3b', nb, False)
print('propios w3d', [(n, b, len(m)) for n, b, m in nd])
print('propios w3b', [(n, b, len(m)) for n, b, m in nb])

# --- Doodads ---------------------------------------------------------------------------------------------------------
cab, RM, cola = lee_doo(MA / 'war3map.doo')
huecos = collections.defaultdict(list)
for k, r in enumerate(RM):
    x, y = pos(r)
    huecos[(round(x), round(y))].append(k)
cambio_v32s = {'B000': 'YTfb', 'B002': 'YTfb', 'B003': 'ZTw3', 'B004': 'ZTw0', 'D001': 'LSeb', 'D002': 'ZOrp',
               'D003': 'ZOls', 'D004': 'ZOob', 'D005': 'ZOob', 'D006': 'ZOob', 'D007': 'ZSas'}
tomado, cuenta = set(), collections.Counter()
sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
nuevas = []
for r in dentro:
    sid = r[:4].decode('latin-1')
    if sid in FUERA:
        continue
    x, y = pos(r)
    cand = [k for k in huecos.get((round(x + DX), round(y + DY)), []) if k not in tomado]
    # Preferir la del mismo tipo (o el que le puso v32s); si no queda ninguna, la pieza se añade.
    cand.sort(key=lambda k: RM[k][:4].decode('latin-1') != cambio_v32s.get(sid, sid))
    e = bytearray(r)
    e[:4] = nuevo_id.get(sid, sid).encode()
    struct.pack_into('<ff', e, 8, x + DX, y + DY)
    if cand:
        k = cand[0]
        tomado.add(k)
        struct.pack_into('<i', e, len(e) - 4, struct.unpack_from('<i', RM[k], len(RM[k]) - 4)[0])
        RM[k] = e
        cuenta['reemplazadas'] += 1
    else:
        struct.pack_into('<i', e, len(e) - 4, sig)
        sig += 1
        nuevas.append(e)
        cuenta['añadidas ' + sid] += 1
RM += nuevas
(OUT / 'war3map.doo').write_bytes(cab[:12] + struct.pack('<I', len(RM)) + b''.join(RM) + cola)
print('doodads', dict(cuenta), 'total', len(RM))

# --- Caminos ---------------------------------------------------------------------------------------------------------
def lee_w3e(p):
    b = p.read_bytes()
    nt = struct.unpack_from('<I', b, 13)[0]
    o = 17 + 4 * nt
    nc = struct.unpack_from('<I', b, o)[0]
    o += 4 + 4 * nc
    w, h = struct.unpack_from('<II', b, o)
    ox, oy = struct.unpack_from('<ff', b, o + 8)
    return w, h, ox, oy, b, o + 16


def alturas(p):
    w, h, ox, oy, b, o = lee_w3e(p)
    return w, h, ox, oy, [struct.unpack_from('<h', b, o + 7 * i)[0] for i in range(w * h)]


wo, ho, oxo, oyo, Ho = alturas(OR / 'war3map.w3e')
wm, hm, oxm, oym, Hm = alturas(MA / 'war3map.w3e')
po, pm = (OR / 'war3map.wpm').read_bytes(), bytearray((MA / 'war3map.wpm').read_bytes())
WO, HO = struct.unpack_from('<II', po, 8)
WM, HM = struct.unpack_from('<II', pm, 8)
assert (WO, HO) == (4 * (wo - 1), 4 * (ho - 1)) and (WM, HM) == (4 * (wm - 1), 4 * (hm - 1))
tx, ty = round((oxo + DX - oxm) / 128), round((oyo + DY - oym) / 128)   # casilla original -> casilla del mapa
cambiadas = casillas = 0
for cy in range(3, 89):
    for cx in range(5, 91):
        X, Y = cx + tx, cy + ty
        if not (0 <= X < wm - 1 and 0 <= Y < hm - 1):
            continue
        if any(Ho[(cy + a) * wo + cx + c] != Hm[(Y + a) * wm + X + c] for a in (0, 1) for c in (0, 1)):
            continue
        casillas += 1
        for a in range(4):
            fo, fm = (4 * cy + a) * WO + 4 * cx, 16 + (4 * Y + a) * WM + 4 * X
            if pm[fm:fm + 4] != po[16 + fo:16 + fo + 4]:
                cambiadas += 1
                pm[fm:fm + 4] = po[16 + fo:16 + fo + 4]
(OUT / 'war3map.wpm').write_bytes(bytes(pm))
print('caminos: casillas con la altura del original', casillas, 'filas de 4 celdas cambiadas', cambiadas)
