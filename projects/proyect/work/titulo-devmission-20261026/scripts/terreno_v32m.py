#!/usr/bin/env python3
"""v32m (05/12/2026): fuera los terrenos y el decorado de la Costa del Caribe (6) y de la plantilla Zandalari, selva (7)
y templo (8). Leon: "quitemos esos terrenos y sus decorados del mapa".
- w3e: los vértices de los tres recortes (los de caribe_v26f.py y zandalari_v26m.py) pasan al valor del rincón del mapa
  (5, 5), fuera de todo escenario: llano, sin agua y sin cliff.
- wpm: sus subcasillas sin paso, como el rincón (206); shd: sin sombra.
- doo: fuera los doodads dentro de los recortes, también los especiales por casilla.
- w3d/w3b: fuera los tipos propios que ya no se colocan en ningún sitio y que el script no nombra.
- imp y archivos: fuera los importados que sólo usaban esos tipos (por alcance: script, objetos y modelos usados).
Uso: terreno_v32m.py EXTRAIDO_DIR J_NUEVO SALIDA_DIR
  SALIDA_DIR/archivos/<nombre>: los reemplazados; SALIDA_DIR/manifiesto.json: {"quitar": [...], "reemplazar": [...]}.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path
from struct import pack, unpack_from

X, JN, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
# Recortes en vértices (inclusivos): (x0, y0, x1, y1).
RECORTES = {
    'caribe': (12, 14, 108, 174),     # caribe_v26f.py: DEST (12, 14), 96 x 160 casillas
    'selva': (266, 30, 320, 150),     # zandalari_v26m.py: (266, 30) + 54 x 120
    'templo': (272, 268, 338, 344),   # zandalari_v26m.py: (272, 268) + 66 x 76
}
arch = {}


def lee(n):
    return (X / n).read_bytes()


# ---- w3e
d = bytearray(lee('war3map.w3e'))
assert d[:4] == b'W3E!' and unpack_from('<I', d, 4)[0] == 11
n, = unpack_from('<I', d, 13)
o = 17 + 4 * n
c, = unpack_from('<I', d, o)
o += 4 + 4 * c
W, H, OX, OY = unpack_from('<IIff', d, o)
o += 16
assert len(d) == o + W * H * 7
relleno = bytes(d[o + (5 * W + 5) * 7:o + (5 * W + 5) * 7 + 7])
cambiados = 0
for x0, y0, x1, y1 in RECORTES.values():
    assert 0 <= x0 < x1 < W and 0 <= y0 < y1 < H
    for j in range(y0, y1 + 1):
        for i in range(x0, x1 + 1):
            k = o + (j * W + i) * 7
            if d[k:k + 7] != relleno:
                d[k:k + 7] = relleno
                cambiados += 1
arch['war3map.w3e'] = bytes(d)
print('w3e: %d vértices al relleno %s' % (cambiados, relleno.hex()))

# ---- wpm y shd (4 x 4 subcasillas por casilla)
m = bytearray(lee('war3map.wpm'))
assert m[:4] == b'MP3W'
MW, MH = unpack_from('<II', m, 8)
assert MW == (W - 1) * 4 and MH == (H - 1) * 4 and len(m) == 16 + MW * MH
s = bytearray(lee('war3map.shd'))
assert len(s) == MW * MH
sin_paso = m[16]
for x0, y0, x1, y1 in RECORTES.values():
    for j in range(y0 * 4, y1 * 4):
        for i in range(x0 * 4, x1 * 4):
            m[16 + j * MW + i] = sin_paso
            s[j * MW + i] = 0
arch['war3map.wpm'] = bytes(m)
arch['war3map.shd'] = bytes(s)


def dentro(x, y):
    for x0, y0, x1, y1 in RECORTES.values():
        if OX + x0 * 128 <= x <= OX + x1 * 128 and OY + y0 * 128 <= y <= OY + y1 * 128:
            return True
    return False


# ---- doo
b = lee('war3map.doo')
assert b[:4] == b'W3do' and unpack_from('<II', b, 4) == (8, 11)
cnt, = unpack_from('<I', b, 12)
pos, quedan, fuera = 16, [], Counter()
for _ in range(cnt):
    st = pos
    i = b[pos:pos + 4].decode('latin-1')
    x, y = unpack_from('<ff', b, pos + 8)
    sets, = unpack_from('<I', b, pos + 42)
    pos += 46
    for _ in range(sets):
        it, = unpack_from('<I', b, pos)
        pos += 4 + it * 8
    pos += 4
    if dentro(x, y):
        fuera[i] += 1
    else:
        quedan.append((i, b[st:pos]))
ver, ne = unpack_from('<II', b, pos)
esp, q = [], pos + 8
for _ in range(ne):
    fila = b[q:q + 16]
    q += 16
    tx, ty = unpack_from('<ii', fila, 8)
    if not dentro(OX + tx * 128, OY + ty * 128):
        esp.append(fila)
assert q == len(b), (q, len(b))
arch['war3map.doo'] = (b[:12] + pack('<I', len(quedan)) + b''.join(r for _, r in quedan)
                       + pack('<II', ver, len(esp)) + b''.join(esp))
print('doo: %d doodads fuera (%d tipos), %d quedan; especiales %d -> %d'
      % (sum(fuera.values()), len(fuera), len(quedan), ne, len(esp)))

# ---- w3d / w3b: tipos propios sin colocar y sin nombrar en el script
j = JN.read_bytes().decode('latin-1')
colocados = {i for i, _ in quedan}


def tabla(raw, var):
    """Devuelve (versión, [(t, id, bytes)]): t = 0 originales modificados, 1 propios."""
    p, filas = 4, []
    for t in range(2):
        nn, = unpack_from('<I', raw, p)
        p += 4
        for _ in range(nn):
            st = p
            base, new = raw[p:p + 4], raw[p + 4:p + 8]
            p += 8
            mm, = unpack_from('<I', raw, p)
            p += 4
            for _ in range(mm):
                ty, = unpack_from('<I', raw, p + 4)
                p += 8 + (8 if var else 0)
                if ty == 3:
                    p = raw.index(b'\0', p) + 1
                else:
                    p += 4
                p += 4
            filas.append((t, (new if t == 1 else base).decode('latin-1'), raw[st:p]))
    assert p == len(raw), (p, len(raw))
    return raw[:4], filas


quitados_tipo = set()
for nom, var in (('war3map.w3d', True), ('war3map.w3b', False)):
    v, filas = tabla(lee(nom), var)
    sal = [f for f in filas if not (f[0] == 1 and f[1] in fuera and f[1] not in colocados and "'%s'" % f[1] not in j)]
    quitados_tipo |= {f[1] for f in filas} - {f[1] for f in sal}
    out = v
    for t in range(2):
        g = [f[2] for f in sal if f[0] == t]
        out += pack('<I', len(g)) + b''.join(g)
    arch[nom] = out
    print('%s: %d -> %d objetos' % (nom, len(filas), len(sal)))

# ---- importados por alcance
files = {}
for p in X.rglob('*'):
    if p.is_file():
        files[str(p.relative_to(X)).replace('/', '\\').lower()] = (str(p.relative_to(X)).replace('/', '\\'), p)
EXT = ('.mdx', '.blp', '.mp3', '.wav', '.tga', '.mdl')
media = [k for k in files if k.endswith(EXT)]


def norm(by):
    return by.decode('latin-1').lower().replace('\\\\', '\\').replace('/', '\\')


def claves(k):
    bb, e = os.path.splitext(k)
    if e in ('.mdx', '.mdl'):
        r = {bb + '.mdl', bb + '.mdx'}
        t = bb.rstrip('0123456789')
        if t != bb:
            r |= {t + '.mdl', t + '.mdx'}
        return r
    return {bb + '.blp', bb + '.tga'} if e in ('.blp', '.tga') else {k}


def cierre(texto):
    us, pend = set(), []

    def busca(t):
        for k in media:
            if k not in us and any(cc in t for cc in claves(k)):
                us.add(k)
                pend.append(k)
    busca(texto)
    while pend:
        k = pend.pop()
        if k.endswith('.mdx'):
            busca(norm(files[k][1].read_bytes()))
    return us


RAICES = ['war3map.w3u', 'war3map.w3a', 'war3map.w3h', 'war3map.w3t', 'war3map.w3q', 'war3mapSkin.txt',
          'war3mapMisc.txt', 'war3map.w3s', 'war3map.w3i']
otros = ''.join(norm(lee(r)) for r in RAICES)
antes = cierre(norm(lee('war3map.j')) + otros + norm(lee('war3map.w3d')) + norm(lee('war3map.w3b')))
despues = cierre(norm(JN.read_bytes()) + otros + norm(arch['war3map.w3d']) + norm(arch['war3map.w3b']))
quitar = sorted(files[k][0] for k in antes - despues)
# Lo que hoy no alcanza nada (sonidos por nombre compuesto) se queda tal cual.
imp = lee('war3map.imp')
iv, inn = unpack_from('<II', imp, 0)
p, filas = 8, []
for _ in range(inn):
    e = imp.index(b'\0', p + 1)
    filas.append((imp[p:p + 1], imp[p + 1:e]))
    p = e + 1
assert p == len(imp)
ql = {n.lower() for n in quitar}


def nombre_imp(fl, ruta):
    r = ruta.decode('latin-1')
    return r if fl[0] in (10, 13) or '\\' in r else 'war3mapImported\\' + r


sal = [f for f in filas if nombre_imp(*f).lower() not in ql and f[1].decode('latin-1').lower() not in ql]
arch['war3map.imp'] = pack('<II', iv, len(sal)) + b''.join(fl + r + b'\0' for fl, r in sal)
print('imp: %d -> %d entradas; archivos fuera %d' % (inn, len(sal), len(quitar)))
assert inn - len(sal) <= len(quitar)

(OUT / 'archivos').mkdir(parents=True, exist_ok=True)
for k, v in arch.items():
    (OUT / 'archivos' / k).write_bytes(v)
(OUT / 'manifiesto.json').write_text(json.dumps({'quitar': quitar, 'reemplazar': sorted(arch),
                                                 'tipos_quitados': sorted(quitados_tipo)}, indent=1))
print('terreno v32m ok')
