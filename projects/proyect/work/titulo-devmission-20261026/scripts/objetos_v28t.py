#!/usr/bin/env python3
"""v28t (30/11/2026): piezas del Invoker con modelo propio (copias de hFn1: Aloc, vuelo, sin altura, sin sombra), escala 1
(la da el j). Modelos y uso según las unidades de DotA 6.83d (e01K, e01L, e01O, u00O, n01X); el EMP sigue en dumi.
Uso: objetos_v28t.py ENTRADA.w3u SALIDA.w3u
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse

u_in, u_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
uver, utab = parse(Path(u_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
U = {r[1]: r for r in utab[1]}
PIEZAS = [(b'hIk1', 'Units\\Demon\\Infernal\\InfernalBirth.mdl', 'Meteoro (Invoker)'),
          (b'hIk2', 'Abilities\\Weapons\\DemonHunterMissile\\DemonHunterMissile.mdl', 'Rodillo del meteoro (Invoker)'),
          (b'hIk4', 'Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl', 'Estallido del EMP (Invoker)'),
          (b'hIk5', 'Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl', 'Muro de hielo (Invoker)'),
          (b'hIk6', 'Abilities\\Spells\\Items\\WandOfNeutralization\\NeutralizationMissile.mdl', 'Deafening Blast (Invoker)')]
base, _, mods = U[b'hFn1']
assert {m[0] for m in mods} >= {b'umdl', b'unam', b'usca'}
for nid, mdl, nom in PIEZAS:
    assert nid not in U, nid
    c = {b'umdl': S(mdl), b'unam': S(nom), b'usca': struct.pack('<f', 1.)}
    fila = (base, nid, [(mid, ty, c.get(mid, v), end) for mid, ty, v, end in mods])
    utab[1].append(fila)
    U[nid] = fila
us = encode(uver, utab)
assert encode(*parse(us)) == us
Path(u_out).write_bytes(us)
print('w3u +5 (hIk1, hIk2, hIk4-hIk6)')
