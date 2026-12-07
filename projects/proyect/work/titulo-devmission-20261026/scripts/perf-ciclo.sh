#!/bin/bash
# 05/12/2026: perf del hilo principal de war3.exe con hora real, durante el ciclo de diag2 (por defecto 620 s).
S=${1:-170}
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
P=$(pgrep -x war3.exe | head -1); [ -z "$P" ] && { echo 'war3.exe no está abierto'; exit 1; }
O=$M/perf/ciclo-$(date +%Y%m%d-%H%M%S); mkdir -p $O
T=$(for t in /proc/$P/task/*; do read -r -a st < $t/stat; echo "$((st[13]+st[14])) ${t##*/}"; done | sort -rn | head -1 | cut -d' ' -f2)
grep -E "game\.dll|Storm\.dll|d3d9\.dll" /proc/$P/maps | awk '{print $1,$6}' > $O/maps.txt
echo "hilo $T, $S s, carpeta $O"
python3 -I -c "import time;print(time.time()-time.monotonic())" > $O/offset.txt
perf record -k mono -F 999 -t $T -o $O/perf.data -- sleep $S 2> $O/record.log
perf script -i $O/perf.data -F time,ip 2>/dev/null > $O/muestras.txt
wc -l < $O/muestras.txt
