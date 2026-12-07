#!/usr/bin/env python3
"""v33n (07/12/2026): objetos.

w3u
- Escala de las 89 comunes/élites con el modelo del jefe ('zb'/'zx', objetos_v33k.py): usca y ussc iban con tipo de
  variable 2 (unreal) y UnitMetaData.slk los declara 'real' (1); el juego no leía la escala y salían a escala 0 (Leon:
  Negro Cabeza común y élite invisibles). Se corrige el tipo en toda fila donde no coincida con UnitMetaData (sólo
  usca/ussc; udef de 10 héroes también va como 2 y se deja: lo informa el resumen).
- Pozo del Sol ('nPzS'): sin Aloc (sólo Avul) para que se pueda atacar en el tramo del centro de VP.
w3b
- Piezas del decorado de la Torre (torre_v33n.py), sobre 'LTw0' (muro de piedra, visible y sin selección): modelo del
  juego, una variación, giro libre y paso propio (4x4/2x2/8x8; puertas sin paso, las bloquean 'YTpc').
Uso: objetos_v33n.py W3U_IN W3U_OUT W3B_IN W3B_OUT UnitMetaData.slk"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk

U_IN, U_OUT, B_IN, B_OUT, META = sys.argv[1:6]

# ---- w3u
b = Path(U_IN).read_bytes()
ver, t = parse(b)
assert encode(ver, t) == b
tipo = {'int': 0, 'bool': 0, 'real': 1, 'unreal': 2}
esperado = {k: tipo.get(r.get('type'), 3) for k, r in leer_slk(META).items()}
corregidas, otros = [], {}
for tab in t:
    for i, r in enumerate(tab):
        mods = list(r[2])
        for j, m in enumerate(mods):
            f = m[0].decode()
            e = esperado.get(f)
            if e is None or e == m[1] or e == 3:
                continue
            if f in ('usca', 'ussc') and m[1] == 2 and e == 1:
                mods[j] = (m[0], 1) + tuple(m[2:])
                corregidas.append(r[1].decode())
            else:
                otros.setdefault((f, m[1], e), []).append((r[1] or r[0]).decode())
        tab[i] = (r[0], r[1], mods) + tuple(r[3:])
filas = sorted(set(corregidas))
assert len(filas) == 89 and all(x[:2] in ('zb', 'zx') for x in filas), filas
pozo = 0
for tab in t:
    for i, r in enumerate(tab):
        if r[1] == b'nPzS':
            mods = list(r[2])
            for j, m in enumerate(mods):
                if m[0] == b'uabi':
                    assert m[2] == b'Avul,Aloc', m[2]
                    mods[j] = (m[0], m[1], b'Avul') + tuple(m[3:])
                    pozo += 1
            tab[i] = (r[0], r[1], mods) + tuple(r[3:])
assert pozo == 1
o = encode(ver, t)
assert encode(*parse(o)) == o
Path(U_OUT).write_bytes(o)
print('w3u: escala real en %d filas zb/zx; Pozo del Sol sin Aloc' % len(filas))
for k, v in sorted(otros.items()):
    print('  sin tocar: %s tipo %d (meta %d) en %d filas: %s' % (k[0], k[1], k[2], len(v), ' '.join(v[:10])))

# ---- w3b
b = Path(B_IN).read_bytes()
ver, t = parse(b)
assert encode(ver, t) == b
ids = {r[1] for tab in t for r in tab}
fin = b'\x00\x00\x00\x00'
S = lambda s: s.encode('utf-8')
I = lambda x: struct.pack('<i', x)
F = lambda x: struct.pack('<f', x)
P4, P2, P8, NO = 'PathTextures\\4x4Default.tga', 'PathTextures\\2x2Default.tga', 'PathTextures\\8x8Default.tga', ''
PIEZAS = [
    ('Bx00', 'Torre: muro', 'Doodads\\LordaeronSummer\\Terrain\\StoneWall0\\StoneWall04.mdl', P4),
    ('Bx01', 'Torre: reja', 'Doodads\\LordaeronSummer\\Terrain\\Gate\\Gate.mdl', NO),
    ('Bx02', 'Torre: puerta de piedra', 'Doodads\\LordaeronSummer\\Terrain\\StoneWall0\\StoneWall02.mdl', NO),
    ('Bx03', 'Torre: puerta mágica', 'Doodads\\Terrain\\DalaranMagicalPenWall\\DalaranMagicalPenWall.mdl', NO),
    ('Bx04', 'Torre: granja élfica', 'buildings\\other\\ElvenFarm\\ElvenFarm.mdl', P8),
    ('Bx05', 'Torre: farol', 'Doodads\\Cityscape\\Structures\\City_LowWall_TallEndCapWithLantern\\'
     'City_LowWall_TallEndCapWithLantern.mdl', P2),
    ('Bx06', 'Torre: columna', 'Doodads\\Cityscape\\Structures\\City_ColumnSingle\\City_ColumnSingle.mdl', P2),
    ('Bx07', 'Torre: bóveda arcana', 'buildings\\human\\ArcaneVault\\ArcaneVault.mdl', P8),
    ('Bx08', 'Torre: rocas', 'Doodads\\Terrain\\RockChunks\\RockChunks3.mdl', P2),
    ('Bx09', 'Torre: pozo lunar', 'buildings\\nightelf\\MoonWell\\MoonWell.mdl', P8),
    ('Bx0A', 'Torre: torre élfica', 'buildings\\other\\ElvenGuardMagicTower\\ElvenGuardMagicTower.mdl', P8),
]
for nid, nom, mdl, paso in PIEZAS:
    assert nid.encode() not in ids, nid
    mods = [(b'bnam', 3, S(nom), fin), (b'bfil', 3, S(mdl), fin), (b'bvar', 0, I(1), fin),
            (b'bptx', 3, S(paso), fin), (b'bptd', 3, S(''), fin), (b'bfxr', 2, F(-1.), fin),
            (b'bmis', 2, F(0.5), fin), (b'bmas', 2, F(3.), fin), (b'bshd', 3, S(''), fin),
            (b'bgse', 0, I(0), fin), (b'bsmm', 0, I(0), fin), (b'btar', 3, S('decoration'), fin),
            (b'bfvi', 0, I(1), fin)]
    t[1].append((b'LTw0', nid.encode(), mods))
o = encode(ver, t)
assert encode(*parse(o)) == o
Path(B_OUT).write_bytes(o)
print('w3b: +%d piezas de la Torre (%s..%s)' % (len(PIEZAS), PIEZAS[0][0], PIEZAS[-1][0]))
