#!/usr/bin/env python3
"""28/11/2026: mide la memoria de war3.exe desde fuera (sólo lee /proc; no toca el juego) cada PASO s y la escribe
en un CSV hasta que el juego se cierra. Columnas: segundos desde que apareció, RSS (MB, memoria residente), pico RSS,
virtual (MB, direcciones reservadas: lo que choca con el tope de 32 bits), hilos.
Uso: memoria-war3.py SALIDA.csv [PASO=5] [ESPERA_MAX=300]
"""
import os
import sys
import time


def buscar():
    for d in os.listdir('/proc'):
        if d.isdigit():
            try:
                with open('/proc/%s/comm' % d) as f:
                    if f.read().strip().lower() in ('war3.exe', 'war3'):
                        return d
            except OSError:
                pass
    return None


out, paso = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 5.
espera = float(sys.argv[3]) if len(sys.argv) > 3 else 300.
t0 = time.time()
pid = None
while pid is None and time.time() - t0 < espera:
    pid = buscar()
    if pid is None:
        time.sleep(1)
if pid is None:
    sys.exit('war3.exe no apareció en %d s' % espera)
t0 = time.time()
with open(out, 'w') as f:
    f.write('seg,rss_mb,pico_mb,virt_mb,hilos\n')
    while True:
        try:
            st = {}
            with open('/proc/%s/status' % pid) as s:
                for l in s:
                    k, _, v = l.partition(':')
                    st[k] = v.split()
        except OSError:
            break
        mb = lambda k: int(st.get(k, ['0'])[0]) / 1024.
        f.write('%d,%.1f,%.1f,%.1f,%s\n' % (time.time() - t0, mb('VmRSS'), mb('VmHWM'), mb('VmSize'),
                                            st.get('Threads', ['0'])[0]))
        f.flush()
        time.sleep(paso)
print('memoria: juego cerrado, registro en', out)
