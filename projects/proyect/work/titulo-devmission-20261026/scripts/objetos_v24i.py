#!/usr/bin/env python3
"""v24i (25/11/2026): la élite del tipo 0 de cada raza ('ze' r 0) puede salir como jefe (oleada 1). Le faltaban la
presentación, la barra, el icono y el nombre que v23j (objetos_v23j.py) hizo para los jefes 'zj' r 1..9:
'yp' r 0, 'yk' r 0, 'yi' r 0 (copias de upj2, hbk2, hbj2) y 'YN' r 0 (w3b, copia de DPN2), con sus recursos de
jefe_pres_v24i.py. El resto, igual.
Uso: objetos_v24i.py DIR_SLK IN_W3U OUT_W3U IN_W3B OUT_W3B IN_IMP OUT_IMP DIR_RECURSOS
  DIR_RECURSOS: jefes.json (para jefe_pres_v24i.py) e imports.tsv.
"""
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk, leer_func

SLK, W_IN, W_OUT, B_IN, B_OUT, I_IN, I_OUT, REC = (Path(a) for a in sys.argv[1:9])
REC.mkdir(parents=True, exist_ok=True)
# Tipo 0 de cada raza (objetos_v23j.RAZAS).
TIPO0 = [('hpea', 'Campesino'), ('earc', 'Arquera'), ('uaco', 'Acólito'), ('opeo', 'Peón'), ('nhef', 'Alta elfa')]
ui = leer_slk(SLK / 'unitUI.slk')
fu = leer_func(SLK)
jefes = [{'raza': r, 'k': 0, 'modelo': ui[nat]['file'].split('\\')[-1], 'nombre': f'{nom} de élite',
          'icono': fu[nat]['Art']} for r, (nat, nom) in enumerate(TIPO0)]

# --- unidades ---
src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
filas = {(r[1] if r[1].strip(b'\0') else r[0]).decode(): r for t in tables for r in t}
for j in jefes:
    assert f'ze{j["raza"]}0' in filas and f'zj{j["raza"]}1' in filas
imports = []
for j in jefes:
    r, k = j['raza'], j['k']
    for slot, rid, mdl, n in (('upj2', f'yp{r}{k}', f'war3mapImported\\PresRaza{r}{k}.mdx', ' '),
                              ('hbk2', f'yk{r}{k}', f'UI\\HealthBarsHorizontal\\HealthJefeRaza{r}{k}.mdx',
                               f'Boss health bar raza {r} {k}'),
                              ('hbj2', f'yi{r}{k}', f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx',
                               f'Boss icon raza {r} {k}')):
        assert rid not in filas, rid
        base, _, mods = filas[slot]
        m = {c: (c, ty, v, rid.encode()) for c, ty, v, _ in mods}
        for c, v in ((b'umdl', mdl), (b'unam', n)):
            ty = m[c][1] if c in m else 3
            m[c] = (c, ty, v.encode('utf-8'), rid.encode())
        tables[1].append((base, rid.encode(), list(m.values())))
        filas[rid] = tables[1][-1]
    imports += [(f'war3mapImported\\PresRaza{r}{k}.mdx', f'pres/PresRaza{r}{k}.mdx'),
                (f'UI\\HealthBarsHorizontal\\HealthJefeRaza{r}{k}.mdx', f'pres/HealthJefeRaza{r}{k}.mdx'),
                (f'UI\\HealthBarsHorizontal\\JefeIconoRaza{r}{k}.mdx', f'pres/JefeIconoRaza{r}{k}.mdx'),
                (f'war3mapImported\\JefeNombreRaza{r}{k}.blp', f'pres/JefeNombreRaza{r}{k}.blp')]
out = encode(version, tables)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

# --- nombres (w3b): copias de DPN2 ---
bsrc = B_IN.read_bytes()
bver, btab = parse(bsrc)
assert encode(bver, btab) == bsrc
bfilas = {(r[1] if r[1].strip(b'\0') else r[0]).decode(): r for t in btab for r in t}
base, _, dmods = bfilas['DPN2']
for j in jefes:
    rid = f'YN{j["raza"]}{j["k"]}'
    assert rid not in bfilas
    m = []
    for c, ty, v, _ in dmods:
        if c == b'btxf':
            v = f'war3mapImported\\JefeNombreRaza{j["raza"]}{j["k"]}.blp'.encode()
        elif c == b'bnam':
            v = f'JefeNombreRaza{j["raza"]}{j["k"]}'.encode()
        m.append((c, ty, v, rid.encode()))
    btab[1].append((base, rid.encode(), m))
bout = encode(bver, btab)
assert encode(*parse(bout)) == bout
B_OUT.write_bytes(bout)

# --- imports ---
imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
for p, _ in imports:
    assert p not in nombres, p
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p, _ in imports)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(imports)) + imp[8:] + extra)
(REC / 'imports.tsv').write_text(''.join(f'{p}\t{f}\n' for p, f in imports))
(REC / 'jefes.json').write_text(json.dumps({'jefes': jefes}, indent=1, ensure_ascii=False))
print(json.dumps({'unidades': 3 * len(jefes), 'nombres': len(jefes), 'imports': len(imports),
                  'modelos': [j['modelo'] for j in jefes]}, ensure_ascii=False))
