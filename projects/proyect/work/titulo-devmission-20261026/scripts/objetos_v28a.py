#!/usr/bin/env python3
"""v28a (30/11/2026): puentes del Fénix con una orden por botón, sobre los objetos de v27z.

Los cinco (AFq1-AFq5) eran "blizzard" (copias de AIq1) y en la misma unidad se pisaban: la R lanzaba con la Q y la W
seguía lanzando. Ahora, como Tauren (ATb1-ATb4) y ATb6: Q blizzard, W flamestrike, E impale, R banish, lanzar sleep.
AFq5 (lanzar espíritu) pasa a BTNFireRocks para distinguirlo de invocar (BTNFireBolt).
Uso: objetos_v28a.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}


def cambia_a(bid, cambios):
    base, nid, mods = A[bid]
    assert {m[0] for m in mods} >= set(cambios), (bid, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, lvl, dat, cambios.get(mid, v), end) for mid, ty, lvl, dat, v, end in mods])
    atab[1][atab[1].index(A[bid])] = fila
    A[bid] = fila


for bid, orden in [(b'AFq1', 'blizzard'), (b'AFq2', 'flamestrike'), (b'AFq3', 'impale'), (b'AFq4', 'banish'),
                   (b'AFq5', 'sleep')]:
    assert [m[4] for m in A[bid][2] if m[0] == b'Ncl6'] == [b'blizzard'], bid
    cambia_a(bid, {b'Ncl6': S(orden)})
cambia_a(b'AFq5', {b'aart': S('ReplaceableTextures\\CommandButtons\\BTNFireRocks.blp')})
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a: órdenes AFq1-AFq5 y icono de AFq5')
