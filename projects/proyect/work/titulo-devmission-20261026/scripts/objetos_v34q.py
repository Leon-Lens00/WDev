#!/usr/bin/env python3
"""v34q (08/12/2026): botones de los poderes de los personajes 2-8 (copias de Canal 'Arp1'), sobre los de v34p.

Personaje c (2 Ivan … 8 Shinigami), poder k (0-11), posición q (Q W E R):
- 'RANa' + c × 65536 + k: F normal (punto, (2,0), 6 de maná, 0,6 s); 'RACa' + c × 65536 + k: F cargada (25, 1 s).
- 'QAa0' + c × 65536 + k × 256 + q: elegir el poder k en la posición q (fila de abajo).
Mismas órdenes que los del Tauren y Cairne (un controlador sólo tiene los de su personaje). Ninguna habilidad del
mapa empieza por Q o R; falla si alguno ya existe. Nombres, iconos y descripciones: scripts/poderes_v34q.py.
Uso: objetos_v34q.py IN_W3A OUT_W3A
"""
from pathlib import Path
import struct, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a
import poderes_v34q as P

a_in, a_out = sys.argv[1:3]
I = lambda v: struct.pack('<i', v)
S = lambda v: v.encode('utf-8')
F = lambda v: struct.pack('<f', v)
BTN = 'ReplaceableTextures\\CommandButtons\\'

aver, atab = parse_w3a(Path(a_in).read_bytes())
assert encode_w3a(aver, atab) == Path(a_in).read_bytes()
A = {r[1]: r for r in atab[1]}
assert b'PHNa' in A and b'Pta0' in A
assert not any(r[1][:1] in (b'Q', b'R') for r in atab[0] + atab[1])


def boton(nid, nombre, tecla, icono, tip, desc, x, y, orden, punto, mana=0, cd=0.):
    base, _, mods = A[b'Arp1']
    assert nid not in A, nid
    c = {b'anam': S(nombre), b'ahky': S(tecla), b'aart': S(BTN + icono + '.blp'), b'atp1': S(tip), b'aub1': S(desc),
         b'abpx': I(x), b'abpy': I(y), b'Ncl6': S(orden), b'Ncl2': I(2 if punto else 0),
         b'aran': F(90000. if punto else 0.), b'amcs': I(mana), b'acdn': F(cd)}
    assert {m[0] for m in mods} >= set(c), set(c) - {m[0] for m in mods}
    fila = (base, nid, [(mid, ty, lv, dp, c.get(mid, v), end) for mid, ty, lv, dp, v, end in mods])
    atab[1].append(fila)
    A[nid] = fila


K = lambda t: f'|cffffcc00{t}|r'
n = 0
for c, pj in enumerate(P.PJ, start=2):
    L = bytes([65 + c])
    for k, (nor, car) in enumerate(P.POD[pj]):
        ch = bytes([97 + k])
        nm, ic, d, _ = nor
        nc, icc, dc, _ = car
        boton(b'R' + L + b'N' + ch, f'{pj}: {nm}', 'F', ic, f'{nm} ({K("F")})', d + '|n|n|cff808080Maná 6, recarga '
              '0,6 s. Con la carga llena y la mejora de carga, F lanza la versión cargada.|r', 2, 0, 'bloodlust', True, 6, 0.6)
        boton(b'R' + L + b'C' + ch, f'{pj}: {nc}', 'F', icc, f'{nc} — cargado ({K("F")})', dc + '|n|n|cff808080Maná 25. '
              'Gasta la carga.|r', 2, 0, 'frostnova', True, 25, 1.)
        for q, (t, o) in enumerate(zip('QWER', ('rainoffire', 'earthquake', 'volcano', 'starfall'))):
            boton(b'Q' + L + ch + bytes([48 + q]), f'Elegir: {nm}', t, ic, f'Elegir {nm} ({K(t)})',
                  f'F lanzará |cffffcc00{nm}|r (cargado: {nc}).|n|n{d}', q, 2, o, False)
        n += 6
assert n == 504
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('v34q objetos:', len(atab[1]), 'habilidades propias')
