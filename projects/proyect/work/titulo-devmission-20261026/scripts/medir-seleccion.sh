#!/bin/bash
# 05/12/2026: mide qué hace war3.exe (ya abierto por Leon) al seleccionar un mapa en la lista: bytes leídos cada 0,1 s
# (/proc/PID/io, sin root) y perf del hilo principal durante N s (por defecto 20). No abre ni toca el juego.
S=${1:-20}
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
P=$(pgrep -x war3.exe | head -1); [ -z "$P" ] && P=$(pgrep -x war3-woe.exe | head -1)
[ -z "$P" ] && { echo 'war3.exe no está abierto'; exit 1; }
O=$M/perf/seleccion-$(date +%Y%m%d-%H%M%S); mkdir -p $O
T=$(for t in /proc/$P/task/*; do read -r -a st < $t/stat 2>/dev/null || continue; echo "$((st[13] + st[14])) ${t##*/}"; done | sort -rn | head -1 | cut -d' ' -f2)
echo "proceso $P, hilo $T; $S s: selecciona el mapa ahora"
perf record -F 999 -g -t $T -o $O/perf.data -- sleep $S 2> $O/record.log &
end=$(( $(date +%s%N) + S * 1000000000 ))
while [ $(date +%s%N) -lt $end ]; do
  printf '%s %s %s\n' $(date +%s.%N | cut -c1-14) $(awk '/^rchar/{print $2}' /proc/$P/io) $(awk '/^VmRSS/{print $2}' /proc/$P/status)
  sleep 0.1
done > $O/lecturas.txt
wait
perf report -i $O/perf.data --stdio --no-children --sort dso 2>/dev/null | grep -v '^#' | grep -v '^$' | head -20 > $O/por-modulo.txt
perf report -i $O/perf.data --stdio --no-children --sort dso,sym 2>/dev/null | grep -v '^#' | grep -v '^$' | head -40 > $O/por-direccion.txt
python3 -I - $O/lecturas.txt <<'P'
import sys
r=[l.split() for l in open(sys.argv[1]) if l.strip()]
t0,b0=float(r[0][0]),int(r[0][1])
print('leído en total: %.1f MB; memoria %d -> %d MB' % ((int(r[-1][1])-b0)/1e6, int(r[0][2])//1024, int(r[-1][2])//1024))
prev=b0
for t,b,m in r:
    d=int(b)-prev; prev=int(b)
    if d > 200000: print('  %5.1f s  +%.1f MB' % (float(t)-t0, d/1e6))
P
cat $O/por-modulo.txt; echo "carpeta: $O"
