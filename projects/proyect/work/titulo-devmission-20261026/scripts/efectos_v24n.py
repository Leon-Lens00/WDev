#!/usr/bin/env python3
"""v24n: aviso READY (ModelEditor/exports/ready-nebula-v4.zip, de Leon; sólo lectura).

El modelo mira a +Z (letras en el plano XY, como la Nebulosa del título, cámara cenital). La cámara de juego mira
hacia +Y desde 304° (56° bajo la horizontal), así que el plano se vería aplastado un 17 %. Se gira el hueso raíz
"Origin" (ObjectId 0, padre de todo, pivote en 0,0,0) 34° sobre X con una rotación fija (KGRT sin interpolar, claves
al principio y al final de Birth, Stand y Death): la cara queda de frente a la cámara de juego. Nada más cambia.
Texturas: las 11 BLP del zip con sus rutas ReadyNebulaV4\\Nombre.blp, sin tocar.
Uso: efectos_v24n.py ZIP DIR_SALIDA
"""
import math, struct, sys, zipfile
from pathlib import Path

z = zipfile.ZipFile(sys.argv[1])
out = Path(sys.argv[2]); (out / 'ReadyNebulaV4').mkdir(parents=True, exist_ok=True)
b = bytearray(z.read('Ready_Nebula.mdx'))


def chunk(tag):
    i = 4
    while i < len(b):
        n = struct.unpack_from('<I', b, i + 4)[0]
        if b[i:i + 4] == tag:
            return i, n
        i += 8 + n
    raise KeyError(tag)


i, n = chunk(b'BONE')
o = i + 8
assert struct.unpack_from('<I', b, o)[0] == 96, 'Origin ya tiene pistas'
assert b[o + 4:o + 84].split(b'\0')[0] == b'Origin' and struct.unpack_from('<ii', b, o + 84) == (0, -1)
p, _ = chunk(b'PIVT')
assert struct.unpack_from('<3f', b, p + 8) == (0., 0., 0.)
h = math.radians(34.) / 2
q = (math.sin(h), 0., 0., math.cos(h))
claves = [0, 2760, 3000, 3500, 3700, 3800]
kgrt = b'KGRT' + struct.pack('<IIi', len(claves), 0, -1) + b''.join(struct.pack('<i4f', t, *q) for t in claves)
b[o + 96:o + 96] = kgrt
struct.pack_into('<I', b, o, 96 + len(kgrt))
struct.pack_into('<I', b, i + 4, n + len(kgrt))
(out / 'ReadyNebula.mdx').write_bytes(b)
blp = sorted(m for m in z.namelist() if m.startswith('ReadyNebulaV4/') and m.endswith('.blp'))
assert len(blp) == 11, blp
for m in blp:
    (out / m).write_bytes(z.read(m))
print(f'ReadyNebula.mdx {len(b)} bytes (Origin girado 34° sobre X), {len(blp)} BLP')
