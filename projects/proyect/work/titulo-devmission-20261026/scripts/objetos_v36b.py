#!/usr/bin/env python3
"""v36b (11/12/2026), sobre los objetos de v36a. Leon: nivel 5 de la Torre con jefes meme.
- w3u: 'zjT0' Tío Quispe, 'zjT1' Caníbal Torres (base nlpr, la de la élite Aníbal), 'zjT2' Manifestante lanzapiedras
  (a distancia, piedra), 'zjT3' Hulk (modelo de TD Dark Citadel v1.6d, war3mapImported\\Hulk.mdx, sin tinte).
  Conservan base, vida, daño y armadura de antes.
- mdx: iconos JefeIconoRazaT0-T3 con el botón de cada uno (como objetos_v35r.py).
Uso: objetos_v36b.py IN_W3U OUT_W3U ICONO_D0_MDX DIR_SALIDA_MDX
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402

BTN = 'ReplaceableTextures\\CommandButtons\\%s.blp'
# k: nombre, modelo, botón, escala, sonido, campos extra
J = [
    ('Jefe: Tío Quispe', 'war3mapImported\\TioQuispe.mdx', 'BTNPeasant', 4.0, 'VillagerMan', {}),
    ('Jefe: Caníbal Torres', 'war3mapImported\\AnibalTorres.mdx', 'BTNGhoul', 7.5, 'Ghoul',
     {b'ucs1': (3, b'MetalMediumChop')}),
    ('Jefe: Manifestante lanzapiedras', 'war3mapImported\\Manifestante.mdx', 'BTNVillagerMan1', 5.5, 'Bandit',
     {b'ua1m': (3, b'Abilities\\Weapons\\RockBoltMissile\\RockBoltMissile.mdl'), b'ushu': (3, b'Shadow')}),
    ('Jefe: Hulk', 'war3mapImported\\Hulk.mdx', 'BTNMountainGiant', 4.5, 'Abomination',
     {b'uclr': (0, struct.pack('<i', 255)), b'uclg': (0, struct.pack('<i', 255)), b'uclb': (0, struct.pack('<i', 255))}),
]

u_in, u_out, ico_in, mdx_dir = sys.argv[1:5]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
t = tables[1]
pos = {r[1]: i for i, r in enumerate(t)}


def cambia(mods, rid, campos):
    out, vistos = [], set()
    for mid, ty, v, end in mods:
        if mid in campos:
            ty2, v2 = campos[mid]
            assert ty2 == ty, (rid, mid, ty, ty2)
            v = v2
            vistos.add(mid)
        out.append((mid, ty, v, end))
    for mid, (ty, v) in campos.items():
        if mid not in vistos:
            out.append((mid, ty, v, b'\0\0\0\0'))
    return out


for k, (nom, mdl, btn, esc, snd, extra) in enumerate(J):
    rid = ('zjT%d' % k).encode()
    base, _, mods = t[pos[rid]]
    if k == 3:
        assert any(m == b'uclr' for m, *_ in mods)
    else:
        assert not any(m == b'uclr' for m, *_ in mods), rid
    if k == 2:
        assert any(m == b'ua1m' for m, *_ in mods) and base == b'ntrh'
    if k == 1:
        assert base == b'nlpr'
    c = {b'unam': (3, nom.encode('utf-8')), b'umdl': (3, mdl.encode()), b'uico': (3, (BTN % btn).encode()),
         b'usnd': (3, snd.encode()), b'usca': (1, struct.pack('<f', esc)), b'ussc': (1, struct.pack('<f', esc))}
    c.update(extra)
    t[pos[rid]] = (base, rid, cambia(mods, rid, c))

Path(u_out).write_bytes(encode(version, tables))

d = Path(ico_in).read_bytes()
i = d.index(b'TEXS')
assert struct.unpack_from('<I', d, i + 4)[0] == 268
viejo = b'ReplaceableTextures\\CommandButtons\\BTNPeasant.blp'
assert d[i + 12:i + 12 + len(viejo)] == viejo
Path(mdx_dir).mkdir(parents=True, exist_ok=True)
for k, (_, _, btn, _, _, _) in enumerate(J):
    ruta = (BTN % btn).encode()
    nd = d[:i + 12] + ruta.ljust(260, b'\0') + d[i + 12 + 260:]
    assert len(nd) == len(d)
    (Path(mdx_dir) / ('JefeIconoRazaT%d.mdx' % k)).write_bytes(nd)
print('jefes 4, iconos 4')
