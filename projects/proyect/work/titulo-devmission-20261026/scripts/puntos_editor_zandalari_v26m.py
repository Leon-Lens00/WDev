#!/usr/bin/env python3
"""v26m (27/11/2026): marcadores del mapa de puntos de Zandalari (puntos/Zandalari-Puntos.w3x), como
puntos_caribe_v26g.py pero con dos zonas: selva (escenario 7) y templo (escenario 8).

Leon: "yo pondre los puntos". Base: su guardado de VP (guardado-vp-1747). Se quitan sus unidades dentro de las dos
zonas y se añaden las de puntos-v26m.json:
- 'nPto' (oleada), 'nPtA' (tienda) con un 'hpea' encima mirando a donde mira la tienda, 'nPtB' (munición);
- el inicio del jugador 1 ('sloc' 0) va al centro de la selva y el del jugador 2 ('sloc' 1) al del templo: Esc_CX/CY y
  los 8 puestos de cada escenario salen de ahí.
Uso: puntos_editor_zandalari_v26m.py crear UNITS_GUARDADO.doo PUNTOS_V26M.json SALIDA.doo
     puntos_editor_zandalari_v26m.py leer UNITS.doo [SALIDA.json]   (lo que Leon deje en cada zona, por escenario)
"""
import json
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puntos_editor_v13b import registros  # noqa: E402

# Zonas = visión de cada escenario en puntos-v26m.json (región jugable de zandalari_v26m.py redondeada a casillas).
ZONAS = {'7': (19072., -27520., 25216., -13056.), '8': (19968., 2688., 27520., 12160.)}
INICIO = {'7': 0, '8': 1}


def zona(x, y):
    for e, (x0, y0, x1, y1) in ZONAS.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return e
    return None


def filas(u):
    return [u[a:b] for a, b in registros(u)]


def crear(guardado, puntos, salida):
    u = Path(guardado).read_bytes()
    d = json.loads(Path(puntos).read_text())
    for e, z in ZONAS.items():
        assert [round(v) for v in d[e]['vis']] == [round(v) for v in z], (e, d[e]['vis'])
    rs = filas(u)
    modelo = {}
    for r in rs:
        modelo.setdefault(r[:4], r)
    assert all(t in modelo for t in (b'nPto', b'nPtA', b'nPtB', b'hpea', b'sloc'))
    quedan, fuera = [], 0
    for r in rs:
        if r[:4] != b'sloc' and zona(*struct.unpack_from('<ff', r, 8)):
            fuera += 1
            continue
        quedan.append(r)
    num = max(struct.unpack_from('<I', r, len(r) - 4)[0] for r in rs) + 1

    def nueva(tipo, x, y, ang):
        nonlocal num
        r = bytearray(modelo[tipo])
        struct.pack_into('<fff', r, 8, x, y, 0.)
        struct.pack_into('<f', r, 20, ang)
        struct.pack_into('<I', r, len(r) - 4, num)
        num += 1
        return bytes(r)

    hechos = set()
    for i, r in enumerate(quedan):
        if r[:4] == b'sloc':
            j = struct.unpack_from('<I', r, 37)[0]
            for e, k in INICIO.items():
                if j == k:
                    r = bytearray(r)
                    struct.pack_into('<ff', r, 8, *d[e]['center'])
                    quedan[i] = bytes(r)
                    hechos.add(e)
    assert hechos == set(ZONAS), hechos
    nuevas = []
    for e in ZONAS:
        nuevas += [nueva(b'nPto', x, y, 4.712389) for x, y in d[e]['wave']]
        for x, y, f in d[e]['shop']:
            nuevas += [nueva(b'nPtA', x, y, 4.712389), nueva(b'hpea', x, y, math.radians(f))]
        nuevas += [nueva(b'nPtB', x, y, 4.712389) for x, y in d[e]['ammo']]
    todo = quedan + nuevas
    Path(salida).write_bytes(u[:12] + struct.pack('<I', len(todo)) + b''.join(todo))
    print(f'quitadas {fuera} de las zonas, añadidas {len(nuevas)}; total {len(todo)}')


def leer(archivo):
    u = Path(archivo).read_bytes()
    out = {e: {'center': None, 'wave': [], 'shop': [], 'hpea': [], 'ammo': []} for e in ZONAS}
    for r in filas(u):
        x, y = struct.unpack_from('<ff', r, 8)
        ang = struct.unpack_from('<f', r, 20)[0]
        t = r[:4]
        if t == b'sloc':
            j = struct.unpack_from('<I', r, 37)[0]
            for e, k in INICIO.items():
                if j == k:
                    out[e]['center'] = [x, y]
        e = zona(x, y)
        if e is None:
            continue
        if t == b'nPto':
            out[e]['wave'].append([x, y])
        elif t == b'nPtA':
            out[e]['shop'].append([x, y])
        elif t == b'hpea':
            out[e]['hpea'].append([x, y, round(math.degrees(ang) % 360, 1)])
        elif t == b'nPtB':
            out[e]['ammo'].append([x, y])
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'crear':
        crear(*sys.argv[2:5])
    else:
        o = leer(sys.argv[2])
        for e, v in o.items():
            print(e, {k: (len(w) if k != 'center' else w) for k, w in v.items()})
        if len(sys.argv) > 3:
            Path(sys.argv[3]).write_text(json.dumps(o, indent=1))
