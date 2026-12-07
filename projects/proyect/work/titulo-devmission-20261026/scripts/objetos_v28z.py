#!/usr/bin/env python3
"""v28z (01/12/2026): objetos sobre los de v28y. Leon: "CD de todas las habilidades activables subiran a un 35%".

- ASq1-ASq4 (Q W E R del Soldado): acdn ×1,35 redondeado a centésimas (9,75→13,16; 14,62→19,74; 27→36,45) y la
  línea de recarga de su descripción.
Uso: objetos_v28z.py ENTRADA.w3a SALIDA.w3a
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
S = lambda v: v.encode('utf-8')
aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: k for k, r in enumerate(atab[1])}
coma = lambda v: '%g' % v  # las descripciones de ASq1-ASq4 usan punto ("Recarga 9.75 s")
for rid, viejo, nuevo in [(b'ASq1', 9.75, 13.16), (b'ASq2', 14.62, 19.74), (b'ASq3', 14.62, 19.74), (b'ASq4', 27., 36.45)]:
    base, _, mods = atab[1][A[rid]]
    cd = [m for m in mods if m[0] == b'acdn']
    assert len(cd) == 1 and abs(struct.unpack('<f', cd[0][4])[0] - viejo) < 1e-3, (rid, cd)
    assert abs(round(viejo * 1.35, 2) - nuevo) < 1e-9
    fuera = []
    for mid, ty, lvl, dat, v, end in mods:
        if mid == b'acdn':
            v = struct.pack('<f', nuevo)
        elif mid == b'aub1':
            t = S('Recarga %s s' % coma(viejo))
            assert v.count(t) == 1, (rid, v)
            v = v.replace(t, S('Recarga %s s' % coma(nuevo)))
        fuera.append((mid, ty, lvl, dat, v, end))
    atab[1][A[rid]] = (base, rid, fuera)
As = encode_w3a(aver, atab)
assert encode_w3a(*parse_w3a(As)) == As
Path(a_out).write_bytes(As)
print('w3a recargas Q W E R ×1,35')
