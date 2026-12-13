#!/usr/bin/env python3
"""v34w (09/12/2026), sobre los objetos de v34v:
- w3a: las 9 R pasan a 4 niveles (Leon: «la R tendria solo 4 niveles ... ahora ya es definitiva, y debe costar 50 de
  mana ... con los niveles bajaria su CD hasta minimo 45»): recarga 90/75/60/45 s, 50 de maná; los campos del nivel 1
  se copian a los niveles 2-4 (orden base, alcance...). Texto: fuera la línea «Nivel 5» y la recarga de cada nivel.
- w3u: unidades 'utP0' (TndPanel.mdx), 'utB0' (TndBoton.mdx) y 'utM0' (TndMarca.mdx), copias del dummy 'uidb'.
- imp: los modelos y placas de la tienda y TndFondo.blp.
Uso: objetos_v34w.py IN_W3A OUT_W3A IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a  # noqa: E402
from w3b_titulo import parse, encode  # noqa: E402

a_in, a_out, u_in, u_out, i_in, i_out = sys.argv[1:7]

# --- R ---
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
RS = ['ATb4', 'ACb4', 'AIq4', 'AFq4', 'AVq4', 'ASq4', 'ALq4', 'AYq4', 'AKq4']
SUF2 = '|n|n|cff808080Recarga 8 s, 10 de maná. Sube de nivel en la tienda del menú de escenarios.|r'
N5 = '|n|cffffcc00Nivel 5:|r '
CD = {1: 90., 2: 75., 3: 60., 4: 45.}
A = {r[1]: i for i, r in enumerate(atab[1])}
for a in RS:
    i = A[a.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    lv = [q for q, m in enumerate(mods) if m[0] == b'alev']
    assert len(lv) == 1 and mods[lv[0]][4] == struct.pack('<i', 1), a
    m = mods[lv[0]]
    mods[lv[0]] = (m[0], m[1], m[2], m[3], struct.pack('<i', 4), m[5])
    j = [q for q, m in enumerate(mods) if m[0] == b'aub1']
    assert len(j) == 1 and mods[j[0]][2] == 1
    t = mods[j[0]][4].decode('utf-8')
    assert t.endswith(SUF2) and t.count(N5) == 1, a
    t = t[:t.index(N5)]
    uno = [m for m in mods if m[2] == 1]
    assert not any(m[2] > 1 for m in mods), a
    nuevos = []
    for nv in (1, 2, 3, 4):
        for m in uno:
            v = m[4]
            if m[0] == b'acdn':
                v = struct.pack('<f', CD[nv])
            elif m[0] == b'amcs':
                v = struct.pack('<i', 50)
            elif m[0] == b'aub1':
                v = (t + '|n|n|cff808080Nivel %d de 4: recarga %d s, 50 de maná. La recarga baja hasta 45 s con los '
                     'niveles de la tienda del menú de escenarios.|r' % (nv, CD[nv])).encode('utf-8')
            nuevos.append((m[0], m[1], nv, m[3], v, m[5]))
    assert {m[0] for m in uno} >= {b'acdn', b'amcs', b'aub1', b'atp1', b'Ncl6'}, a
    mods = [m for m in mods if m[2] != 1] + nuevos
    atab[1][i] = (base, rid, mods)
Path(a_out).write_bytes(encode_w3a(aver, atab))

# --- unidades ---
NUEVAS = [(b'utP0', 'war3mapImported\\TndPanel.mdx'), (b'utB0', 'war3mapImported\\TndBoton.mdx'),
          (b'utM0', 'war3mapImported\\TndMarca.mdx')]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
base, _, mods = next(r for r in tables[1] if r[1] == b'uidb')
assert sum(mid == b'umdl' for mid, _, _, _ in mods) == 1
for rid, mdl in NUEVAS:
    assert not any(new == rid for t in tables for _, new, _ in t), rid
    tables[1].append((base, rid, [(mid, ty, mdl.encode() if mid == b'umdl' else v, end) for mid, ty, v, end in mods]))
Path(u_out).write_bytes(encode(version, tables))

# --- imports ---
IMPORTS = [m for _, m in NUEVAS] + ['war3mapImported\\TndFondo.blp'] + \
          ['war3mapImported\\TndHitI%d.mdx' % k for k in range(3)] + \
          ['war3mapImported\\TndHitC.mdx', 'war3mapImported\\TndHitB.mdx']
imp = Path(i_in).read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
i, names = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    names.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
extra = b''
for ruta in IMPORTS:
    assert ruta.lower() not in {x.lower() for x in names}, ruta
    extra += bytes([13]) + ruta.encode() + b'\0'
Path(i_out).write_bytes(struct.pack('<II', iv, n + len(IMPORTS)) + imp[8:] + extra)
print('R', len(RS), 'unidades', len(NUEVAS), 'imports', n + len(IMPORTS))
