#!/usr/bin/env python3
"""v32u (06/12/2026): w3b y w3d del guardado de Leon (Viaje-Puntos-v32u-b) con sus textos TRIGSTR_n cambiados por el
texto del wts de ese mapa, para usarlos con el wts de v32t (el editor pasa todos los nombres al wts al guardar).
Todo lo demás se copia byte a byte. Uso: objetos_textos_v32u.py DIR_B SALIDA_DIR
"""
import re
import struct
import sys
from pathlib import Path

B, S = Path(sys.argv[1]), Path(sys.argv[2])
wts = (B / 'war3map.wts').read_bytes().decode('utf-8-sig')
cad = {int(m.group(1)): m.group(2) for m in re.finditer(r'STRING (\d+)\s*(?://[^\n]*\n\s*)?\{\r?\n(.*?)\r?\n\}', wts, re.S)}


def rehacer(b, opt):
    out = bytearray(b[:4])
    i = 4
    cambios = 0
    for _ in range(2):
        n = struct.unpack_from('<I', b, i)[0]
        out += b[i:i + 4]
        i += 4
        for _ in range(n):
            out += b[i:i + 8]
            i += 8
            m = struct.unpack_from('<I', b, i)[0]
            out += b[i:i + 4]
            i += 4
            for _ in range(m):
                ty = struct.unpack_from('<I', b, i + 4)[0]
                h = 8 + (8 if opt else 0)
                out += b[i:i + h]
                i += h
                if ty == 3:
                    e = b.index(b'\0', i)
                    v = b[i:e]
                    if v.startswith(b'TRIGSTR_'):
                        v = cad[int(v[8:])].encode('utf-8')
                        cambios += 1
                    out += v + b'\0'
                    i = e + 1
                else:
                    out += b[i:i + 4]
                    i += 4
                out += b[i:i + 4]
                i += 4
    assert i == len(b), (i, len(b))
    return bytes(out), cambios


S.mkdir(parents=True, exist_ok=True)
for nombre, opt in (('war3map.w3b', False), ('war3map.w3d', True)):
    nuevo, k = rehacer((B / nombre).read_bytes(), opt)
    assert b'TRIGSTR_' not in nuevo
    (S / nombre).write_bytes(nuevo)
    print(nombre, 'textos resueltos', k)
