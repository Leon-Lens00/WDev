#!/bin/bash
# Mide cada 2 s la memoria de cada war3.exe abierto (sólo lee /proc; no abre ni toca el juego) hasta que se cierran todos.
# Uso: medir-memoria.sh NOMBRE   -> memoria/NOMBRE-AAAAMMDD-HHMMSS.tsv (segundos, pid, VmSize MB, VmRSS MB)
# El proceso de 32 bits sin LAA (1.27b) tiene 2 GB de direcciones; bajo Wine VmSize incluye reservas propias.
M=/home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026
N=${1:?nombre}; mkdir -p $M/memoria; F=$M/memoria/$N-$(date +%Y%m%d-%H%M%S).tsv
echo "esperando war3.exe..."
for i in $(seq 1 300); do [ -n "$(pgrep -x war3.exe)" ] && break; sleep 1; done
[ -z "$(pgrep -x war3.exe)" ] && { echo "no apareció war3.exe"; exit 1; }
printf 's\tpid\tVmSize\tVmRSS\n' > $F; T0=$(date +%s)
while [ -n "$(pgrep -x war3.exe)" ]; do
  t=$(( $(date +%s) - T0 ))
  for P in $(pgrep -x war3.exe); do
    awk -v t=$t -v p=$P '/^VmSize/{s=$2}/^VmRSS/{r=$2} END{if(s) printf "%d\t%d\t%.0f\t%.0f\n", t, p, s/1024, r/1024}' /proc/$P/status >> $F 2>/dev/null
  done
  sleep 2
done
echo "fin; máximo VmRSS por proceso: $(awk -F'\t' 'NR>1 && $4>m[$2]{m[$2]=$4} END{for(p in m) printf "%s:%s MB ", p, m[p]}' $F)-> $F"
