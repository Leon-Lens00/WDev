#!/usr/bin/env python3
"""v31p (05/12/2026): habilidad 'AUIt' (ANcl, sin objetivo, instantánea) en la casilla (0,1) del controlador, tecla U:
apaga o enciende la interfaz del jugador (v31p.py). Plantilla: 'ATb4' (puente ANcl de las R).
Uso: objetos_v31p.py IN_W3A OUT_W3A
"""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a
a_in, a_out = sys.argv[1:3]
B = Path(a_in).read_bytes()
ver, tab = parse_w3a(B)
assert encode_w3a(ver, tab) == B
ids = {r[1] for r in tab[1]}
assert b'AUIt' not in ids
base, _, mods = next(r for r in tab[1] if r[1] == b'ATb4')
assert base == b'ANcl'
S = lambda t: t.encode('utf-8')
I = lambda n: struct.pack('<i', n)
F = lambda x: struct.pack('<f', x)
NUEVO = {b'anam': S('Interfaz (encender/apagar)'), b'ahky': b'U',
         b'aart': S('ReplaceableTextures\\CommandButtons\\BTNTome.blp'),
         b'atp1': S('Interfaz (|cffffcc00U|r)'),
         b'aub1': S('Apaga o enciende tu interfaz: paneles, textos y barras. La cámara sigue igual. Sólo te afecta a ti.'),
         b'aran': F(0.), b'acdn': F(0.), b'amcs': I(0), b'acas': F(0.),
         b'Ncl1': F(0.), b'Ncl2': I(0), b'Ncl3': I(1), b'Ncl4': F(0.), b'Ncl5': I(0), b'Ncl6': b'roar',
         b'abpx': I(0), b'abpy': I(1)}
hechos = set()
nuevos = []
for mid, ty, lvl, dat, val, end in mods:
    if mid in NUEVO:
        val = NUEVO[mid]
        hechos.add(mid)
    nuevos.append((mid, ty, lvl, dat, val, end))
assert hechos == set(NUEVO), set(NUEVO) - hechos
tab[1].append((b'ANcl', b'AUIt', nuevos))
out = encode_w3a(ver, tab)
assert encode_w3a(*parse_w3a(out)) == out
Path(a_out).write_bytes(out)
print('AUIt añadida')
