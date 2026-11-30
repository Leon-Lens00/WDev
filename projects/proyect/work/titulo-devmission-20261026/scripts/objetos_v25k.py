#!/usr/bin/env python3
"""v25k (26/11/2026): recargas de las habilidades de personaje × 0,75, la R × 0,6 (sobre las de v25d).

Leon: "rebajemos un 25 % los CD de las habilidades QWER etc también, y un 40 a la R"; las mismas de v25d (Q W E R X
T A S). Puentes AGk*, AFz*, ATr*, ANa*, ATb*, ACb*, AKp*, AVp*, AVt* con acdn: la tecla
sale de ahky. El texto (aub1) dice la recarga nueva (admite decimales).
Uso: objetos_v25k.py ENTRADA.w3a SALIDA.w3a   (ENTRADA = w3a de v25j)
"""
from pathlib import Path
import re, struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a

a_in, a_out = sys.argv[1:3]
PRE = (b'AGk', b'AFz', b'ATr', b'ANa', b'ATb', b'ACb', b'AKp', b'AVp', b'AVt')
ver, tabs = parse_w3a(Path(a_in).read_bytes())
n = 0
for tab in tabs:
    for k, r in enumerate(tab):
        if r[1][:3] not in PRE:
            continue
        mods = r[2]
        cds = [m for m in mods if m[0] == b'acdn']
        if not cds:
            continue
        tecla = [m[4] for m in mods if m[0] == b'ahky'][0].rstrip(b'\0').decode()
        f = 0.6 if tecla == 'R' else 0.75
        assert len(cds) == 1, r[1]
        cd = round(struct.unpack('<f', cds[0][4])[0] * f, 2)
        txt = ('%.2f' % cd).rstrip('0').rstrip('.').replace('.', ',')
        km = []
        vistos = 0
        for mid, ty, lvl, dat, v, end in mods:
            if mid == b'acdn':
                v = struct.pack('<f', cd)
            elif mid == b'aub1' and b'Recarga' in v:
                t = v.decode('utf-8')
                t2 = re.sub(r'Recarga [0-9]+(?:,[0-9]+)? s', 'Recarga %s s' % txt, t, count=1)
                assert t2 != t, t
                v = t2.encode('utf-8')
                vistos += 1
            km.append((mid, ty, lvl, dat, v, end))
        assert vistos == 1, r[1]
        tab[k] = (r[0], r[1], km)
        print(r[1].decode(), tecla, cd)
        n += 1
assert n == 50, n
out = encode_w3a(ver, tabs)
assert encode_w3a(*parse_w3a(out)) == out
Path(a_out).write_bytes(out)
print('w3a v25k:', len(out), 'bytes;', n, 'puentes')
