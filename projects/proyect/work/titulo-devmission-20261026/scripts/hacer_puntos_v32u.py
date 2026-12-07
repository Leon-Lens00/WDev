"""v32u (06/12/2026): mapa de puntos para los escenarios nuevos, sobre el terreno definitivo de Leon (guardado de
ajustar8, 16:55). Leon coloca en cada zona los marcadores 'nPto' (oleada, máx. 100), 'nPtA' (tienda, con un 'hpea'
encima mirando a donde mira la tienda) y 'nPtB' (munición), como en Zandalari-Puntos.

Se parte del guardado de Leon sin tocar terreno ni decorado. Cambian:
- war3map.w3u: se añaden los tipos nPtA y nPtB de Zandalari-Puntos (nPto ya está), con nombre literal;
- war3mapUnits.doo: sus unidades + un juego de marcadores para copiar en cada zona, en la casilla transitable más
  cercana al centro.
Los escenarios viejos (Swamped … Yetix) no necesitan marcadores nuevos: sus puntos se trasladan al construir v32u
con los desplazamientos medidos en ajustar (rehacer_ajuste_v32u.py, OFF).
Uso: hacer_puntos_v32u.py DIR_LEON DIR_ZANDALARI_PUNTOS SALIDA   (DIR_* = miembros extraídos)
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puntos_editor_v13b import registros  # noqa: E402

L, Z, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)
# zonas en casillas (x0, y0, x1, y1) del terreno de Leon
ZONAS = {
    'ESD': (85, 351, 248, 447),
    'Pandaren 1 Panda Wars': (64, 123, 127, 186),
    'Pandaren 2 Sanctuary': (155, 100, 296, 215),
    'Overcraft': (255, 362, 338, 445),
    'Altar': (302, 97, 376, 169),
    'Torre Pueblo': (2, 2, 57, 57),
    'Torre Bosque': (62, 2, 118, 57),
    'Torre Hielo': (2, 64, 58, 119),
    'Torre Laberinto': (64, 64, 119, 118),
    'Torre Santuario': (2, 123, 57, 178),
}
NOMBRES = {'nPtA': b'Punto de tienda (nPtA)', 'nPtB': b'Punto de municion (nPtB)'}


def lee_obj(b):
    """w3u v2 sin niveles: [(base, nuevo, [(campo, tipo, valor)])] x 2 tablas."""
    assert struct.unpack_from('<I', b, 0)[0] == 2
    o, tablas = 4, []
    for _ in range(2):
        n = struct.unpack_from('<I', b, o)[0]
        o += 4
        t = []
        for _ in range(n):
            base, new = b[o:o + 4], b[o + 4:o + 8]
            m = struct.unpack_from('<I', b, o + 8)[0]
            o += 12
            mods = []
            for _ in range(m):
                f, ty = b[o:o + 4], struct.unpack_from('<I', b, o + 4)[0]
                o += 8
                if ty == 3:
                    e = b.index(b'\0', o)
                    val = b[o:e]
                    o = e + 1
                else:
                    val = b[o:o + 4]
                    o += 4
                o += 4
                mods.append((f, ty, val))
            t.append((base, new, mods))
        tablas.append(t)
    assert o == len(b)
    return tablas


def entrada(base, new, mods):
    s = base + new + struct.pack('<I', len(mods))
    for f, ty, val in mods:
        s += f + struct.pack('<I', ty) + ((val + b'\0') if ty == 3 else val) + b'\0\0\0\0'
    return s


# w3u
wl = (L / 'war3map.w3u').read_bytes()
tl, tz = lee_obj(wl), lee_obj((Z / 'war3map.w3u').read_bytes())
propios = {t[1] for t in tl[1]}
assert b'nPto' in propios
nuevas = []
for base, new, mods in tz[1]:
    k = new.decode()
    if k in NOMBRES and new not in propios:
        nuevas.append(entrada(base, new, [(f, ty, NOMBRES[k] if f == b'unam' else v) for f, ty, v in mods]))
p1 = 8 + sum(len(entrada(*t)) for t in tl[0])
assert wl[8:p1] == b''.join(entrada(*t) for t in tl[0])
(OUT / 'war3map.w3u').write_bytes(wl[:p1] + struct.pack('<I', len(tl[1]) + len(nuevas)) + wl[p1 + 4:] + b''.join(nuevas))

# malla y paso
b = (L / 'war3map.w3e').read_bytes()
nt = struct.unpack_from('<I', b, 13)[0]
o = 17 + 4 * nt
o += 4 + 4 * struct.unpack_from('<I', b, o)[0]
w, h = struct.unpack_from('<II', b, o)
ox, oy = struct.unpack_from('<ff', b, o + 8)
pw = (L / 'war3map.wpm').read_bytes()
PW_, PH = struct.unpack_from('<II', pw, 8)
P = np.frombuffer(pw, np.uint8, PW_ * PH, 16).reshape(PH, PW_)
anda = ((P & 2) == 0).reshape(PH // 4, 4, PW_ // 4, 4).all(axis=(1, 3))   # casilla entera transitable


def libre(cx, cy, ancho=3):
    """casilla transitable más cercana al centro con 'ancho' casillas libres a la derecha (para 3 marcadores)."""
    best = None
    for y in range(cy - 40, cy + 41):
        for x in range(cx - 40, cx + 41):
            if 0 <= y < PH // 4 and 0 <= x + 2 * ancho < PW_ // 4 and anda[y, x:x + 2 * ancho + 1].all():
                d = (x - cx) ** 2 + (y - cy) ** 2
                if best is None or d < best[0]:
                    best = (d, x, y)
    assert best, 'sin casilla libre'
    return best[1], best[2]


# unidades
u = (Z / 'war3mapUnits.doo').read_bytes()
modelo = {}
for a, c in registros(u):
    modelo.setdefault(u[a:a + 4], u[a:c])
ul = (L / 'war3mapUnits.doo').read_bytes()
n0 = struct.unpack_from('<I', ul, 12)[0]
extra, ident, info = [], 900000, {}
for nombre, (x0, y0, x1, y1) in ZONAS.items():
    tx, ty = libre((x0 + x1) // 2, (y0 + y1) // 2)
    info[nombre] = {'casillas': [x0, y0, x1, y1], 'marcadores_en': [tx, ty]}
    for k, (tipo, dx, ang) in enumerate(((b'nPto', 0, 4.712389), (b'nPtA', 2, 4.712389), (b'hpea', 2, 4.712389),
                                         (b'nPtB', 4, 4.712389))):
        r = bytearray(modelo[tipo])
        struct.pack_into('<fff', r, 8, ox + 128 * (tx + dx) + 64, oy + 128 * ty + 64, 0.)
        struct.pack_into('<f', r, 20, ang)
        struct.pack_into('<I', r, len(r) - 4, ident)
        ident += 1
        extra.append(bytes(r))
(OUT / 'war3mapUnits.doo').write_bytes(ul[:12] + struct.pack('<I', n0 + len(extra)) + ul[16:] + b''.join(extra))
(OUT / 'zonas.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
print('tipos añadidos', len(nuevas), 'unidades', n0, '->', n0 + len(extra))
for k, v in info.items():
    print(f'{k:24s} casillas {v["casillas"]}  marcadores en {v["marcadores_en"]}')
