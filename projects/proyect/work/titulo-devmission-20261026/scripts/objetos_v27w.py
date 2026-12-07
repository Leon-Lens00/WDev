#!/usr/bin/env python3
"""v27w (30/11/2026): objetos e imports de D.O.N fuera, por alcance.
Leon: "vamos a remover todo lo relacionado con DON, modelos personajes y otros".

Objetos (w3u w3t w3b w3d w3a w3h w3q, sólo personalizados):
  candidatos = mismo id y base que en D.O.N 2.1a o 1.8c, más los ids de nuestros objetos que sólo nombraba el código
  quitado por v27w.py (copias hCp*, iconos, texturas DT4*, puentes AFz*/ATr*/...).
  Se quita un candidato si nada de lo que queda lo alcanza: rawcodes del j (las seis variantes), unidades y doodads
  colocados, campos de los objetos que quedan (originales modificados incluidos) y, de rebote, los candidatos alcanzados.
Imports:
  candidatos = archivos iguales (sha256) o con el mismo nombre que uno de D.O.N, y los nombrados sólo en lo quitado.
  Se quita un candidato si no lo nombra nada de lo que queda: j, objetos, Skin/Misc/Extra/w3i, doo, y cualquier archivo
  importado que se conserva (texturas y modelos dentro de los mdx). .mdl y .mdx valen por igual; X_portrait va con X.
Uso: objetos_v27w.py EXTRAIDO_V27V QUITADO.txt D21 D18 SALIDA J1 [J2 ...]
Salida: SALIDA/manifiesto.json (quitar, reemplazar, resumen) y SALIDA/archivos/<nombre MPQ>.
"""
import hashlib
import json
import re
import struct
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode            # noqa: E402
from objetos_v12k import parse_w3a, encode_w3a  # noqa: E402

X, QUIT, D21, D18, O = (Path(a) for a in sys.argv[1:6])
# Sin comentarios: un rawcode o una ruta en un comentario no cuenta como uso.
JS = [re.sub(rb'//[^\r\n"]*(?=\r?\n)', b'', re.sub(rb'^\s*//[^\n]*', b'', Path(a).read_bytes(), flags=re.M))
      for a in sys.argv[6:]]
assert JS
quitado = QUIT.read_bytes()
LV = {'w3a', 'w3d', 'w3q'}
OBJ = ('w3u', 'w3t', 'w3b', 'w3d', 'w3a', 'w3h', 'w3q')
NO_RAIZ = {'(attributes)', '(listfile)', 'war3map.wtg', 'war3map.wct', 'war3map.j', 'war3map.imp'} | \
          {'war3map.' + e for e in OBJ}


def leer(d, e):
    p = Path(d) / ('war3map.' + e)
    if not p.exists():
        return None
    return (parse_w3a if e in LV else parse)(p.read_bytes())


def archivos(d):
    out = {}
    for p in Path(d).rglob('*'):
        if p.is_file():
            out[str(p.relative_to(d)).replace('/', '\\')] = p
    return out


# ------------------------------------------------------------------ objetos
mapa = {e: leer(X, e) for e in OBJ}
don = {}
for d in (D21, D18):
    for e in OBJ:
        r = leer(d, e)
        if r:
            for row in r[1][1]:
                don[(e, row[1])] = row[0]
propios = {}       # (ext, id) -> row; un mismo id puede ser destructible y doodad
for e, r in mapa.items():
    if r:
        for row in r[1][1]:
            assert (e, row[1]) not in propios, row[1]
            propios[(e, row[1])] = row
ID = re.compile(rb"'([\x21-\x7e]{4})'")
j_ids = set()
for jb in JS:
    j_ids |= {m for m in ID.findall(jb)}
q_ids = set(ID.findall(quitado))
cand = {k for k, row in propios.items() if don.get(k) == row[0]}
origen_don = set(cand)
cand |= {k for k in propios if k[1] in q_ids and k[1] not in j_ids}
cand_ids = {k[1] for k in cand}


NOMBRES = re.compile(rb'goku|freezer|frieza|freeza|trunks?\\b|naruto|kurama|kyuubi|vegeta|vegito|gogeta|saiyan|kame|rasen|d\\.o\\.n', re.I)


def k_s(k):
    return k[0], k[1].decode('latin-1')


def fichas(mods):
    """Ids de 4 caracteres que nombran los campos (cadenas con comas y enteros imprimibles)."""
    out = set()
    for m in mods:
        ty, v = m[1], m[-2]
        if ty == 3:
            for t in re.split(rb'[,\s]+', v):
                if len(t) == 4:
                    out.add(t)
        elif re.fullmatch(rb'[0-9A-Za-z]{4}', v):
            out.add(v)
    return out


# Objetos nuestros sin uso que sólo agrupaban candidatos (libros ALGk/ALFz/ALTr/ALNa de los puentes de D.O.N).
doo = (X / 'war3mapUnits.doo').read_bytes() + (X / 'war3map.doo').read_bytes()
while True:
    usados = set(j_ids)
    for k, row in propios.items():
        if k not in cand:
            usados |= fichas(row[2]) - {k[1]}
    for e, r in mapa.items():
        if r:
            for row in r[1][0]:
                usados |= fichas(row[2])
    mas = {k for k, row in propios.items() if k not in cand and k[1] not in usados and k[1] not in doo
           and (fichas(row[2]) & cand_ids or any(m[1] == 3 and NOMBRES.search(m[-2]) for m in row[2]))}
    if not mas:
        break
    print('agrupan candidatos:', sorted('%s %s' % (e, i.decode('latin-1')) for e, i in mas))
    cand |= mas
    cand_ids = {k[1] for k in cand}
raiz = {i: 'j' for i in j_ids}
for n in ('war3mapUnits.doo', 'war3map.doo'):
    b = (X / n).read_bytes()
    for k in propios:
        if k[1] in b:
            raiz.setdefault(k[1], n)
for e, r in mapa.items():
    if not r:
        continue
    for row in r[1][0]:
        for t in fichas(row[2]):
            raiz.setdefault(t, '%s original %s' % (e, row[0].decode('latin-1')))
    for row in r[1][1]:
        if (e, row[1]) not in cand:
            for t in fichas(row[2]):
                raiz.setdefault(t, '%s %s' % (e, row[1].decode('latin-1')))
vivos = {}
cola = deque((k, raiz[k[1]]) for k in sorted(cand) if k[1] in raiz)
while cola:
    k, por = cola.popleft()
    if k in vivos:
        continue
    vivos[k] = por
    for t in fichas(propios[k][2]):
        cola.extend((c, '%s %s' % k_s(k)) for c in sorted(cand) if c[1] == t and c not in vivos)
fuera_obj = cand - set(vivos)
fuera_ids = {k[1] for k in fuera_obj} - {k[1] for k in propios if k not in fuera_obj}
nuevo = {}
resumen = {'objetos_fuera': {}, 'candidatos_que_quedan': {'%s %s' % k_s(k): v for k, v in sorted(vivos.items())}}
for e, r in mapa.items():
    if not r:
        continue
    ver, t = r
    filas = [row for row in t[1] if (e, row[1]) not in fuera_obj]
    if len(filas) == len(t[1]):
        continue
    resumen['objetos_fuera'][e] = sorted(row[1].decode('latin-1') for row in t[1] if (e, row[1]) in fuera_obj)
    b = (encode_w3a if e in LV else encode)(ver, [t[0], filas])
    assert (parse_w3a if e in LV else parse)(b) == (ver, [t[0], filas])
    nuevo['war3map.' + e] = b
# Ningún objeto que queda nombra uno quitado.
for e, r in mapa.items():
    if r:
        for k in (0, 1):
            for row in r[1][k]:
                if (e, row[1]) not in fuera_obj:
                    assert not (fichas(row[2]) & fuera_ids), (e, row[1], fichas(row[2]) & fuera_ids)
for jb in JS:
    assert not (set(ID.findall(jb)) & fuera_ids)

# ------------------------------------------------------------------ imports
arch = archivos(X)
MAPA = re.compile(r'\(|war3map[^\\]*$')   # archivos propios del mapa, no war3mapImported\\
imp = {n: p for n, p in arch.items() if not MAPA.match(n)}
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
don_h, don_n = set(), set()
for d in (D21, D18):
    for n, p in archivos(d).items():
        if not MAPA.match(n):
            don_h.add(h(p))
            don_n.add(n.lower().rsplit('\\', 1)[-1])
RUTA = re.compile(rb'[A-Za-z0-9_\-\. \\/!()\[\]&\'#+~]{1,259}?\.(?:mdx|mdl|blp|tga|wav|mp3|dds)(?![A-Za-z0-9])', re.I)


def rutas(b):
    out = set()
    for m in RUTA.findall(b):
        s = m.decode('latin-1').lower().replace('\\\\', '\\').replace('/', '\\').strip()
        out.add(s)
    return out


def formas(n):
    n = n.lower()
    f = {n}
    if n.endswith(('.mdx', '.mdl')):
        f |= {n[:-4] + '.mdx', n[:-4] + '.mdl'}
        if n[:-4].endswith('_portrait'):
            f |= {n[:-13] + '.mdx', n[:-13] + '.mdl'}
    return f


quitado_rutas = rutas(quitado)
for k in fuera_obj:
    for m in propios[k][2]:
        if m[1] == 3:
            quitado_rutas |= rutas(m[-2])
cand_i = {n for n in imp if h(imp[n]) in don_h or n.lower().rsplit('\\', 1)[-1] in don_n or (formas(n) & quitado_rutas)}
# Lo que queda nombra rutas: j, archivos del mapa (objetos ya recortados) e imports no candidatos.
contenido = {n: (nuevo.get(n, None) or p.read_bytes()) for n, p in arch.items()
             if n not in ('(attributes)', '(listfile)', 'war3map.wtg', 'war3map.wct', 'war3map.j', 'war3map.imp')}
rutas_de = {n: rutas(b) for n, b in contenido.items()}
rutas_j = [rutas(jb) for jb in JS]
sufijos = {}       # nombre final -> [(ruta, quién la nombra)]


def anota_r(rs, quien):
    for r in sorted(rs):
        sufijos.setdefault(r.rsplit('\\', 1)[-1], []).append((r, quien))


def construir():
    sufijos.clear()
    for k, rs in enumerate(rutas_j):
        anota_r(rs, 'j%d' % k)
    for n, rs in sorted(rutas_de.items()):
        if n not in cand_i:
            anota_r(rs, n)


def nombrado(n):
    for f in sorted(formas(n)):
        for r, quien in sufijos.get(f.rsplit('\\', 1)[-1], ()):
            if quien != n and (r == f or (r.endswith(f) and not re.match(r'[a-z0-9_]', r[-len(f) - 1]))):
                return quien
    return None


# Imports nuestros que nada nombra y que usan candidatos (retratos, MVP e iconos de vida hechos con D.O.N).
while True:
    construir()
    cf = set().union(*(formas(n) for n in cand_i))
    mas = {n for n in imp if n not in cand_i and nombrado(n) is None and (rutas_de[n] & cf or NOMBRES.search(n.encode('latin-1')))}
    if not mas:
        break
    print('usan candidatos sin uso propio:', len(mas), sorted(mas)[:8])
    cand_i |= mas
vivos_i = {}
cambio = True
while cambio:
    cambio = False
    for n in sorted(cand_i - set(vivos_i)):
        q = nombrado(n)
        if q:
            vivos_i[n] = q
            cambio = True
            anota_r(rutas_de[n], n)
fuera_i = sorted(cand_i - set(vivos_i))
# war3map.imp sin los quitados.
b = arch['war3map.imp'].read_bytes()
v, cnt = struct.unpack_from('<II', b, 0)
ent, i = [], 8
while i < len(b):
    k = b.index(b'\0', i + 1)
    ent.append((b[i], b[i + 1:k].decode('latin-1')))
    i = k + 1
assert len(ent) == cnt
fl = {q.lower() for q in fuera_i}
ent2 = [x for x in ent if x[1].lower() not in fl]
nuevo['war3map.imp'] = struct.pack('<II', v, len(ent2)) + b''.join(bytes([f]) + s.encode('latin-1') + b'\0' for f, s in ent2)

for n, d in nuevo.items():
    p = O / 'archivos' / n.replace('\\', '/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(d)
peso = sum(imp[n].stat().st_size for n in fuera_i)
resumen.update({'imports_candidatos': len(cand_i), 'imports_fuera': len(fuera_i), 'imports_que_quedan_de_don': dict(sorted(vivos_i.items())),
                'bytes_fuera_sin_comprimir': peso, 'imp_entradas': [cnt, len(ent2)]})
(O / 'manifiesto.json').write_text(json.dumps({'quitar': fuera_i, 'reemplazar': sorted(nuevo), 'resumen': resumen},
                                              ensure_ascii=False, indent=1))
print('objetos fuera', {e: len(v) for e, v in resumen['objetos_fuera'].items()}, 'de', len(cand), 'candidatos;',
      'quedan', len(vivos))
print('imports fuera', len(fuera_i), 'de', len(cand_i), 'candidatos; quedan', len(vivos_i), '; %.1f MB sin comprimir' % (peso / 1e6))
print('war3map.imp', cnt, '->', len(ent2))
