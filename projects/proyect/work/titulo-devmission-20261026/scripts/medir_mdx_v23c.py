"""Extensión de la secuencia Stand de un MDX (v23c): alto, ancho y largo en unidades del modelo (escala 1).
Como tamanos_v18c.py: extensiones guardadas en el modelo, no la pose medida; sirven para comparar modelos."""
import struct
from pathlib import Path


def stand(p):
    b = Path(p).read_bytes()
    o = 4
    while o < len(b):
        t, n = b[o:o + 4], struct.unpack_from('<I', b, o + 4)[0]
        if t == b'SEQS':
            for i in range(n // 132):
                q = o + 8 + i * 132
                if b[q:q + 80].split(b'\0')[0].decode('latin-1').lower().startswith('stand'):
                    mn = struct.unpack_from('<3f', b, q + 108)
                    mx = struct.unpack_from('<3f', b, q + 120)
                    return mx[2] - mn[2], mx[1] - mn[1], mx[0] - mn[0]
        o += 8 + n
    raise ValueError(f'{p}: sin Stand')


if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]:
        a, w, l = stand(f)
        print(Path(f).name, f'alto {a:.1f} ancho {w:.1f} largo {l:.1f}')
