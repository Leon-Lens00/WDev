"""v32u (06/12/2026, ajustar7): pega Panda Wars y Sanctuary Streets A01 (un escenario de 2 tramos, como VP) en huecos
libres del mapa de ajuste, para que Leon los acomode.

Piezas (recortes en vértices de la fuente; rot = giro de 90° antihorario):
- Sanctuary Streets, calles y ríos (vértices x 6..122, y 48..190), girado para caber en el hueco del centro;
- Sanctuary Streets, plaza de entrada del sur (x 46..82, y 6..34);
- Panda Wars entero (33 x 33).
Se copian los vértices enteros (altura, agua, capa), con el tile pasado a los 16 del mapa (TILE), el cliff a CZdi y
sin bandera de borde; el wpm de la fuente; los doodads con número de editor nuevo (y +90° si se gira).
Tipos propios (regla de Overcraft, no pasar a tipo base): los propios de la fuente y los del juego con campos cambiados
(Panda Wars: ZRrs y ATtc) y los del juego que el mapa ya cambia (LWw0 teñido) pasan a ids nuevos Ds**/Dp** y Bs**/Bp** con los mismos campos; los nombres TRIGSTR se
cambian por el texto del wts.
Uso: agregar_pw_ss_v32u.py DIR_SS DIR_PW DIR_MAPA SALIDA
"""
import collections
import re
import struct
import sys
from pathlib import Path

import numpy as np

SS, PW, MD, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
MENUS = (192, 296, 280, 336)
TILE = {'Agrs': 'Agrs', 'Adrg': 'Adrg', 'Adrt': 'Adrt', 'Adrd': 'Zdtr', 'Agrd': 'Zgrs', 'Alvd': 'Zvin',
        'Arck': 'Zbks', 'Avin': 'Vgrt', 'cAc1': 'Agrs', 'cAc2': 'Adrt', 'Xgsb': 'Ygsb', 'Qstp': 'Yrtl',
        'Klgb': 'Ybtl', 'Yhdg': 'Yhdg', 'cWc1': 'Zsan'}
# nombre, fuente, prefijo de ids, recorte (x0, y0, x1, y1 vértices), giro, destino (casilla x, y)
PIEZAS = [('Sanctuary calles', 'SS', 's', (6, 48, 122, 190), True, (152, 162)),
          ('Sanctuary entrada', 'SS', 's', (46, 6, 82, 34), False, (8, 228)),
          ('Panda Wars', 'PW', 'p', (0, 0, 32, 32), False, (52, 228))]
FUENTE = {'SS': SS, 'PW': PW}


def malla(d):
    b = (d / 'war3map.w3e').read_bytes()
    nt = struct.unpack_from('<I', b, 13)[0]
    tiles = [b[17 + 4 * i:21 + 4 * i].decode() for i in range(nt)]
    o = 17 + 4 * nt
    o += 4 + 4 * struct.unpack_from('<I', b, o)[0]
    w, h = struct.unpack_from('<II', b, o)
    ox, oy = struct.unpack_from('<ff', b, o + 8)
    v = np.frombuffer(b, np.uint8, 7 * w * h, o + 16).reshape(h, w, 7).copy()
    assert o + 16 + 7 * w * h == len(b)
    return b[:o + 16], tiles, w, h, ox, oy, v


def wpm(d):
    b = (d / 'war3map.wpm').read_bytes()
    W, H = struct.unpack_from('<II', b, 8)
    return b[:16], np.frombuffer(b, np.uint8, W * H, 16).reshape(H, W).copy()


def lee_doo(d):
    b = (d / 'war3map.doo').read_bytes()
    assert b[:4] == b'W3do' and struct.unpack_from('<II', b, 4) == (8, 11)
    n = struct.unpack_from('<I', b, 12)[0]
    o, R_ = 16, []
    for _ in range(n):
        s = o
        k = struct.unpack_from('<I', b, o + 42)[0]
        o += 46
        for _ in range(k):
            o += 4 + 8 * struct.unpack_from('<I', b, o)[0]
        o += 4
        R_.append(bytearray(b[s:o]))
    ve, ne = struct.unpack_from('<ii', b, o)
    assert len(b) == o + 8 + 16 * ne
    return b[:16], R_, ve, [bytearray(b[o + 8 + 16 * i:o + 24 + 16 * i]) for i in range(ne)]


def lee_obj(b, var):
    """w3d/w3b v2: (tabla original, tabla propia) como listas de (base, nuevo, [(campo, tipo, nivel, dato, valor)])."""
    assert struct.unpack_from('<I', b, 0)[0] == 2
    o, tablas = 4, []
    for _ in range(2):
        n = struct.unpack_from('<I', b, o)[0]
        o += 4
        t = []
        for _ in range(n):
            base, new = b[o:o + 4].decode('latin-1'), b[o + 4:o + 8].decode('latin-1')
            m = struct.unpack_from('<I', b, o + 8)[0]
            o += 12
            mods = []
            for _ in range(m):
                f = b[o:o + 4].decode('latin-1')
                ty = struct.unpack_from('<I', b, o + 4)[0]
                o += 8
                lv = dt = 0
                if var:
                    lv, dt = struct.unpack_from('<II', b, o)
                    o += 8
                if ty == 3:
                    e = b.index(b'\0', o)
                    val = b[o:e]
                    o = e + 1
                else:
                    val = b[o:o + 4]
                    o += 4
                o += 4
                mods.append((f, ty, lv, dt, val))
            t.append((base, new, mods))
        tablas.append(t)
    assert o == len(b)
    return tablas


def escribe_entrada(base, new, mods, var):
    s = base.encode('latin-1') + new.encode('latin-1') + struct.pack('<I', len(mods))
    for f, ty, lv, dt, val in mods:
        s += f.encode('latin-1') + struct.pack('<I', ty)
        if var:
            s += struct.pack('<II', lv, dt)
        s += (val + b'\0') if ty == 3 else val
        s += b'\0\0\0\0'
    return s


def wts(d):
    t = (d / 'war3map.wts').read_bytes().decode('utf-8', 'replace')
    return {int(m.group(1)): m.group(2).strip() for m in re.finditer(r'STRING (\d+)[^\n]*\n(?://[^\n]*\n)?\{\r?\n(.*?)\r?\n\}', t, re.S)}


cabM, tilesM, wm, hm, oxm, oym, VM = malla(MD)
cabP, PM = wpm(MD)
cabD, RM, veM, espM = lee_doo(MD)
wdM, wbM = (MD / 'war3map.w3d').read_bytes(), (MD / 'war3map.w3b').read_bytes()
tdM, tbM = lee_obj(wdM, True), lee_obj(wbM, False)
existentes = {e[1] for e in tdM[1]} | {e[1] for e in tbM[1]}

occ = ((PM & 2) == 0).reshape(hm - 1, 4, wm - 1, 4).any(axis=(1, 3))
for r in RM:
    x, y = struct.unpack_from('<ff', r, 8)
    occ[int((y - oym) // 128), int((x - oxm) // 128)] = True

sig = max(struct.unpack_from('<i', r, len(r) - 4)[0] for r in RM) + 1
datos = {}
for k, d in FUENTE.items():
    cab, tl, w, h, ox, oy, V = malla(d)
    _, P = wpm(d)
    _, R, _, esp = lee_doo(d)
    assert not esp, k
    datos[k] = (tl, w, h, ox, oy, V, P, R, lee_obj((d / 'war3map.w3d').read_bytes(), True),
                lee_obj((d / 'war3map.w3b').read_bytes(), False), wts(d))

nuevo_id = {}            # (fuente, id) -> id nuevo
nuevas_d, nuevas_b = [], []
cuenta = collections.Counter()
usado = np.zeros_like(occ)
for nombre, k, pre, (x0, y0, x1, y1), rot, (dx0, dy0) in PIEZAS:
    tl, w, h, ox, oy, V, P, R, (d_ori, d_pro), (b_ori, b_pro), cad = datos[k]
    sub = V[y0:y1 + 1, x0:x1 + 1].copy()
    cel = P[4 * y0:4 * y1, 4 * x0:4 * x1].copy()
    idx = np.array([tilesM.index(TILE[t]) if t in TILE else 255 for t in tl], np.uint8)
    assert (idx[sub[:, :, 4] & 15] != 255).all(), nombre + ' tile sin equivalencia'
    sub[:, :, 4] = (sub[:, :, 4] & 0x70) | idx[sub[:, :, 4] & 15]      # sin borde (0x80)
    sub[:, :, 6] &= 0x0F                                               # cliff CZdi
    if rot:
        sub, cel = sub.transpose(1, 0, 2)[:, ::-1], cel.T[:, ::-1]
    vh, vw = sub.shape[:2]
    X, Y = slice(dx0, dx0 + vw - 1), slice(dy0, dy0 + vh - 1)
    assert dx0 >= 2 and dy0 >= 2 and dx0 + vw < wm - 2 and dy0 + vh < hm - 2, nombre
    assert not occ[dy0 - 2:dy0 + vh + 1, dx0 - 2:dx0 + vw + 1].any(), nombre + ' pisa algo ocupado'
    assert not usado[dy0 - 2:dy0 + vh + 1, dx0 - 2:dx0 + vw + 1].any(), nombre + ' toca otra pieza'
    assert dx0 + vw - 1 < MENUS[0] or dy0 + vh - 1 < MENUS[1] or dy0 > MENUS[3], nombre + ' en los menús'
    usado[Y, X] = True
    VM[dy0:dy0 + vh, dx0:dx0 + vw] = sub
    PM[4 * dy0:4 * (dy0 + vh - 1), 4 * dx0:4 * (dx0 + vw - 1)] = cel
    ch = y1 - y0 + 1
    n = 0
    for r in R:
        x, y = struct.unpack_from('<ff', r, 8)
        cx, cy = int((x - ox) // 128), int((y - oy) // 128)
        if not (x0 <= cx < x1 and y0 <= cy < y1):
            continue
        lx, ly = x - ox - 128 * x0, y - oy - 128 * y0
        if rot:
            lx, ly = 128 * (ch - 1) - ly, lx
        e = bytearray(r)
        struct.pack_into('<ff', e, 8, oxm + 128 * dx0 + lx, oym + 128 * dy0 + ly)
        if rot:
            a = struct.unpack_from('<f', e, 20)[0]
            struct.pack_into('<f', e, 20, (a + 1.5707963267948966) % 6.283185307179586)
        tid = e[:4].decode('latin-1')
        es_d = tid not in {b[1] for b in b_pro} | {b[0] for b in b_ori}   # destructible si está en el w3b
        if (k, tid) not in nuevo_id:
            pro = {t[1]: t for t in (d_pro if es_d else b_pro)}
            ori = {t[0]: t for t in (d_ori if es_d else b_ori)}
            ori_mapa = {t[0] for t in (tdM[0] if es_d else tbM[0])}
            if tid in pro or tid in ori or tid in ori_mapa:
                # tipo del juego que el mapa ya cambia (p. ej. LWw0 teñido): tipo propio sin cambios, como en la fuente
                base, _, mods = pro[tid] if tid in pro else ori[tid] if tid in ori else (tid, None, [])
                cola = nuevas_d if es_d else nuevas_b
                nid = ('D' if es_d else 'B') + pre + '%02d' % len([c for c in cola if c[3] == k])
                assert nid not in existentes, nid
                mods2 = []
                for f, ty, lv, dt, val in mods:
                    if ty == 3 and val.startswith(b'TRIGSTR_'):
                        val = cad[int(val[8:])].encode('utf-8')
                    mods2.append((f, ty, lv, dt, val))
                if not any(f in ('dnam', 'bnam') for f, *_ in mods2):
                    mods2.append(('dnam' if es_d else 'bnam', 3, 0, 0, f'{tid} ({k})'.encode()))
                cola.append((base, nid, mods2, k))
                nuevo_id[(k, tid)] = nid
            else:
                nuevo_id[(k, tid)] = tid
        e[:4] = nuevo_id[(k, tid)].encode('latin-1')
        ex, ey = struct.unpack_from('<ff', e, 8)
        assert dx0 <= (ex - oxm) // 128 < dx0 + vw - 1 and dy0 <= (ey - oym) // 128 < dy0 + vh - 1, nombre
        struct.pack_into('<i', e, len(e) - 4, sig)
        sig += 1
        RM.append(e)
        cuenta[e[:4].decode('latin-1')] += 1
        n += 1
    print(nombre, 'casillas x', dx0, dx0 + vw - 2, 'y', dy0, dy0 + vh - 2, 'doodads', n)

(OUT / 'war3map.w3e').write_bytes(cabM + VM.tobytes())
(OUT / 'war3map.wpm').write_bytes(cabP + PM.tobytes())
(OUT / 'war3map.doo').write_bytes(cabD[:12] + struct.pack('<I', len(RM)) + b''.join(RM) +
                                  struct.pack('<ii', veM, len(espM)) + b''.join(espM))


def anexa(bm, tabla_m, nuevas, var):
    p1 = 4 + 4 + sum(len(escribe_entrada(*t, var)) for t in tabla_m[0])
    assert bm[8:p1] == b''.join(escribe_entrada(*t, var) for t in tabla_m[0])
    n1 = struct.unpack_from('<I', bm, p1)[0]
    assert n1 == len(tabla_m[1])
    return bm[:p1] + struct.pack('<I', n1 + len(nuevas)) + bm[p1 + 4:] + b''.join(
        escribe_entrada(b, nid, mods, var) for b, nid, mods, _ in nuevas)


(OUT / 'war3map.w3d').write_bytes(anexa(wdM, tdM, nuevas_d, True))
(OUT / 'war3map.w3b').write_bytes(anexa(wbM, tbM, nuevas_b, False))
for b, nid, mods, k in nuevas_d + nuevas_b:
    print('tipo', nid, '<-', b, k, [(f, v[:50]) for f, _, _, _, v in mods if f[1:] in ('nam', 'fil', 'mis', 'mas')])
print('doodads', sorted(cuenta.items()), 'total doo', len(RM))
