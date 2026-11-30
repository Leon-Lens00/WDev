#!/usr/bin/env python3
"""v25y (27/11/2026): revisa los puntos de oleada, tienda y munición de cada escenario (y tramo) con war3map.wpm.

Avisa de los que caen fuera de la zona principal (holgura 32) o con menos de 96 libres, y propone la casilla más
cercana de la zona principal con 128 de holgura. Origen fijo del w3e actual (-15360, -31744).
Uso: revisar_puntos_v25y.py WPM WAR3MAP_J
"""
from pathlib import Path
b = Path(sys.argv[1]).read_bytes(); W, H = struct.unpack_from('<ii', b, 8); g = b[16:]
OX, OY = -15360., -31744.
L = Path(sys.argv[2]).read_text('latin-1').split('\n')
def cuerpo(nombre):
    i = next(k for k, l in enumerate(L) if re.match(r'\s*function %s takes' % nombre, l))
    j = next(k for k in range(i, len(L)) if L[k].strip() == 'endfunction')
    return i, j
def bloques(nombre):
    i, j = cuerpo(nombre); out = {}; t = None
    for k in range(i, j):
        m = re.match(r'\s*(?:else)?if Tramo == (\d)', L[k])
        if m: t = int(m.group(1))
        m = re.match(r'\s*set (DevWave_Marca|DevTienda_|Recarga_)([XY])\[(\d+)\] ?= ?(-?[\d.]+)', L[k])
        if m:
            key = (t, m.group(1), int(m.group(3)))
            out.setdefault(key, {})[m.group(2)] = (float(m.group(4)), k)
    return out
paso = lambda x, y: 0 <= x < W and 0 <= y < H and not g[y*W+x] & 2
def libre(cx, cy, k):
    return all(paso(cx+dx, cy+dy) for dy in range(-k, k+1) for dx in range(-k, k+1) if dx*dx+dy*dy <= k*k)
for esc in range(4):
    pts = {}
    pts.update(bloques('DevWave_Marcadores%d' % esc)); pts.update(bloques('DevTienda_Datos%d' % esc))
    grupos = {}
    for (t, kind, i), v in pts.items():
        grupos.setdefault(t, []).append((kind, i, v['X'][0], v['Y'][0], v['X'][1], v['Y'][1]))
    for t, lst in grupos.items():
        cs = [(int((x-OX)//32), int((y-OY)//32)) for _, _, x, y, _, _ in lst]
        x0 = max(1, min(c[0] for c in cs)-80); x1 = min(W-1, max(c[0] for c in cs)+80)
        y0 = max(1, min(c[1] for c in cs)-80); y1 = min(H-1, max(c[1] for c in cs)+80)
        # celdas con holgura 1 (radio 32) y componentes
        ok = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if libre(x, y, 1)}
        lab = {}; tam = []
        for s in ok:
            if s in lab: continue
            c = len(tam); lab[s] = c; q = [s]; n = 0
            while q:
                x, y = q.pop(); n += 1
                for nb in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if nb in ok and nb not in lab: lab[nb] = c; q.append(nb)
            tam.append(n)
        # zona principal: la que más puntos contiene
        cuenta = {}
        for c in cs:
            if c in lab: cuenta[lab[c]] = cuenta.get(lab[c], 0) + 1
        main = max(cuenta, key=lambda z: (cuenta[z], tam[z]))
        for (kind, i, x, y, lx, ly), c in zip(lst, cs):
            bien = c in lab and lab[c] == main and libre(c[0], c[1], 3)
            if not bien:
                # más cercano en la zona principal con holgura 4 (128)
                best = None
                for r in range(1, 40):
                    cand = [(dx*dx+dy*dy, c[0]+dx, c[1]+dy) for dy in range(-r, r+1) for dx in range(-r, r+1)
                            if max(abs(dx), abs(dy)) == r and lab.get((c[0]+dx, c[1]+dy)) == main and libre(c[0]+dx, c[1]+dy, 4)]
                    if cand:
                        best = min(cand); break
                nx, ny = OX + best[1]*32 + 16, OY + best[2]*32 + 16
                print(f'esc {esc} tramo {t} {kind}[{i}] ({x:.0f},{y:.0f}) zona={"main" if c in lab and lab[c]==main else "otra/sin"} -> ({nx:.0f},{ny:.0f}) d={math.hypot(nx-x, ny-y):.0f} lineas {lx+1},{ly+1}')
