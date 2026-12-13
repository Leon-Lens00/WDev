#!/usr/bin/env python3
"""Gira un modelo entero para la cámara horizontal de la selección (Dev Mission v33y, 07/12/2026).

La nebulosa del título y la tienda (NebulaV8/Nebula_PlusZ.mdx) está tumbada para la cámara cenital: plano X (derecha)
× Y (arriba), mirando a +Z. La cámara de la selección mira a +Y con +Z arriba, así que el modelo se gira +90° sobre X
(X→X, Y→Z, Z→−Y). Como mdx_rotar.py: un ayudante nuevo con una clave KGRT fija en una secuencia global nueva, padre
de todos los nodos raíz. Si no hay HELP (la nebulosa sólo tiene huesos) se crea el bloque detrás de BONE. Las
extensiones del modelo y de cada secuencia pasan a la caja girada (radio igual). Geometría, materiales y secuencias
no cambian. La unidad va con orientación 0.
Uso: mdx_rotar_eje.py IN_MDX OUT_MDX
"""
from pathlib import Path
import json, struct, sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mdx_cizalla as mc

R = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])      # mundo = R · modelo


def girar_ext(d, o):
    """Extensión MDX (radio, mín xyz, máx xyz) en d[o:o+28]: caja girada por R."""
    r, *e = struct.unpack_from('<7f', d, o)
    mn, mx = np.array(e[:3]), np.array(e[3:])
    esq = np.array([[(mn, mx)[i >> k & 1][k] for k in range(3)] for i in range(8)]) @ R.T
    struct.pack_into('<7f', d, o, r, *esq.min(0), *esq.max(0))


if __name__ == '__main__':
    src = Path(sys.argv[1]).read_bytes()
    assert abs(np.linalg.det(R) - 1) < 1e-9
    q = mc.quat(R)
    assert np.allclose(mc.rotmat(q), R, atol=1e-6)
    cs = mc.chunks(src)
    tags = [t for t, _ in cs]
    if b'HELP' not in tags:
        assert b'BONE' in tags and not any(t in tags for t in mc.NODES if t not in (b'BONE',)), tags
        cs.insert(tags.index(b'BONE') + 1, [b'HELP', bytearray()])
        tags = [t for t, _ in cs]
    pivots = next(d for t, d in cs if t == b'PIVT')
    heads = [(t, d, o) for t, d in cs if t in mc.NODES for o in mc.node_offsets(t, d)]
    ids = [struct.unpack_from('<I', d, o + 84)[0] for _, d, o in heads]
    assert ids == list(range(len(ids))) and len(pivots) == 12 * len(ids)
    h = sum(1 for t, _, _ in heads if t in (b'BONE', b'HELP'))
    shift = lambda i: i + 1 if i != mc.NONE and i >= h else i
    roots = 0
    for t, d, o in heads:
        oid, par = struct.unpack_from('<II', d, o + 84)
        roots += par == mc.NONE
        struct.pack_into('<II', d, o + 84, shift(oid), h if par == mc.NONE else shift(par))
    pivots[12 * h:12 * h] = struct.pack('<3f', 0, 0, 0)
    if b'GLBS' not in tags:
        cs.insert(tags.index(b'SEQS') + 1, [b'GLBS', bytearray()])
    glbs = next(d for t, d in cs if t == b'GLBS')
    gs = len(glbs) // 4
    glbs += struct.pack('<I', 1000)
    next(d for t, d in cs if t == b'HELP').extend(mc.helper('Rotar', h, mc.NONE, (b'KGRT', q), gs))
    modl = next(d for t, d in cs if t == b'MODL')
    girar_ext(modl, 80 + 260)
    seqs = next(d for t, d in cs if t == b'SEQS')
    for k in range(len(seqs) // 132):
        girar_ext(seqs, 132 * k + 104)
    out = b'MDLX' + b''.join(t + struct.pack('<I', len(d)) + bytes(d) for t, d in cs)
    Path(sys.argv[2]).write_bytes(out)
    print(json.dumps({'out': sys.argv[2], 'quat': [round(x, 6) for x in q], 'roots': roots, 'helper': h, 'global_seq': gs}))
