#!/usr/bin/env python3
"""v35p (09/12/2026), sobre los objetos de v35o (Leon):
- w3u: vida (uhpm) de las élites 'ze', 'zw' y 'zx' a la mitad (eran ×6 su común; quedan ×3).
- w3a: Q W E normales de los 9 personajes a 7 de maná (antes 10); la R sale siempre entera y su nivel sólo baja la
  recarga: en su texto, los niveles pasan a «+» y la línea gris lo dice.
Uso: objetos_v35p.py IN_W3U OUT_W3U IN_W3A OUT_W3A
"""
from pathlib import Path
import re
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode  # noqa: E402
from objetos_v12k import encode_w3a, parse_w3a  # noqa: E402

u_in, u_out, a_in, a_out = sys.argv[1:5]
src = Path(u_in).read_bytes()
version, tables = parse(src)
assert encode(version, tables) == src
n = 0
for t in tables:
    for k, (base, new, mods) in enumerate(t):
        rid = new or base
        if rid[:2] not in (b'ze', b'zw', b'zx'):
            continue
        nm = []
        hay = 0
        for mid, ty, v, end in mods:
            if mid == b'uhpm':
                assert ty == 0
                v = struct.pack('<i', max(1, int(struct.unpack('<i', v)[0] * 0.5 + 0.5)))
                hay += 1
            nm.append((mid, ty, v, end))
        assert hay == 1, rid
        n += 1
        t[k] = (base, new, nm)
assert n == 140 + 55 + 48, n
Path(u_out).write_bytes(encode(version, tables))

datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
NORM = ['ATb1', 'ATb2', 'ATb3', 'ATb4', 'ACb1', 'ACb5', 'ACb3', 'ACb4', 'AIq1', 'AIq2', 'AIq5', 'AIq4',
        'AFq1', 'AFq2', 'AFq3', 'AFq4', 'AVq1', 'AVq2', 'AVq3', 'AVq4', 'ASq1', 'ASq2', 'ASq3', 'ASq4',
        'ALq1', 'ALq2', 'ALq3', 'ALq4', 'AYq1', 'AYq2', 'AYq3', 'AYq4', 'AKq1', 'AKq2', 'AKq3', 'AKq4']
A = {r[1]: i for i, r in enumerate(atab[1])}
mana = textos = 0
COLA = re.compile(r'\|cff808080Nivel (\d) de 4: recarga (\d+) s, 50 de maná\. La recarga baja hasta 45 s con los '
                  r'niveles de la tienda del menú de escenarios\.\|r$')
for j, a in enumerate(NORM):
    k = j % 4
    i = A[a.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    for q, m in enumerate(mods):
        if k < 3 and m[0] == b'amcs':
            assert struct.unpack('<i', m[4])[0] == 10, a
            mods[q] = (m[0], m[1], m[2], m[3], struct.pack('<i', 7), m[5])
            mana += 1
        elif m[0] == b'aub1':
            s = m[4].decode('utf-8')
            if k < 3:
                assert s.count('Recarga 8 s, 10 de maná.') == 1, a
                s = s.replace('Recarga 8 s, 10 de maná.', 'Recarga 8 s, 7 de maná.')
            else:
                c = COLA.search(s)
                assert c, (a, s[-200:])
                s = s[:c.start()].replace('|cffffcc00Nivel 2:|r ', '|cffffcc00+|r ').replace(
                    '|cffffcc00Nivel 3:|r ', '|cffffcc00+|r ').replace('|cffffcc00Nivel 4:|r ', '|cffffcc00+|r ')
                assert 'Nivel ' not in s, a
                s = 'Sale siempre entera:|n' + s + ('|cff808080Nivel %s de 4: recarga %s s, 50 de maná. Los niveles de la '
                                                   'tienda sólo bajan la recarga, hasta 45 s.|r' % (c.group(1), c.group(2)))
            mods[q] = (m[0], m[1], m[2], m[3], s.encode('utf-8'), m[5])
            textos += 1
    atab[1][i] = (base, rid, mods)
assert mana == 27 and textos == 27 + 36, (mana, textos)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('élites', n, '; maná Q W E', mana, '; textos', textos)
