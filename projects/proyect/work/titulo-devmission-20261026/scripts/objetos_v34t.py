#!/usr/bin/env python3
"""v34t (09/12/2026), sobre el w3a de v34s: técnicas normales a 10 de maná; descripciones por nivel de los 8
personajes que no son el Tauren (textos_v34t.py); cargadas ×5 del daño de la normal (R incluida) con su añadido.
Uso: objetos_v34t.py IN_W3A OUT_W3A
"""
from pathlib import Path
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a  # noqa: E402
from textos_v34t import TX  # noqa: E402

a_in, a_out = sys.argv[1:3]
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
NORM = ['ATb1', 'ATb2', 'ATb3', 'ATb4', 'ACb1', 'ACb5', 'ACb3', 'ACb4', 'AIq1', 'AIq2', 'AIq5', 'AIq4',
        'AFq1', 'AFq2', 'AFq3', 'AFq4', 'AVq1', 'AVq2', 'AVq3', 'AVq4', 'ASq1', 'ASq2', 'ASq3', 'ASq4',
        'ALq1', 'ALq2', 'ALq3', 'ALq4', 'AYq1', 'AYq2', 'AYq3', 'AYq4', 'AKq1', 'AKq2', 'AKq3', 'AKq4']
CARG = ['TC' + 'abcdefghi'[i // 4] + str(i % 4) for i in range(36)]
A = {r[1]: i for i, r in enumerate(atab[1])}
K = lambda t: f'|cffffcc00{t}|r'
SUFN = '|n|n|cff808080Recarga 8 s, 5 de maná. Con la carga llena (T), pasa a su versión cargada.|r'
SUFN2 = '|n|n|cff808080Recarga 8 s, 10 de maná. Con la carga llena (T), pasa a su versión cargada.|r'
GEN = 'Sale con todas sus mejoras y ×2,5 de daño.|n|n'
GENR = ('La definitiva clásica con todas sus mejoras y clones que lanzan tu Q, W y E. Sin cargar hace el 40 % del '
        'daño.|n|n')
R40 = ' Sin cargar hace el 40 % del daño.'


def campo(mods, mid):
    i = [k for k, m in enumerate(mods) if m[0] == mid]
    assert len(i) == 1, (mid, i)
    return i[0]


def pon(mods, mid, v):
    i = campo(mods, mid)
    m = mods[i]
    if m[1] == 3:
        v = v.encode('utf-8')
    elif m[1] == 0:
        v = struct.pack('<i', v)
    else:
        v = struct.pack('<f', v)
    mods[i] = (m[0], m[1], m[2], m[3], v, m[5])


def texto(mods, mid):
    return mods[campo(mods, mid)][4].decode('utf-8')


cap = lambda s: s[0].upper() + s[1:]
for n, (a, c) in enumerate(zip(NORM, CARG)):
    k = n % 4
    i = A[a.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    ub = texto(mods, b'aub1')
    assert ub.endswith(SUFN), a
    cuerpo = ub[:-len(SUFN)]
    if a in TX:
        t = TX[a]
        if k == 3:
            assert cuerpo.endswith(R40), a
        niveles = (('|n' + 'Con ella aprendida, activa la pasiva ' + K(t['pas']) + '.') if t['pas'] else '') + \
            ''.join(f'|n{K(f"Nivel {j}:")} {cap(t[f"l{j}"])}.' for j in (2, 3, 4))
        cuerpo = cuerpo + niveles
    pon(mods, b'aub1', cuerpo + SUFN2)
    pon(mods, b'amcs', 10)
    atab[1][i] = (base, rid, mods)
    # Cargada.
    i = A[c.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    ub = texto(mods, b'aub1')
    if a in TX:
        cg = TX[a]['cg']
        if k == 3:
            assert ub.startswith(GENR), a
            ub = ('Todas sus mejoras, ×5 del daño de la normal, clones que lanzan tu Q, W y E y además ' + cg
                  + '.|n|n') + ub[len(GENR):]
        else:
            assert ub.startswith(GEN), a
            ub = 'Sale con todas sus mejoras, ×5 de daño y además ' + cg + '.|n|n' + ub[len(GEN):]
    else:
        ub = '×5 del daño de la normal. ' + ub
    pon(mods, b'aub1', ub)
    atab[1][i] = (base, rid, mods)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('normales', len(NORM), 'cargadas', len(CARG))
