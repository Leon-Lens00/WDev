#!/usr/bin/env python3
"""v24k (25/11/2026): más alcance para los enemigos a distancia, sobre todo el jefe (Leon: "hace falta tambien
aumentar el rango a las unidad que atacan a distancia, sobretodo el jefe").

Un tipo es "a distancia" si su común ('zc' r k) alcanza 200 o más. Alcance nuevo = actual + alcance del común × 0,2
(común), × 0,3 (élite 'ze') o × 0,5 (jefe 'zj'), sin pasar de 1600 ni bajar del actual; adquisición al menos
alcance + 200. Lo demás del w3u queda igual.
Uso: objetos_v24k.py DIR_SLK IN_W3U OUT_W3U
"""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w3b_titulo import parse, encode
from slk_v23c import leer_slk

SLK, W_IN, W_OUT = (Path(a) for a in sys.argv[1:4])
wp = leer_slk(SLK / 'UnitWeapons.slk')
EXTRA = {b'zc': 0.2, b'ze': 0.3, b'zj': 0.5}
TOPE = 1600

version, tablas = parse(W_IN.read_bytes())
obj = {new: (base, mods) for tabla in tablas for base, new, mods in tabla}


def valor(base, mods, campo, fmt, slk):
    for m in mods:
        if m[0] == campo:
            return struct.unpack('<' + fmt, m[2])[0]
    return type(0 if fmt == 'i' else 0.)(float(wp[base.decode()][slk]))


cambios = []
for tabla in tablas:
    for n, (base, new, mods) in enumerate(tabla):
        if new[:2] not in EXTRA or not new[2:].isalnum():
            continue
        com = b'zc' + new[2:]
        if com not in obj:
            continue
        rc = valor(*obj[com], b'ua1r', 'i', 'rangeN1')
        if rc < 200:
            continue
        r = valor(base, mods, b'ua1r', 'i', 'rangeN1')
        a = valor(base, mods, b'uacq', 'f', 'acquire')
        r2 = max(r, min(TOPE, r + round(rc * EXTRA[new[:2]])))
        a2 = max(a, float(r2 + 200))
        nuevos, vistos = [], set()
        for m in mods:
            if m[0] == b'ua1r':
                m = (m[0], m[1], struct.pack('<i', r2), m[3])
            elif m[0] == b'uacq':
                m = (m[0], m[1], struct.pack('<f', a2), m[3])
            vistos.add(m[0])
            nuevos.append(m)
        fin = mods[0][3] if mods else b'\0\0\0\0'
        if b'ua1r' not in vistos:
            nuevos.append((b'ua1r', 0, struct.pack('<i', r2), fin))
        if b'uacq' not in vistos:
            nuevos.append((b'uacq', 2, struct.pack('<f', a2), fin))
        tabla[n] = (base, new, nuevos)
        cambios.append((new.decode(), base.decode(), r, r2, a, a2))

W_OUT.write_bytes(encode(version, tablas))
print(f'v24k: alcance de {len(cambios)} enemigos a distancia (id, base, alcance, adquisición)')
for c in sorted(cambios, key=lambda c: (c[0][2:], c[0])):
    print(f'  {c[0]} {c[1]} {c[2]:4d} -> {c[3]:4d}  {c[4]:6.0f} -> {c[5]:6.0f}')
