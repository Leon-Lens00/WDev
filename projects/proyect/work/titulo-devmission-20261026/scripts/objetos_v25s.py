#!/usr/bin/env python3
"""v25s (26/11/2026): el Pozo del Sol de Village Protectors como decoración (plan devmission-village-protectors.md).

Leon: "el pozo de sol puede salir en su misma ubicacion pero estara invulnerable o estara tipo decoracion".
- 'nPzS': copia de la Fuente de vida ('nfoh', edificio neutral con textura de paso 12x12Simple, así no se atraviesa)
  con el modelo de VP (efectos_v25s.py, war3mapImported\\PozoSol.mdx), escala 0,8 como en VP, nombre "Pozo del Sol" y
  sólo 'Avul' y 'Aloc' (sin el aura de curación 'ACnr' ni selección).
Uso: objetos_v25s.py DIR_SLK IN_W3U OUT_W3U IN_IMP OUT_IMP POZO_MDX DIR_RECURSOS
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk

SLK, W_IN, W_OUT, I_IN, I_OUT, POZO, REC = (Path(a) for a in sys.argv[1:8])
REC.mkdir(parents=True, exist_ok=True)
Z = b'\0\0\0\0'
md = leer_slk(SLK / 'UnitMetaData.slk')
KIND = {'real': 1, 'unreal': 2, 'int': 0}


def valor(mid, v):
    k = KIND.get(md[mid]['type'], 3)
    if k == 0:
        return k, struct.pack('<i', int(v))
    if k in (1, 2):
        return k, struct.pack('<f', float(v))
    return k, str(v).encode('utf-8')


src = W_IN.read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src, 'round trip differs'
usados = {(r[1] if r[1].strip(b'\0') else r[0]).decode() for tab in tables for r in tab}
assert 'nPzS' not in usados
MODELO = 'war3mapImported\\PozoSol'
cambios = {'umdl': MODELO + '.mdl', 'usca': 0.8, 'unam': 'Pozo del Sol', 'uabi': 'Avul,Aloc'}
tables[1].append((b'nfoh', b'nPzS', [(m.encode(), *valor(m, v), Z) for m, v in cambios.items()]))
out = encode(version, tables)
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
ruta = MODELO + '.mdx'
assert ruta not in nombres
I_OUT.write_bytes(struct.pack('<II', 1, n + 1) + imp[8:] + bytes([13]) + ruta.encode() + b'\0')
(REC / 'imports.tsv').write_text(f'{ruta}\t{POZO}\n')
print('nPzS Pozo del Sol; import', ruta)
