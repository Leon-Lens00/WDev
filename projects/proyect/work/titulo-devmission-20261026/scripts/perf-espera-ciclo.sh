#!/bin/bash
# 05/12/2026: espera a que diag3 escriba lat/v31m-ciclo-inicio.txt (más nuevo que el arranque) y mide 170 s con perf.
L=/home/snz/Documentos/ChatGPT/FrozenThone/runtime/proton-ydwe-modern/pfx/drive_c/WarcraftIII/CustomMapData/lat/v31m-ciclo-inicio.txt
R=$(mktemp -p /tmp/claude-1000/s/889501797458/scratchpad); for i in $(seq 1 1200); do
  [ -f "$L" ] && [ "$L" -nt "$R" ] && break; sleep 1; done
[ -f "$L" ] && [ "$L" -nt "$R" ] || { echo "no llegó el ciclo"; exit 1; }
echo "ciclo $(date -r $L +%T.%N)"; bash /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts/perf-ciclo.sh 100
