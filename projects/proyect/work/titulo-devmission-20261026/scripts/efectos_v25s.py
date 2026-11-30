#!/usr/bin/env python3
"""v25s (26/11/2026): Pozo del Sol de Village Protectors 1.54 (bloque 368 de VP_ENG_V154.w3x, "PozoLife.mdx", MODL
"SunWell", copia en modelos/pozo-v25s/PozoLife-VP154.mdx).

Leon: "haciendo de efecto especial su animacion morada que tiene, al terminar las tandas tomara su color amarillo".
En el original Stand (0-3300) es el agua azul con las partículas doradas y Spell (5300-9000, sin bucle) pasa el agua a
morado (7700) sin partículas y luego hacia negro (Death). Para un morado fijo en bucle:
- Spell (5300-9000) en bucle (flags 0); el intervalo no cambia para conservar las claves de 5300 que ocultan las
  partículas doradas.
- El color del agua (GEOA, KGAC) pasa a lineal sin tangentes y las claves de 5300 (azul) y 11333 (negro) toman el
  morado de 7700: en todo Spell el color no cambia. Stand igual; Death (11867-12033) sigue negro.
Texturas: todas en war3.mpq/War3x.mpq. Uso: efectos_v25s.py ORIGINAL.mdx SALIDA.mdx
"""
import hashlib
import struct
import sys
from pathlib import Path

d = bytearray(Path(sys.argv[1]).read_bytes())
assert hashlib.sha256(d).hexdigest().startswith('ad077801dc7be136'), 'no es el Pozo de VP 1.54'
ch = {}
i = 4
while i + 8 <= len(d):
    t, n = d[i:i + 4].decode(), struct.unpack_from('<I', d, i + 4)[0]
    ch[t] = (i, n)
    i += 8 + n
# Secuencias: 132 bytes cada una; intervalo en +80, flags en +92.
o, n = ch['SEQS']
assert n == 3 * 132
nombres = [bytes(d[o + 8 + 132 * k:o + 8 + 132 * k + 80]).split(b'\0')[0] for k in range(3)]
assert nombres == [b'Stand', b'Spell', b'Death'], nombres
s = o + 8 + 132
assert struct.unpack_from('<IIfI', d, s + 80) == (5300, 9000, 0.0, 1)
struct.pack_into('<I', d, s + 92, 0)
# GEOA: una entrada de 28 bytes + KGAC hermite de 6 claves.
o, n = ch['GEOA']
assert n == 284 and struct.unpack_from('<I', d, o + 8)[0] == 284 and d[o + 36:o + 40] == b'KGAC'
nk, it, gs = struct.unpack_from('<IIi', d, o + 40)
assert (nk, it, gs) == (6, 3, -1)
claves = []
for k in range(6):
    t, *v = struct.unpack_from('<i9f', d, o + 52 + 40 * k)
    claves.append([t, v[:3]])
assert [c[0] for c in claves] == [0, 3300, 5300, 7700, 11333, 12033]
claves[2][1] = list(claves[3][1])
claves[4][1] = list(claves[3][1])
pista = struct.pack('<4sIIi', b'KGAC', 6, 1, -1) + b''.join(struct.pack('<i3f', t, *v) for t, v in claves)
entrada = struct.pack('<I', 28 + len(pista)) + bytes(d[o + 12:o + 36]) + pista
nuevo = bytes(d[:o]) + b'GEOA' + struct.pack('<I', len(entrada)) + entrada + bytes(d[o + 8 + n:])
Path(sys.argv[2]).write_bytes(nuevo)
print('PozoSol.mdx', len(nuevo), 'bytes; Spell 5300-9000 en bucle, morado fijo')
