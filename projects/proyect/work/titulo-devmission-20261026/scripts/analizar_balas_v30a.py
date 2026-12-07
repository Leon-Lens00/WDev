#!/usr/bin/env python3
"""v30a-balas: compara registro del mapa y CSV de MangoHud por fase. Uso: analizar_balas_v30a.py LAT.txt MANGOHUD.csv DESFASE_S"""
import csv, re, sys
lat = open(sys.argv[1], 'rb').read().decode('latin-1')
fases = {int(f): float(t) for t, f in re.findall(r'([0-9.]+) balas cambio fase (\d)', lat)}
cont = {}
for t, f, rest in re.findall(r'([0-9.]+) balas fase (\d) (tiradores [^"]*)', lat):
    d = dict(zip(rest.split()[::2], map(int, rest.split()[1::2])))
    c = cont.setdefault(int(f), {})
    for k, v in d.items():
        c[k] = c.get(k, 0) + v
    c['n'] = c.get('n', 0) + 1
r = list(csv.reader(open(sys.argv[2])))
i = [n for n, x in enumerate(r) if x and x[0] == 'fps'][0]
h = r[i]
rows = [(float(x[h.index('elapsed')]) / 1e9, float(x[h.index('fps')]), float(x[h.index('frametime')])) for x in r[i + 1:] if len(x) == len(h)]
# desfase de la carga (s de CSV antes del tiempo 0 del mapa), alineado a mano por el salto de FPS al cambiar de fase.
off = float(sys.argv[3])
print('desfase carga ~%.1f s' % off)
nombres = {0: '0 tiradores', 1: '4 tiradores', 2: '8 tiradores', 3: '0 otra vez'}
for f in range(4):
    a, b = fases[f] + off + 5, fases.get(f + 1, fases[f] + 60.) + off   # 5 s de margen; sin fin, 60 s
    v = [x for x in rows if a <= x[0] < b]
    ft = sorted(x[2] for x in v)
    c = cont.get(f, {})
    n = max(1, c.get('n', 1)) * 5
    print(f"{nombres[f]:12s} fps {sum(x[1] for x in v) / len(v):5.1f}  ft p50 {ft[len(ft)//2]:5.1f} p99 {ft[int(len(ft)*.99)]:6.1f} max {ft[-1]:6.1f}"
          f"  >100ms {sum(x > 100 for x in ft):3d}  | por s: libre {c.get('libre',0)/n:7.0f} rejilla {c.get('rejilla',0)/n:7.0f}"
          f" calcular {c.get('calcular',0)/n:6.0f} sondas {c.get('sondas',0)/n:6.0f} enum {c.get('enum',0)/n:6.0f} arboles {c.get('arboles',0)/n:4.0f}")
print('casillas al final', re.findall(r'casillas (\d+)', lat)[-1])
