#!/usr/bin/env python3
"""v36c (11/12/2026), sobre los objetos de v36b. Leon: más variedad en la Torre con los memes de TD Dark Citadel v1.6d
que están completos (modelo con andar, ataque y muerte; texturas en el mapa de origen o en la 1.27b).
- Variante 'zv'/'zw' (común/élite) de los tipos de la Torre que no tenían: 1 Spooky Scary Skeleton, 2 Plok (piedra de
  fuego), 5 Pikachu (rayo), 6 Patricio, 8 Polish Cow.
- Segunda variante 'zu'/'zy' (nueva, sólo la Torre): 0 Waluigi, 1 Billy, 3 Yoshi, 4 Cactuar (aguja), 6 Loli Killer,
  7 El Diablo Anda Suelto.
- Copia del común/élite del tipo (misma base, vida, daño, IA), con nombre, modelo war3mapImported\\MemeX.mdx y escala
  para unos 140 de alto (élite ×1,6). Hamburguesa fuera (sin andar ni ataque).
Uso: objetos_v36c.py IN_W3U OUT_W3U
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402

# (prefijo común, prefijo élite, k, nombre, modelo, escala común, misil o None)
MEMES = [
    ('zv', 'zw', 1, 'Spooky Scary Skeleton', 'MemeSpooky', 1.49, None),
    ('zv', 'zw', 2, 'Plok', 'MemePlok', 0.74, 'Abilities\\Weapons\\FireBallMissile\\FireBallMissile.mdl'),
    ('zv', 'zw', 5, 'Pikachu', 'MemePikachu', 2.2, 'Abilities\\Weapons\\FarseerMissile\\FarseerMissile.mdl'),
    ('zv', 'zw', 6, 'Patricio', 'MemePatricio', 1.09, None),
    ('zv', 'zw', 8, 'Polish Cow', 'MemePolishCow', 1.18, None),
    ('zu', 'zy', 0, 'Waluigi', 'MemeWaluigi', 1.32, None),
    ('zu', 'zy', 1, 'Billy', 'MemeBilly', 0.9, None),
    ('zu', 'zy', 3, 'Yoshi', 'MemeYoshi', 1.33, None),
    ('zu', 'zy', 4, 'Cactuar', 'MemeCactuar', 1.6, 'Abilities\\Weapons\\Arrow\\ArrowMissile.mdl'),
    ('zu', 'zy', 6, 'Loli Killer', 'MemeLoli', 1.3, None),
    ('zu', 'zy', 7, 'El Diablo Anda Suelto', 'MemeDiablo', 1.13, None),
]

u_in, u_out = sys.argv[1:3]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
t = tables[1]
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


for pc, pe, k, nom, mdl, esc, misil in MEMES:
    for pref, plant, n, e in ((pc, 'zc', nom, esc), (pe, 'ze', 'Élite: ' + nom, round(esc * 1.6, 3))):
        rid, src_id = ('%sD%d' % (pref, k)).encode(), ('%sD%d' % (plant, k)).encode()
        assert rid not in fila and src_id in fila, (rid, src_id)
        base, _, mods = fila[src_id]
        tiene = any(m == b'ua1m' for m, *_ in mods)
        assert tiene == (misil is not None), (rid, tiene)
        c = {b'unam': (3, n.encode('utf-8')), b'umdl': (3, ('war3mapImported\\%s.mdx' % mdl).encode()),
             b'usca': (1, struct.pack('<f', e)), b'ussc': (1, struct.pack('<f', e))}
        if misil:
            c[b'ua1m'] = (3, misil.encode())
        nueva = (base, rid, cambia(mods, rid, c))
        t.append(nueva)
        fila[rid] = nueva

Path(u_out).write_bytes(encode(version, tables))
print('memes', len(MEMES), 'objetos', 2 * len(MEMES))
