#!/usr/bin/env python3
"""v34j (08/12/2026): la nebulosa del menú (SelNebula.mdx, girada con mdx_rotar_eje.py) con sus capas más juntas en
profundidad, para que la de delante encaje con la cámara sin que la del fondo deje bordes (Leon: se veía muy grande).
Añade al ayudante raíz del giro una escala fija (1, 1, C) en su secuencia global: escala el eje de profundidad del
modelo (Z del modelo, −Y del mundo) antes del giro. Con C = 0,25 la capa de fondo pasa de −230 a −57,5 y la unidad va
a escala 2,23 (antes 2,8). Geometría, materiales, huesos y secuencias no cambian.
Uso: nebula_v34j.py IN_MDX OUT_MDX
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mdx_cizalla as mc

C = 0.25
src = Path(sys.argv[1]).read_bytes()
cs = mc.chunks(src)
help_ = [d for t, d in cs if t == b'HELP']
assert len(help_) == 1
d = help_[0]
offs = mc.node_offsets(b'HELP', d)
assert len(offs) == 1 and offs[0] == 0
n = struct.unpack_from('<I', d, 0)[0]
assert n == len(d) and d[96:100] == b'KGRT' and b'KGSC' not in d, 'ayudante inesperado'
cnt, interp, gs = struct.unpack_from('<III', d, 100)
assert cnt == 1 and interp == 0 and n == 96 + 4 + 12 + 4 + 16
d += b'KGSC' + struct.pack('<IIII', 1, 0, gs, 0) + struct.pack('<3f', 1., 1., C)
struct.pack_into('<I', d, 0, len(d))
out = src[:4] + b''.join(t + struct.pack('<I', len(x)) + bytes(x) for t, x in cs)
Path(sys.argv[2]).write_bytes(out)
print('SelNebula: profundidad ×%g (%d → %d bytes)' % (C, len(src), len(out)))
