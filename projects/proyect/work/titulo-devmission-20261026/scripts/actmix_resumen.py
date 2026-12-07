#!/usr/bin/env python3
"""Resumen de actmix.csv junto a la traza por cuadro (rastreo-*/cuadros.txt) de la misma carpeta.
Por tramo de 2 s: fps, llamadas totales a memoria y los 5 lugares con más llamadas. Al final compara los tramos lentos
(fps < 50) con los rápidos (fps >= 62): qué lugares suben más. Uso: actmix_resumen.py CARPETA"""
import bisect, collections, glob, os, sys
D = sys.argv[1]
fr = []
for c in sorted(glob.glob(os.path.join(D, 'rastreo-*', 'cuadros.txt')))[-1:]:
    fr = [int(l.split()[0]) / 1e6 for l in open(c) if l.strip()]
tr = collections.OrderedDict()
for l in open(os.path.join(D, 'actmix.csv'), encoding='latin-1'):
    p = l.rstrip('\r\n').split(';')
    if len(p) != 6: continue
    t = int(p[0]) / 1000
    tr.setdefault(t, {})[(p[4], p[5])] = (int(p[1]), int(p[3]))
lento, rapido = collections.Counter(), collections.Counter(); nl = nr = 0
for t, d in tr.items():
    fps = (bisect.bisect_left(fr, t) - bisect.bisect_left(fr, t - 2)) / 2 if fr else -1
    tot = [v for k, v in list(d.items()) if k[0] == 'TOTAL']
    for k in [k for k in d if k[0] == 'TOTAL']: d.pop(k)
    top = sorted(d.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:5]
    print('%s fps %5.1f total %7d  ' % (__import__('time').strftime('%H:%M:%S', __import__('time').localtime(t)), fps,
          sum(a + b for a, b in tot)) + ' | '.join('%s:%s %d' % (k[0], k[1], a + b) for k, (a, b) in top))
    if fps < 0: continue
    if fps < 50:
        nl += 1; lento.update({k: a + b for k, (a, b) in d.items()})
    elif fps >= 62:
        nr += 1; rapido.update({k: a + b for k, (a, b) in d.items()})
if nl and nr:
    print('\nTramos lentos %d, rápidos %d. Llamadas por tramo (lento / rápido):' % (nl, nr))
    ks = sorted(set(lento) | set(rapido), key=lambda k: -(lento[k] / nl - rapido[k] / nr))[:25]
    for k in ks:
        print('  %-40s %8.0f / %8.0f' % ('%s:%s' % k, lento[k] / nl, rapido[k] / nr))
