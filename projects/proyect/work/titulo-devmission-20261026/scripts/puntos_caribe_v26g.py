#!/usr/bin/env python3
"""v26g (27/11/2026): marcadores del mapa de puntos del Caribe (puntos/Caribe-Puntos.w3x).

Leon: "dame el mapa de puntos para ajustarl y agregar mas". Base: su último guardado de puntos (guardado-vp-1747), que
el editor abre y guarda bien; el mapa de juego v26f pesa 79 MB. Sus unidades se conservan, salvo las que caigan dentro de
la zona jugable del Caribe; se añaden las de puntos-v26f.json:
- 'nPto' (oleada), 'nPtA' (tienda) con un 'hpea' encima mirando a donde mira la tienda, 'nPtB' (munición);
- el inicio del jugador 1 ('sloc' 0) pasa al centro del Caribe: Esc_CX/CY y los 8 puestos salen de ahí.
Cada fila nueva es copia de una del mismo tipo del guardado (dueño, tamaño y datos propios iguales).
Uso: puntos_caribe_v26g.py crear UNITS_GUARDADO.doo PUNTOS_V26F.json SALIDA.doo
     puntos_caribe_v26g.py leer UNITS.doo [SALIDA.json]   (lee lo que Leon deje dentro del Caribe)
"""
import json
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puntos_editor_v13b import registros  # noqa: E402

CARIBE = (-13056., -29440., -2304., -10496.)    # zona jugable del Caribe en v26f (visión del escenario 6)
dentro = lambda x, y: CARIBE[0] <= x <= CARIBE[2] and CARIBE[1] <= y <= CARIBE[3]


def filas(u):
    return [u[a:b] for a, b in registros(u)]


def crear(guardado, puntos, salida):
    u = Path(guardado).read_bytes()
    d = json.loads(Path(puntos).read_text())
    rs = filas(u)
    modelo = {}
    for r in rs:
        modelo.setdefault(r[:4], r)
    assert all(t in modelo for t in (b'nPto', b'nPtA', b'nPtB', b'hpea', b'sloc'))
    quedan, fuera = [], 0
    for r in rs:
        x, y = struct.unpack_from('<ff', r, 8)
        if r[:4] != b'sloc' and dentro(x, y):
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

    # Inicio del jugador 1 al centro del Caribe (el del jugador 2 se queda donde está).
    for i, r in enumerate(quedan):
        if r[:4] == b'sloc' and struct.unpack_from('<I', r, 37)[0] == 0:
            r = bytearray(r)
            struct.pack_into('<ff', r, 8, *d['center'])
            quedan[i] = bytes(r)
    nuevas = [nueva(b'nPto', x, y, 4.712389) for x, y in d['wave']]
    for x, y, f in d['shop']:
        nuevas += [nueva(b'nPtA', x, y, 4.712389), nueva(b'hpea', x, y, math.radians(f))]
    nuevas += [nueva(b'nPtB', x, y, 4.712389) for x, y in d['ammo']]
    todo = quedan + nuevas
    Path(salida).write_bytes(u[:12] + struct.pack('<I', len(todo)) + b''.join(todo))
    print(f'quitadas {fuera} del Caribe, añadidas {len(nuevas)}: {len(d["wave"])} nPto, {len(d["shop"])} nPtA + hpea, '
          f'{len(d["ammo"])} nPtB; total {len(todo)}')


def leer(archivo):
    u = Path(archivo).read_bytes()
    out = {'center': None, 'wave': [], 'shop': [], 'hpea': [], 'ammo': []}
    for r in filas(u):
        x, y = struct.unpack_from('<ff', r, 8)
        ang = struct.unpack_from('<f', r, 20)[0]
        t = r[:4]
        if t == b'sloc' and struct.unpack_from('<I', r, 37)[0] == 0:
            out['center'] = [x, y]
        if not dentro(x, y):
            continue
        if t == b'nPto':
            out['wave'].append([x, y])
        elif t == b'nPtA':
            out['shop'].append([x, y])
        elif t == b'hpea':
            out['hpea'].append([x, y, round(math.degrees(ang) % 360, 1)])
        elif t == b'nPtB':
            out['ammo'].append([x, y])
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'crear':
        crear(*sys.argv[2:5])
    else:
        o = leer(sys.argv[2])
        print({k: (len(v) if isinstance(v, list) and k != 'center' else v) for k, v in o.items()})
        if len(sys.argv) > 3:
            Path(sys.argv[3]).write_text(json.dumps(o, indent=1))
