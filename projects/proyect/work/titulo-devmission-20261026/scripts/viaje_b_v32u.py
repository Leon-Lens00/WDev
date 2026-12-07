"""v32u (06/12/2026): segunda pasada sobre Viaje-Puntos-v32u guardado por Leon (18:00, puntos de los escenarios nuevos
y zonas del terreno hechas accesibles). Leon: "aplicale sus mismos arboles que tenia el mapa original" (Altar) y la
Torre AAA, cuya zona jugable dibuja su script, la ponemos nosotros.

- Altar: los 124 árboles B000-B005 de Altar Rush v4 se pegaron en v32s como ATtr. Vuelven a sus modelos NewOak/NewBirch
  con tipos propios Ba00-Ba05 (base WTtw, una variación, como el original), se importan los 6 mdx (war3mapImported\\) y
  sus 2 texturas (raíz, como los pide el modelo). Se reconocen por posición: original + traslación más repetida.
- Torre AAA: en cada uno de sus 5 terrenos, sobre la mayor zona transitable conexa, 30 nPto, 3 nPtA (+hpea encima) y
  10 nPtB, elegidos por el más lejano de los ya puestos (determinista). Leon los puede mover en el editor.
- Informe de los puntos de Leon: cuántos hay por zona y cuáles caen en casilla sin paso o fuera de la zona principal.
Uso: viaje_b_v32u.py DIR_LEON DIR_ALTAR_ORIGINAL DIR_ZANDALARI_PUNTOS SALIDA
"""
import json
import struct
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from puntos_editor_v13b import registros  # noqa: E402

L, A, Z, OUT = (Path(a) for a in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
OX, OY = -27648., -31744.
ARBOLES = {'B000': 'Ba00', 'B001': 'Ba01', 'B002': 'Ba02', 'B003': 'Ba03', 'B004': 'Ba04', 'B005': 'Ba05'}
NOMBRE = {'NewBirch0': b'Abedul de Altar 1', 'NewBirch1': b'Abedul de Altar 2', 'NewBirch2': b'Abedul de Altar 3',
          'NewOak0': b'Roble de Altar 1', 'NewOak1': b'Roble de Altar 2', 'NewOak2': b'Roble de Altar 3'}
ZONAS = {
    'ESD': (85, 351, 248, 447), 'Pandaren 1 Panda Wars': (64, 123, 127, 186),
    'Pandaren 2 Sanctuary': (155, 100, 296, 215), 'Overcraft': (255, 362, 338, 445), 'Altar': (302, 97, 376, 169),
    'Costa': (340, 0, 448, 165),
    'Torre Pueblo': (2, 2, 57, 57), 'Torre Bosque': (62, 2, 118, 57), 'Torre Hielo': (2, 64, 58, 119),
    'Torre Laberinto': (64, 64, 119, 118), 'Torre Santuario': (2, 123, 57, 178),
}
TORRE = [k for k in ZONAS if k.startswith('Torre')]
N_OLA, N_TIENDA, N_MUN = 30, 3, 10


def lee_obj(b):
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


def anade_obj(wb, nuevas):
    t = lee_obj(wb)
    p1 = 8 + sum(len(entrada(*e)) for e in t[0])
    assert wb[8:p1] == b''.join(entrada(*e) for e in t[0])
    return wb[:p1] + struct.pack('<I', len(t[1]) + len(nuevas)) + wb[p1 + 4:] + b''.join(entrada(*e) for e in nuevas)


def doo_leer(d):
    n = struct.unpack_from('<I', d, 12)[0]
    p, rows = 16, []
    for _ in range(n):
        q = p + 46
        for _ in range(struct.unpack_from('<I', d, p + 42)[0]):
            q += 4 + 8 * struct.unpack_from('<I', d, q)[0]
        q += 4
        rows.append((p, q))
        p = q
    return rows, p


# ---------- Altar: tipos, decorado e importados ----------
ta = lee_obj((A / 'war3map.w3b').read_bytes())
propios = {e[1] for e in lee_obj((L / 'war3map.w3b').read_bytes())[1]}
nuevos, modelos = [], {}
for base, new, mods in ta[1]:
    k = new.decode()
    if k not in ARBOLES:
        continue
    assert ARBOLES[k].encode() not in propios and base == b'WTtw'
    fil = dict((f, v) for f, _, v in mods)[b'bfil'].decode()
    m = fil.split('\\')[-1].rsplit('.', 1)[0]
    modelos[k] = m
    nuevos.append((base, ARBOLES[k].encode(),
                   [(f, ty, NOMBRE[m] if f == b'bnam' else v) for f, ty, v in mods]))
assert len(nuevos) == 6
(OUT / 'war3map.w3b').write_bytes(anade_obj((L / 'war3map.w3b').read_bytes(), nuevos))

do, _ = doo_leer((A / 'war3map.doo').read_bytes())
dor = (A / 'war3map.doo').read_bytes()
orig = [(dor[a:a + 4].decode(), *struct.unpack_from('<ff', dor, a + 8)) for a, _ in do
        if dor[a:a + 4].decode() in ARBOLES]
dl = bytearray((L / 'war3map.doo').read_bytes())
fl, fin = doo_leer(dl)
attr = {}
for a, _ in fl:
    if dl[a:a + 4] == b'ATtr':
        attr[(round(struct.unpack_from('<f', dl, a + 8)[0]), round(struct.unpack_from('<f', dl, a + 12)[0]))] = a
cnt = Counter((x0 - round(x), y0 - round(y)) for _, x, y in orig for (x0, y0) in attr)
(dx, dy), votos = cnt.most_common(1)[0]
cambiados = 0
for k, x, y in orig:
    a = attr.get((round(x) + dx, round(y) + dy))
    if a is not None:
        dl[a:a + 4] = ARBOLES[k].encode()
        struct.pack_into('<I', dl, a + 4, 0)
        cambiados += 1
(OUT / 'war3map.doo').write_bytes(bytes(dl))

imp = bytearray((L / 'war3map.imp').read_bytes())
n_imp = struct.unpack_from('<I', imp, 4)[0]
rutas = [f'war3mapImported\\{m}.mdx' for m in sorted(set(modelos.values()))] + ['NewOak.blp', 'NewBirch.blp']
ya = set()
o = 8
for _ in range(n_imp):
    e = imp.index(b'\0', o + 1)
    ya.add(bytes(imp[o + 1:e]).lower())
    o = e + 1
añadir = [r for r in rutas if r.lower().encode() not in ya]
struct.pack_into('<I', imp, 4, n_imp + len(añadir))
imp += b''.join(b'\x0d' + r.encode() + b'\0' for r in añadir)
(OUT / 'war3map.imp').write_bytes(bytes(imp))
(OUT / 'importar.txt').write_text(''.join(f'{r}\t{A / r.replace(chr(92), "/")}\n' for r in rutas))

# ---------- paso ----------
pw = (L / 'war3map.wpm').read_bytes()
PW_, PH = struct.unpack_from('<II', pw, 8)
P = np.frombuffer(pw, np.uint8, PW_ * PH, 16).reshape(PH, PW_)
celda = (P & 2) == 0                                   # celda de 32 con paso
anda = celda.reshape(PH // 4, 4, PW_ // 4, 4).all(axis=(1, 3))


def componente(x0, y0, x1, y1):
    """mayor zona conexa de casillas con paso dentro del recuadro."""
    sub = anda[y0:y1 + 1, x0:x1 + 1]
    lab = np.zeros(sub.shape, np.int32)
    tam, k = {}, 0
    for y, x in zip(*np.nonzero(sub)):
        if lab[y, x]:
            continue
        k += 1
        lab[y, x] = k
        q, n = deque([(y, x)]), 0
        while q:
            cy, cx = q.popleft()
            n += 1
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < sub.shape[0] and 0 <= nx < sub.shape[1] and sub[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = k
                    q.append((ny, nx))
        tam[k] = n
    g = max(tam, key=tam.get)
    return lab == g


def holgura(m, r):
    """casillas de m con todo el cuadrado de radio r también en m."""
    h = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            s = np.zeros_like(m)
            ys = slice(max(0, dy), m.shape[0] + min(0, dy))
            yd = slice(max(0, -dy), m.shape[0] + min(0, -dy))
            xs = slice(max(0, dx), m.shape[1] + min(0, dx))
            xd = slice(max(0, -dx), m.shape[1] + min(0, -dx))
            s[yd, xd] = m[ys, xs]
            h &= s
    return h


def lejanos(cands, n, sep, previos=(), inicio=None):
    cands = [tuple(c) for c in cands]
    elegidos = []
    usados = list(previos)
    if not usados and inicio is not None:
        c0 = min(cands, key=lambda c: (c[0] - inicio[0]) ** 2 + (c[1] - inicio[1]) ** 2)
        elegidos.append(c0)
        usados.append(c0)
    while len(elegidos) < n:
        best = max(cands, key=lambda c: (min((c[0] - u[0]) ** 2 + (c[1] - u[1]) ** 2 for u in usados), c))
        if min((best[0] - u[0]) ** 2 + (best[1] - u[1]) ** 2 for u in usados) < sep * sep:
            break
        elegidos.append(best)
        usados.append(best)
    return elegidos


# ---------- unidades ----------
u = (Z / 'war3mapUnits.doo').read_bytes()
modelo = {}
for a, c in registros(u):
    modelo.setdefault(u[a:a + 4], u[a:c])
ul = (L / 'war3mapUnits.doo').read_bytes()
n0 = struct.unpack_from('<I', ul, 12)[0]

# marcadores ya puestos: buscar por firma de tipo + posición plausible (registros() no lee este guardado)
import re  # noqa: E402
marcas = []
for m in re.finditer(rb'nPto|nPtA|nPtB|hpea', ul):
    o = m.start()
    x, y = struct.unpack_from('<ff', ul, o + 8)
    if abs(x) < 40000 and abs(y) < 40000 and ul[o + 4:o + 8] in (b'\0\0\0\0', b'\1\0\0\0', b'\2\0\0\0'):
        marcas.append((ul[o:o + 4].decode(), x, y))
assert len(marcas) + 8 == n0, (len(marcas), n0)


def zona_de(x, y):
    tx, ty = (x - OX) / 128, (y - OY) / 128
    for k, (x0, y0, x1, y1) in ZONAS.items():
        if x0 <= tx <= x1 + 1 and y0 <= ty <= y1 + 1:
            return k
    return None


def registros_sueltos(b):
    """(inicio, fin) de cada unidad: los inicios son los marcadores hallados por firma más las 8 sloc; cada una
    termina donde empieza la siguiente."""
    ini = sorted(m.start() for m in re.finditer(rb'nPto|nPtA|nPtB|hpea|sloc', b)
                 if b[m.start() + 4:m.start() + 8] in (b'\0\0\0\0', b'\1\0\0\0', b'\2\0\0\0')
                 and abs(struct.unpack_from('<f', b, m.start() + 8)[0]) < 40000)
    assert ini[0] == 16 and len(ini) == struct.unpack_from('<I', b, 12)[0]
    return list(zip(ini, ini[1:] + [len(b)]))


informe = {}
comps = {k: componente(*v) for k, v in ZONAS.items()}
for t, x, y in marcas:
    k = zona_de(x, y) or 'fuera'
    r = informe.setdefault(k, {'nPto': 0, 'nPtA': 0, 'nPtB': 0, 'hpea': 0, 'sin_paso': [], 'encerrado': []})
    r[t] += 1
    if t == 'hpea':
        continue
    cx, cy = int((x - OX) // 32), int((y - OY) // 32)
    if not celda[cy, cx]:
        r['sin_paso'].append([t, round(x), round(y)])
    elif k in comps:
        x0, y0 = ZONAS[k][:2]
        tx, ty = int((x - OX) // 128) - x0, int((y - OY) // 128) - y0
        c = comps[k]
        if not (0 <= ty < c.shape[0] and 0 <= tx < c.shape[1]) or not c[max(0, ty - 1):ty + 2, max(0, tx - 1):tx + 2].any():
            r['encerrado'].append([t, round(x), round(y)])

extra, ident, torre = [], 910000, {}


def pon(tipo, tx, ty, ang=4.712389):
    global ident
    r = bytearray(modelo[tipo])
    struct.pack_into('<fff', r, 8, OX + 128 * tx + 64, OY + 128 * ty + 64, 0.)
    struct.pack_into('<f', r, 20, ang)
    struct.pack_into('<I', r, len(r) - 4, ident)
    ident += 1
    extra.append(bytes(r))


def libre_torre(k, c):
    """quita lo que ocupará el decorado de AAA (docs/planes/aaa-generador-v32u.md, semilado 27,5 casillas): sala del
    centro, borde, y en cada escenario sus muros, salas, granjas, pozos y anillos de árboles (con una casilla de margen).
    Hielo y Laberinto: sólo centro y borde."""
    hy, hx = c.shape
    yy, xx = np.mgrid[0:hy, 0:hx]
    dx, dy = (xx - (hx - 1) / 2) / 27.5, (yy - (hy - 1) / 2) / 27.5
    re_, rc = np.hypot(dx, dy), np.maximum(abs(dx), abs(dy))
    m = c & (re_ >= 0.30) & (rc <= 0.88)
    ang = np.degrees(np.arctan2(dy, dx)) % 360

    def lejos(dist, a, rad):
        px, py = dist * np.cos(np.radians(a)), dist * np.sin(np.radians(a))
        return np.hypot(dx - px, dy - py) > rad
    if k == 'Torre Pueblo':
        m &= abs(rc - 0.65) > 0.06
        for a in (45, 135, 225, 315):
            m &= lejos(0.50, a, 0.10) & lejos(0.85, a, 0.10)
    elif k == 'Torre Bosque':
        for r in (0.50, 0.60, 0.70, 0.78):
            m &= abs(re_ - r) > 0.03
        for a in (3, 93, 183, 273):
            m &= lejos(0.75, a, 0.08)
    elif k == 'Torre Santuario':
        for a in (45, 135, 225, 315):
            m &= lejos(0.80, a, 0.30)
        for a in (0, 90, 180, 270):
            m &= lejos(0.65, a, 0.20) & lejos(0.40, a, 0.08)
    return m


# los marcadores de inicio que dejó hacer_puntos_v32u en la Torre (ids 900000..) se quitan
quitar = set()
for m in re.finditer(rb'nPto|nPtA|nPtB|hpea', ul):
    o = m.start()
    x, y = struct.unpack_from('<ff', ul, o + 8)
    if abs(x) < 40000 and abs(y) < 40000 and (zona_de(x, y) or '').startswith('Torre'):
        quitar.add(o)
ul2 = bytearray(ul[:16])
n_q = 0
for a, c in registros_sueltos(ul):
    if a in quitar:
        assert struct.unpack_from('<I', ul, c - 4)[0] >= 900000
        n_q += 1
        continue
    ul2 += ul[a:c]
struct.pack_into('<I', ul2, 12, n0 - n_q)
ul, n0 = bytes(ul2), n0 - n_q

for k in TORRE:
    x0, y0, x1, y1 = ZONAS[k]
    c = libre_torre(k, comps[k])
    ys, xs = np.nonzero(c)
    cen = (float(xs.mean()), float(ys.mean()))
    h2 = list(zip(*np.nonzero(holgura(c, 2))[::-1]))
    h1 = list(zip(*np.nonzero(holgura(c, 1))[::-1]))
    tienda = lejanos(h2, N_TIENDA, 12, inicio=cen)
    ola = lejanos(h1, N_OLA, 5, previos=tienda)
    mun = lejanos(h1, N_MUN, 6, previos=tienda)
    for tx, ty in tienda:
        ang = float(np.arctan2(cen[1] - ty, cen[0] - tx))
        pon(b'nPtA', x0 + tx, y0 + ty, ang)
        pon(b'hpea', x0 + tx, y0 + ty, ang)
    for tx, ty in ola:
        pon(b'nPto', x0 + tx, y0 + ty)
    for tx, ty in mun:
        pon(b'nPtB', x0 + tx, y0 + ty)
    torre[k] = {'casillas_con_paso': int(c.sum()), 'tienda': len(tienda), 'oleada': len(ola), 'municion': len(mun)}
    informe.setdefault(k, {})['puestos_por_script'] = torre[k]
print('quitados de la Torre', n_q)

(OUT / 'war3mapUnits.doo').write_bytes(ul[:12] + struct.pack('<I', n0 + len(extra)) + ul[16:] + b''.join(extra))
(OUT / 'informe.json').write_text(json.dumps(
    {'altar': {'arboles': len(orig), 'cambiados': cambiados, 'traslacion': [dx, dy], 'votos': votos,
               'importar': rutas}, 'puntos': informe}, ensure_ascii=False, indent=1))
print('Altar: árboles', cambiados, 'de', len(orig), 'traslación', dx, dy)
for k, r in informe.items():
    print(f'{k:22s}', {a: (len(b) if isinstance(b, list) else b) for a, b in r.items()})
