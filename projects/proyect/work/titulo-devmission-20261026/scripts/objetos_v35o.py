#!/usr/bin/env python3
"""v35o (09/12/2026), sobre los objetos de v35n. Leon: «antes eran 2 jefes, ahora que hay 3 es mucha vida y duración;
reducir a lo equivalente a 1,85 jefes entre los 3». La vida (uhpm) de cada jefe 'zj' pasa a 1,85 / 3 de la que tenía
(redondeada), salvo los de la Torre ('zjD0'-'zjD9', raza 13), que siguen con 2 jefes por wave (Jefe_NJ).
Uso: objetos_v35o.py IN_W3U OUT_W3U
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402

F = 1.85 / 3
u_in, u_out = sys.argv[1:3]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
n = torre = 0
antes, despues = [], []
for t in tables:
    for k, (base, new, mods) in enumerate(t):
        rid = new or base
        if rid[:2] != b'zj':
            continue
        if rid[2:3] == b'D':
            torre += 1
            continue
        nm = []
        for mid, ty, v, end in mods:
            if mid == b'uhpm':
                assert ty == 0
                hp = struct.unpack('<i', v)[0]
                nv = int(hp * F + 0.5)
                antes.append(hp)
                despues.append(nv)
                v = struct.pack('<i', nv)
                n += 1
            nm.append((mid, ty, v, end))
        t[k] = (base, new, nm)
assert n == 130 and torre == 10, (n, torre)
Path(u_out).write_bytes(encode(version, tables))
print('jefes', n, 'vida', min(antes), '-', max(antes), '->', min(despues), '-', max(despues), '; Torre sin cambio', torre)
