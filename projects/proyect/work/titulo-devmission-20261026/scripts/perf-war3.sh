#!/bin/bash
# 05/12/2026: muestrea con perf el hilo principal de war3.exe (Proton) durante N s (por defecto 30), sin tocar la
# partida. Requiere perf y kernel.perf_event_paranoid <= 1. Salida en work/.../perf/<fecha>/: perf.data, hilos.txt,
# por-modulo.txt y por-direccion.txt (game.dll sin símbolos: desplazamientos).
S=${1:-30}
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
P=$(pgrep -x war3.exe | head -1)
[ -z "$P" ] && P=$(pgrep -f 'war3\.exe -window' | grep -v "^$$\$" | head -1)
[ -z "$P" ] && { echo 'war3.exe no está abierto'; exit 1; }
O=$M/perf/$(date +%Y%m%d-%H%M%S); mkdir -p $O
# Hilo con más CPU acumulada (el principal del juego).
for t in /proc/$P/task/*; do
  read -r -a st < $t/stat 2>/dev/null || continue
  echo "$((st[13] + st[14])) ${t##*/} $(cat $t/comm)"
done | sort -rn > $O/hilos.txt
T=$(head -1 $O/hilos.txt | awk '{print $2}')
echo "proceso $P, hilo principal $T ($(head -1 $O/hilos.txt | cut -d' ' -f3-)); muestreo de $S s"
perf record -F 999 -t $T -o $O/perf.data -- sleep $S 2> $O/record.log
perf report -i $O/perf.data --stdio --sort dso 2>/dev/null | grep -v '^#' | grep -v '^$' | head -25 > $O/por-modulo.txt
perf report -i $O/perf.data --stdio --sort dso,sym 2>/dev/null | grep -v '^#' | grep -v '^$' | head -60 > $O/por-direccion.txt
cat $O/por-modulo.txt; echo; head -30 $O/por-direccion.txt
echo "carpeta: $O"
