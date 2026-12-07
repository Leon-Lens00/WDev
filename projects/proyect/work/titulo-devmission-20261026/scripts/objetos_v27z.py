#!/usr/bin/env python3
"""v27z (30/11/2026): unidades del Fénix con los modelos de DotA 6.83d, sobre los objetos de v27y.

- hFe1 (huevo de la R) pasa a ser el sol de la Supernova de DotA: war3mapImported\\OrbFireX.mdx a escala 2 (como h0CV).
- hFw1 nuevo (copia de hFn1): suelo de la Supernova, war3mapImported\\Warmth.mdx a escala 1 (como h0BX); el código le
  pega PhoenixDown_2.
- hFsp nuevo (copia de hFn1): espíritu de fuego, war3mapImported\\FireSpirit_2.mdx a escala 2,5 (como en DotA).
Uso: objetos_v27z.py ENTRADA.w3u SALIDA.w3u
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import encode, parse

u_in, u_out = sys.argv[1:3]
R = lambda v: struct.pack('<f', v)
S = lambda v: v.encode('utf-8')
uver, utab = parse(Path(u_in).read_bytes())
assert encode(uver, utab) == Path(u_in).read_bytes()
U = {r[1]: r for r in utab[1]}
assert b'hFe1' in U and b'hFn1' in U and b'hFw1' not in U and b'hFsp' not in U


def cambia_u(i, cambios):
    base, nid, mods = U[i]
    assert {m[0] for m in mods} >= set(cambios), (i, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, cambios.get(mid, v), end) for mid, ty, v, end in mods])
    utab[1][utab[1].index(U[i])] = fila
    U[i] = fila


def copia_u(i, nid, cambios):
    base, _, mods = U[i]
    assert {m[0] for m in mods} >= set(cambios), (i, set(cambios) - {m[0] for m in mods})
    fila = (base, nid, [(mid, ty, cambios.get(mid, v), end) for mid, ty, v, end in mods])
    utab[1].append(fila)
    U[nid] = fila


cambia_u(b'hFe1', {b'umdl': S('war3mapImported\\OrbFireX.mdx'), b'unam': S('Sol de la Supernova (Fénix)'),
                   b'usca': R(2.0)})
copia_u(b'hFn1', b'hFw1', {b'umdl': S('war3mapImported\\Warmth.mdx'), b'unam': S('Suelo de la Supernova (Fénix)'),
                           b'usca': R(1.0)})
copia_u(b'hFn1', b'hFsp', {b'umdl': S('war3mapImported\\FireSpirit_2.mdx'), b'unam': S('Espíritu de fuego (Fénix)'),
                           b'usca': R(2.5)})
us = encode(uver, utab)
assert encode(*parse(us)) == us
Path(u_out).write_bytes(us)
print('w3u: hFe1 cambiada, +2 (hFw1, hFsp)')
