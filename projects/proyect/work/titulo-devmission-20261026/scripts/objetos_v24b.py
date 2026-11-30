#!/usr/bin/env python3
"""v24b (25/11/2026): unidades de retrato de los personajes de D.O.N para el panel de la selección de héroe.

Copias de 'dta0' (Dialogue portrait Tauren) con el modelo fijo de retrato_fijo_v24b.cjs. Celdas 2-8.
Uso: objetos_v24b.py IN_W3U OUT_W3U
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode

RETRATOS = [('dpg2', 'Goku'), ('dpf3', 'Freezer'), ('dpt4', 'Trunks'), ('dpn5', 'Naruto'), ('dpk6', 'Kurama'),
            ('dpv7', 'Vegeta'), ('dpw8', 'Vegito')]
src = Path(sys.argv[1]).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
ids = {rid for tab in tables for _b, rid, _m in tab} | {b for tab in tables for b, _r, _m in tab}
for rid, _ in RETRATOS:
    assert rid.encode() not in ids, rid
plantilla = [e for e in tables[1] if e[1] == b'dta0']
assert len(plantilla) == 1
base, _rid, mods = plantilla[0]
for rid, nombre in RETRATOS:
    nuevo = []
    for m in mods:
        if m[0] == b'umdl':
            m = (m[0], m[1], f'war3mapImported\\Retrato{nombre}.mdx'.encode(), m[3])
        elif m[0] == b'unam':
            m = (m[0], m[1], f'Retrato {nombre} (v24b)'.encode(), m[3])
        nuevo.append(m)
    assert sum(m[0] in (b'umdl', b'unam') for m in nuevo) == 2
    tables[1].append((base, rid.encode(), nuevo))
salida = encode(version, tables)
assert encode(*parse(salida)) == salida
Path(sys.argv[2]).write_bytes(salida)
print('retratos', len(RETRATOS))
