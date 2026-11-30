#!/usr/bin/env python3
"""v24l (25/11/2026): piezas del localizador de bolsas y los imports nuevos.

- 'hbjb' = copia de 'hbjt' (icono de la tienda) con war3mapImported\\BolsaIcono.mdx.
- 'ubjb' = copia de 'ubjt' (esfera de la tienda) con war3mapImported\\OroEsfera.mdx.
- war3map.imp: + DialogoAbrir.wav, DialogoEscribir.wav (sonidos_dialogo_v24l.py), BolsaIcono.mdx, OroEsfera.mdx y
  OroEsferaBrillo.blp (efectos_v24l.py).
Uso: objetos_v24l.py IN_W3U OUT_W3U IN_IMP OUT_IMP
"""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

W_IN, W_OUT, I_IN, I_OUT = (Path(a) for a in sys.argv[1:5])
IMPORTS = ['war3mapImported\\DialogoAbrir.wav', 'war3mapImported\\DialogoEscribir.wav',
           'war3mapImported\\BolsaIcono.mdx', 'war3mapImported\\OroEsfera.mdx', 'war3mapImported\\OroEsferaBrillo.blp']

version, tablas = parse(W_IN.read_bytes())
filas = {new: (base, new, mods) for base, new, mods in tablas[1]}


def copia(de, rid, cambios):
    assert rid not in filas and de in filas, (de, rid)
    base, _, mods = filas[de]
    campos = {c for c, *_ in mods}
    assert set(cambios) <= campos, set(cambios) - campos
    m = [(c, ty, cambios.get(c, v), rid) for c, ty, v, _ in mods]
    tablas[1].append((base, rid, m))
    filas[rid] = tablas[1][-1]


copia(b'hbjt', b'hbjb', {b'umdl': b'war3mapImported\\BolsaIcono.mdx', b'unam': b'Gold bag icon'})
copia(b'ubjt', b'ubjb', {b'umdl': b'war3mapImported\\OroEsfera.mdx'})
out = encode(version, tablas)
assert encode(*parse(out)) == out
W_OUT.write_bytes(out)

imp = I_IN.read_bytes()
iv, n = struct.unpack_from('<II', imp, 0)
assert iv == 1
i, nombres = 8, []
for _ in range(n):
    j = imp.index(b'\0', i + 1)
    nombres.append(imp[i + 1:j].decode('utf-8'))
    i = j + 1
assert i == len(imp)
for p in IMPORTS:
    assert p not in nombres, p
extra = b''.join(bytes([13]) + p.encode() + b'\0' for p in IMPORTS)
I_OUT.write_bytes(struct.pack('<II', 1, n + len(IMPORTS)) + imp[8:] + extra)
print(f'v24l: hbjb, ubjb; imports {n} -> {n + len(IMPORTS)}')
