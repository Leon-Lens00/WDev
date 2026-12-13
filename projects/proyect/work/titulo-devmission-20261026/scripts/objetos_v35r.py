#!/usr/bin/env python3
"""v35r (09/12/2026), sobre los objetos de v35q (Leon: «aplica» la variedad de jefes de la Torre).
- w3u: 10 jefes nuevos 'zjT0'-'zjT9', copia del 'zjD' k del mismo índice (misma base, vida, daño y campos) con el
  nombre, modelo del juego, icono, escala y tinte de los jefes de TD Dark Citadel v1.6d. Salen en la segunda wave de los
  tramos 0-3 y en la primera del tramo 4 (v35r.py), para que el Cuy siga cerrando la Torre.
- w3u: 10 iconos de indicador 'yiT0'-'yiT9', copia de 'yiD0' con su modelo JefeIconoRazaTk.mdx.
- mdx: JefeIconoRazaTk.mdx = JefeIconoRazaD0.mdx con la textura del botón del jefe (TEXS: ruta fija de 260 bytes).
Uso: objetos_v35r.py IN_W3U OUT_W3U ICONO_D0_MDX DIR_SALIDA_MDX
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402

# k: (nombre, modelo, icono, escala, tinte r g b o None)
J = [
    ('Jefe: Jefe Centauro', 'units\\creeps\\CentaurKhan\\CentaurKhan.mdl', 'BTNCentaurKhan', 3.2, None),
    ('Jefe: Boss', 'units\\demon\\ChaosHellscream\\ChaosHellscream.mdl', 'BTNChaosGrom', 3.0, None),
    ('Jefe: Colosus Naga', 'units\\naga\\NagaRoyalGuard\\NagaRoyalGuard.mdl', 'BTNNagaMyrmidonRoyalGuard', 3.0, None),
    ("Jefe: Mala'gaShai", 'units\\creeps\\CentaurKhan\\CentaurKhan.mdl', 'BTNCentaurKhan', 3.6, (255, 120, 120)),
    ('Jefe: Coloso del Mar', 'Units\\Creeps\\SeaGiantGreen\\SeaGiantGreen.mdl', 'BTNSeaGiantGreen', 3.0, None),
    ('Jefe: Spectrum 3XE', 'units\\creeps\\VoidWalker\\VoidWalker.mdl', 'BTNVoidWalker', 2.8, None),
    ('Jefe: Nadacash Spectrum', 'units\\creeps\\VoidWalker\\VoidWalker.mdl', 'BTNVoidWalker', 3.0, (255, 215, 90)),
    ('Jefe: LoconM17 Spectrum', 'units\\creeps\\VoidWalker\\VoidWalker.mdl', 'BTNVoidWalker', 3.3, (255, 90, 90)),
    ('Jefe: Toleshy Spectrum', 'units\\creeps\\VoidWalker\\VoidWalker.mdl', 'BTNVoidWalker', 3.6, (110, 170, 255)),
    ('Jefe: Illidan demonio', 'units\\nightelf\\EvilIllidan\\IllidanEvil.mdl', 'BTNEvilIllidan', 3.0, None),
]

u_in, u_out, ico_in, mdx_dir = sys.argv[1:5]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
t = tables[1]
ids = {r[1] for r in t}
fila = {r[1]: r for r in t}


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


for k, (nom, mdl, btn, esc, tinte) in enumerate(J):
    rid, plantilla = ('zjT%d' % k).encode(), ('zjD%d' % k).encode()
    assert rid not in ids and plantilla in ids, rid
    base, _, mods = fila[plantilla]
    assert all(e == b'\0\0\0\0' for *_, e in mods), plantilla
    c = {b'unam': (3, nom.encode('utf-8')), b'umdl': (3, mdl.encode()),
         b'uico': (3, ('ReplaceableTextures\\CommandButtons\\%s.blp' % btn).encode()),
         b'usca': (1, struct.pack('<f', esc)), b'ussc': (1, struct.pack('<f', esc))}
    if tinte:
        c[b'uclr'], c[b'uclg'], c[b'uclb'] = ((0, struct.pack('<i', x)) for x in tinte)
    t.append((base, rid, cambia(mods, rid, c)))

    iid = ('yiT%d' % k).encode()
    assert iid not in ids
    ib, _, imods = fila[b'yiD0']
    imdl = 'UI\\HealthBarsHorizontal\\JefeIconoRazaT%d.mdx' % k
    t.append((ib, iid, cambia(imods, iid, {b'umdl': (3, imdl.encode()),
                                            b'unam': (3, ('Boss icon raza T %d' % k).encode())})))

Path(u_out).write_bytes(encode(version, tables))

d = Path(ico_in).read_bytes()
i = d.index(b'TEXS')
assert struct.unpack_from('<I', d, i + 4)[0] == 268
viejo = b'ReplaceableTextures\\CommandButtons\\BTNPeasant.blp'
assert d[i + 12:i + 12 + len(viejo)] == viejo
Path(mdx_dir).mkdir(parents=True, exist_ok=True)
for k, (_, _, btn, _, _) in enumerate(J):
    ruta = ('ReplaceableTextures\\CommandButtons\\%s.blp' % btn).encode()
    nd = d[:i + 12] + ruta.ljust(260, b'\0') + d[i + 12 + 260:]
    assert len(nd) == len(d)
    (Path(mdx_dir) / ('JefeIconoRazaT%d.mdx' % k)).write_bytes(nd)
print('jefes 10, iconos 10, mdx 10')
