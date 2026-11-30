#!/usr/bin/env python3
"""v26m (27/11/2026): recursos del terreno Zandalari para Dev Mission, copiados de la plantilla Classic 1.27b.

Leon: "ahora importaremos este mapa, yo pondre los puntos, sera de momento el ultimo de nuestro modo rush".
Fuente (sólo lectura): work/zandalari-127b/mpq, extraído de 'Zandalari Map Template - Classic 1.27b.w3x' por otra
sesión. Escribe en SALIDA:
- war3map.w3e, wpm, shd, doo, w3d, w3b de la plantilla, tal cual;
- imports/: los archivos importados que piden los doodads de los dos recortes (selva y templo): modelos de sus tipos
  propios (w3d/w3b, con variaciones 0..n), modelos que sustituyen rutas de doodads (Doodads\\...) y, de forma
  transitiva, las texturas y modelos que nombran esos MDX;
- imports.tsv: nombre en el mapa (el de su war3map.imp) <TAB> ruta dentro de imports/.
No se copian las texturas de TerrainArt que la plantilla sustituye (Ruinas y Aldea): cambiarían el suelo de Swamped y
de los demás escenarios, que usan esas mismas losetas. Sólo entra TerrainArt\\Barrens\\Barrens_DirtGrass.blp
(alfa 0, la loseta invisible Bdrg), que ningún otro escenario usa. Tampoco OmniLightOrangeSmall (sólo una luz).
Uso: zandalari_recursos_v26m.py DIR_MPQ_ZANDALARI SALIDA
"""
import os
import re
import shutil
import sys
from pathlib import Path
from struct import unpack_from

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MIEMBROS = ['war3map.w3e', 'war3map.wpm', 'war3map.shd', 'war3map.doo', 'war3map.w3d', 'war3map.w3b']
SELVA = (67, 35, 121, 155)       # recortes en casillas de la plantilla (x0, y0, x1, y1), como zandalari_v26m.py
TEMPLO = (3, 77, 69, 153)
OX, OY = -8192., -12288.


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
    return rows


def cadenas(data, levels):
    """Valores de texto (tipo 3) de cada objeto del w3d/w3b: {código: [cadenas]}."""
    pos, out = 4, {}
    for _ in range(2):
        count, = unpack_from("<I", data, pos)
        pos += 4
        for _ in range(count):
            old, new, size = unpack_from("<4s4sI", data, pos)
            pos += 12
            vals = out.setdefault(new if any(new) else old, [])
            for _ in range(size):
                field, kind = unpack_from("<4sI", data, pos)
                pos += 8 + levels
                if kind == 3:
                    end = data.index(0, pos)
                    vals.append(data[pos:end].decode('latin-1'))
                    end += 1
                else:
                    end = pos + 4
                pos = end + 4
    assert pos == len(data)
    return out


def norm(p):
    p = p.replace('/', '\\').casefold()
    return p[:-4] + '.mdx' if p.endswith('.mdl') else p


def dentro(x, y, r):
    tx, ty = (x - OX) / 128, (y - OY) / 128
    return r[0] <= tx <= r[2] and r[1] <= ty <= r[3]


# Archivos de la plantilla y sus nombres en war3map.imp.
imp = (SRC / 'war3map.imp').read_bytes()
ver, n = unpack_from('<II', imp)
assert ver == 1
nombres, p = {}, 8
for _ in range(n):
    p += 1
    e = imp.index(b'\0', p)
    nom = imp[p:e].decode('utf-8')
    nombres[nom.casefold()] = nom
    p = e + 1
archivos = {}
for raiz, _, fs in os.walk(SRC):
    for f in fs:
        rel = os.path.relpath(os.path.join(raiz, f), SRC)
        if ('/' not in rel and rel.startswith('war3map')) or rel in ('(attributes)', '(listfile)'):
            continue
        archivos[rel.replace('/', '\\').casefold()] = rel
assert set(archivos) == set(nombres), (len(archivos), len(nombres))

usados = {r[:4] for r in doodads((SRC / 'war3map.doo').read_bytes())
          if dentro(*unpack_from('<ff', r, 8), SELVA) or dentro(*unpack_from('<ff', r, 8), TEMPLO)}
refs = set()
for nom, lv in (('war3map.w3d', 8), ('war3map.w3b', 0)):
    for cod, vals in cadenas((SRC / nom).read_bytes(), lv).items():
        if cod in usados:
            refs.update(vals)
pedidos, sin = set(), []
for r in refs:
    k = norm(r)
    if not k or k == '*' or ',' in k or k.startswith('trigstr'):
        continue
    hit = [f for f in archivos if f == k or f == k + '.mdx' or re.fullmatch(re.escape(k) + r'\d+\.mdx', f)]
    pedidos.update(hit)
    if not hit:
        sin.append(r)
pedidos.update(f for f in archivos if f.startswith('doodads\\'))
pendientes = list(pedidos)
while pendientes:
    k = pendientes.pop()
    if k.endswith('.mdx'):
        for m in re.findall(rb'[\x20-\x7e]{3,259}?\.(?:blp|tga|mdx|mdl)', (SRC / archivos[k]).read_bytes(), re.I):
            q = norm(m.decode('latin-1'))
            if q in archivos and q not in pedidos:
                pedidos.add(q)
                pendientes.append(q)
fuera = sorted(f for f in pedidos if f.startswith('terrainart\\') and f != 'terrainart\\barrens\\barrens_dirtgrass.blp')
pedidos -= set(fuera)
pedidos.add('terrainart\\barrens\\barrens_dirtgrass.blp')
# Sólo una luz, sin geosets: sus piezas no se colocan (zandalari_v26m.py).
pedidos.discard('war3mapimported\\omnilightorangesmall.mdx')
assert all(not f.startswith(('replaceabletextures\\cliff', 'terrainart\\')) or f == 'terrainart\\barrens\\barrens_dirtgrass.blp'
           for f in pedidos)

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / 'imports').mkdir(parents=True)
for m in MIEMBROS:
    shutil.copyfile(SRC / m, OUT / m)
filas = []
for k in sorted(pedidos):
    rel = archivos[k]
    (OUT / 'imports' / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / rel, OUT / 'imports' / rel)
    filas.append(f'{nombres[k]}\t{rel}')
(OUT / 'imports.tsv').write_text('\n'.join(filas) + '\n', encoding='utf-8')
tam = sum((OUT / 'imports' / f.split('\t')[1]).stat().st_size for f in filas)
print(len(usados), 'tipos de doodad en los recortes;', len(filas), 'imports,', tam // 1024, 'KB')
print('del juego (no importados):', sorted(sin))
print('TerrainArt de la plantilla sin copiar:', fuera)
