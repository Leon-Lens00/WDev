#!/usr/bin/env python3
"""28/11/2026: mide la memoria de todos los war3.exe abiertos (sólo lee /proc) cada PASO s hasta que no quede
ninguno. Columnas: seg (desde el primer juego), pid, rss_mb (en RAM), virt_mb (reservada), swap_mb (pasado a disco
porque falta RAM), total_mb (RAM + swap: lo que de verdad ocupa el juego), libre_mb (RAM disponible de la PC).
Para LAN de varios. (swap, total y libre desde el 28/11, tras la caída de v27a-auto4 al quedarse sin RAM.)
Uso: memoria-war3-varios.py SALIDA.csv [PASO=5] [ESPERA_MAX=300]
"""
import os
import sys
import time


def juegos():
    r = []
    for d in os.listdir('/proc'):
        if d.isdigit():
            try:
                with open('/proc/%s/comm' % d) as f:
                    if f.read().strip().lower() in ('war3.exe', 'war3'):
                        r.append(d)
            except OSError:
                pass
    return sorted(r, key=int)


out = sys.argv[1]
paso = float(sys.argv[2]) if len(sys.argv) > 2 else 5.
espera = float(sys.argv[3]) if len(sys.argv) > 3 else 300.
t0 = time.time()
while not juegos() and time.time() - t0 < espera:
    time.sleep(1)
if not juegos():
    sys.exit('ningún war3.exe en %d s' % espera)
t0 = time.time()
with open(out, 'w') as f:
    f.write('seg,pid,rss_mb,virt_mb,swap_mb,total_mb,libre_mb\n')
    while True:
        js = juegos()
        if not js:
            break
        libre = 0
        try:
            with open('/proc/meminfo') as m:
                for l in m:
                    if l.startswith('MemAvailable:'):
                        libre = int(l.split()[1]) / 1024
        except OSError:
            pass
        for pid in js:
            try:
                st = {}
                with open('/proc/%s/status' % pid) as s:
                    for l in s:
                        k, _, v = l.partition(':')
                        st[k] = v.split()
                rss, sw = int(st['VmRSS'][0]) / 1024, int(st.get('VmSwap', ['0'])[0]) / 1024
                f.write('%d,%s,%.1f,%.1f,%.1f,%.1f,%.0f\n' % (time.time() - t0, pid, rss, int(st['VmSize'][0]) / 1024,
                                                           sw, rss + sw, libre))
            except (OSError, KeyError):
                pass
        f.flush()
        time.sleep(paso)
