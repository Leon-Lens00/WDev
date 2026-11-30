#!/usr/bin/env python3
"""28/11/2026: censo de la memoria de un war3.exe en marcha (sólo lee /proc/PID/maps y /proc/PID/mem).
Cuenta los textos ASCII (>= 4 caracteres) de la memoria anónima rw y anota el tamaño de cada zona; comparar dos
censos separados unos minutos dice qué se multiplica (etiquetas del motor como 'lga+uoed', rutas, textos).
Uso: censo-memoria.py PID SALIDA.json        compara: censo-memoria.py --dif A.json B.json [N=40]
"""
import collections, json, re, sys, time

if sys.argv[1] == '--dif':
    a, b = (json.load(open(x)) for x in sys.argv[2:4])
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    dt = (b['t'] - a['t']) / 60
    print('%.1f min entre fotos; anónima rw %.1f -> %.1f MB' % (dt, a['anon'] / 2**20, b['anon'] / 2**20))
    d = collections.Counter({k: v - a['c'].get(k, 0) for k, v in b['c'].items()})
    for k, v in d.most_common(n):
        print('%+8d (%6.0f/min) %8d  %r' % (v, v / dt, b['c'][k], k))
    sys.exit()
pid, out = sys.argv[1], sys.argv[2]
pat = re.compile(rb'[\x20-\x7e]{4,80}')
c = collections.Counter(); reg = []; anon = 0
with open('/proc/%s/maps' % pid) as m, open('/proc/%s/mem' % pid, 'rb', 0) as mem:
    for l in m:
        p = l.split()
        if p[1][:2] != 'rw' or (len(p) > 5 and not p[5].startswith('[heap')):
            continue
        a, b = (int(x, 16) for x in p[0].split('-'))
        if b - a > 512 * 2**20:
            continue
        try:
            mem.seek(a); data = mem.read(b - a)
        except (OSError, ValueError, OverflowError):
            continue
        anon += len(data); reg.append([p[0], len(data)])
        for s in pat.findall(data):
            c[s.decode('ascii')] += 1
c = {k: v for k, v in c.items() if v >= 5}
json.dump({'t': time.time(), 'pid': pid, 'anon': anon, 'reg': reg, 'c': c}, open(out, 'w'))
print('censo', pid, '%.0f MB anónima rw, %d textos distintos (>= 5 veces)' % (anon / 2**20, len(c)))
